# P0-T5 視覺化

日期：2026-11-16

## 做了什麼

- `phase0_math/two_link_arm.py`：新增 `joint_positions(theta1, theta2, l1, l2)`，
  回傳形狀 `(3, 2)` 的陣列，依序是基座、肘部、末端，供視覺化連成折線。
- `phase0_math/arm_visualizer.py`：以 matplotlib 畫出手臂姿態與工作範圍（內外兩個虛線圓），
  θ1、θ2 兩個 slider（單位：度）拖動時即時更新手臂與標題上的末端座標。
- `phase0_math/tests/test_two_link_arm.py`：新增 `TestJointPositions` 4 個測試（形狀、基座在原點、
  連桿長度不變、末端與 `forward_kinematics` 一致）。
- `phase0_math/tests/test_arm_visualizer.py`：3 個測試，以 Agg 後端建立圖表，
  用 `slider.set_val()` 模擬拖動，檢查手臂折線資料與標題。

## 驗收

在專案根目錄執行（WSL 用 `python3`，Windows 用 `python`）：

```bash
python -m pytest phase0_math -q
```

預期：最後一行是 `80 passed`（P0-T4 為止的 73 個加上這次的 7 個）。

任務驗收條件「拖動 slider 時手臂姿態即時更新」測試抓不到，要開視窗手動確認：

```bash
python -m phase0_math.arm_visualizer
```

預期：拖動 θ1、θ2 時手臂即時跟著動，標題顯示末端座標；θ2 = 0 時末端落在外圈，θ2 = ±180° 時落在內圈。

## 學到的概念

- **matplotlib 的物件層級**：Figure（整張畫布）→ Axes（有座標系的一塊繪圖區，不是「座標軸」）→
  Artist（線、圓、文字）。slider 也住在自己的 Axes 裡，用 `fig.add_axes([左, 下, 寬, 高])` 以比例指定位置。
  `fig.axes` 依建立順序排列，所以手臂圖要先建立，測試才能用 `fig.axes[0]` 拿到它。
- **只建一次 artist，之後只改資料**：`ax.plot()` 只在初始化呼叫一次，拖動時用 `Line2D.set_data()`
  改座標、`Text.set_text()` 改標題。每次都 `ax.plot()` 會在畫面上疊出一堆手臂。
- **`ax.plot()` 回傳 list**：因為一次可以畫多條線，所以要用 `(arm_line,) = ax.plot(...)` 解包。
  直接 `arm_line = ax.plot(...)` 拿到的是 list，之後 `set_data` 會丟 `AttributeError`。
- **改資料不等於重畫**：`set_data` 只改物件內容，要呼叫 `fig.canvas.draw_idle()` 畫面才會更新。
  `draw_idle()` 只標記「需要重畫」、等 GUI 空閒才畫，拖動時多次呼叫會合併，比立刻重畫的 `draw()` 順。
- **Slider callback 的參數**：`on_changed` 一定會把新值傳給 callback，所以 `update(_value)` 必須收參數；
  但兩個 slider 共用一個 callback，光看傳入值分不出是誰，所以改讀 `slider_theta1.val`、`slider_theta2.val`。
  參數名稱加 `_` 表示刻意不用。
- **slider 要保留參考**：沒有變數指向 slider 時可能被垃圾回收，畫面上還在但拖不動，
  所以 `main()` 要接住 `create_arm_figure()` 的回傳值。
- **`set_aspect("equal")`**：讓 x、y 一個單位等長，否則圓變橢圓、連桿長度看起來會隨角度改變。
- **Patch 與 Line**：`plt.Circle` 要用 `ax.add_patch()` 加進 Axes，存在 `ax.patches`；
  `ax.plot()` 的線存在 `ax.lines`，兩者互不影響索引。
- **後端（backend）與 Agg**：前端描述圖上有什麼，後端決定輸出到哪裡。Agg 只在記憶體裡算出像素、不開視窗，
  適合自動化測試與沒有 `DISPLAY` 的容器；`matplotlib.use("Agg")` 必須在 `import matplotlib.pyplot` 之前呼叫。
- **`plt.show()` 是事件迴圈**：會卡住直到關閉視窗，期間監聽滑鼠事件並觸發 callback，
  和 Phase 1 的 `rclpy.spin()` 是同一種事件驅動模式。
- **建立畫面與開視窗分開**：`create_arm_figure()` 只建圖不開視窗，`main()` 才 `plt.show()`，
  加上 `if __name__ == "__main__":`，測試 import 時就不會跳出視窗或卡住。

## 卡關點

| 現象 | 原因 | 解法 |
|---|---|---|
| `test_two_link_arm.py` 收集階段就 `SyntaxError` | `joint_positions` 的回傳型別標註寫成 `): np.ndarray:` | 回傳型別標註要用 `-> np.ndarray:` |
| `test_arm_visualizer.py` 一開始 `ModuleNotFoundError` | 先寫測試、還沒有 `arm_visualizer.py` | 預期中的失敗，實作補上後通過 |
| 主機跑 pytest 時找不到 `scipy`、`matplotlib` | 主機的 Python 沒裝這兩個套件 | `pip install matplotlib scipy` |

## 與 Unity 的類比

- Figure ≈ Canvas，Axes ≈ Canvas 底下有自己座標系的 Panel，Artist ≈ Panel 裡的 UI 元素。
- 只建一次 artist、拖動時 `set_data` ≈ 更新既有物件的 Transform，而不是每幀 Destroy 再 Instantiate。
- `draw_idle()` ≈ UI 的 `SetDirty()`：先標記，下一次畫面更新時再處理。
- `slider.on_changed(update)` ≈ `slider.onValueChanged.AddListener(OnChanged)`，事件一定會傳 `float value`。
- 測試用 Agg ≈ Unity 用 batch mode 跑測試：物件與事件照常運作，只是不渲染到螢幕。

## 參考

- https://matplotlib.org/stable/gallery/widgets/slider_demo.html
- https://matplotlib.org/stable/users/explain/figure/backends.html
- `notes/p0-t2-two-link-fk.md`（封閉解、θ2 是相對角）
- `notes/p0-t3-inverse-kinematics.md`（工作範圍的內外圈）
