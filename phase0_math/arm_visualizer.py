import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

from phase0_math.two_link_arm import joint_positions


L1 = 1.0
L2 = 0.5
INITIAL_THETA1_DEG = 30.0
INITIAL_THETA2_DEG = 45.0

def _draw_working_area(ax: plt.Axes, l1: float, l2: float) -> None:
    """
    繪製工作空間
    """
    outer = plt.Circle((0, 0), l1 + l2, fill=False, color='gray', linestyle="--")
    inner = plt.Circle((0, 0), abs(l1 - l2), fill=False, color='gray', linestyle="--")
    ax.add_patch(outer)
    ax.add_patch(inner)


def create_arm_figure(l1: float = L1, l2: float = L2) -> tuple:
    """
    建立手臂圖與關節角 Slider, 回傳 (fig, slider_theta1, slider_theta2)
    不開視窗, 方便測試 Agg 後端操作
    """

    fig, ax = plt.subplots(figsize=(6, 7))
    fig.subplots_adjust(bottom=0.25)

    reach = l1 + l2
    margin = 0.2
    ax.set_xlim(-reach - margin, reach + margin)
    ax.set_ylim(-reach - margin, reach + margin)
    ax.set_aspect('equal')
    _draw_working_area(ax, l1, l2)

    theta1 = np.deg2rad(INITIAL_THETA1_DEG)
    theta2 = np.deg2rad(INITIAL_THETA2_DEG)
    points = joint_positions(theta1, theta2, l1, l2)

    (arm_line, ) = ax.plot(points[:, 0], points[:, 1], "-o", linewidth=4, markersize=8)
    title = ax.set_title(f"end effector = ({points[-1][0]:.3f}, {points[-1][1]:.3f})")

    slider_ax1 = fig.add_axes([0.15, 0.12, 0.7, 0.03])
    slider_ax2 = fig.add_axes([0.15, 0.06, 0.7, 0.03])
    slider_theta1 = Slider(slider_ax1, "θ1(deg)", -180.0, 180.0, valinit=INITIAL_THETA1_DEG)
    slider_theta2 = Slider(slider_ax2, "θ2(deg)", -180.0, 180.0, valinit=INITIAL_THETA2_DEG)

    def update(_value: float) -> None:
        theta1 = np.deg2rad(slider_theta1.val)
        theta2 = np.deg2rad(slider_theta2.val)
        points = joint_positions(theta1, theta2, l1, l2)
        arm_line.set_data(points[:, 0], points[:, 1])
        title.set_text(f"end effector = ({points[-1][0]:.3f}, {points[-1][1]:.3f})")
        fig.canvas.draw_idle()
    
    # update 的參數不重要, 但要接 Slider 的 callback 所以才需要寫出
    slider_theta1.on_changed(update)
    slider_theta2.on_changed(update)
    update(0.0)

    return fig, slider_theta1, slider_theta2


def main():
    _fig, _slider_theta1, _slider_theta2 = create_arm_figure()
    plt.show()

if __name__ == "__main__":
    main()