"""phase0_math/arm_visualizer.py 的單元測試。不開視窗，只檢查 slider 會更新手臂資料。"""

import matplotlib

# 無視窗後端，必須在 import pyplot 之前設定
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest

from phase0_math.arm_visualizer import L1, L2, create_arm_figure
from phase0_math.two_link_arm import joint_positions

ATOL = 1e-12


@pytest.fixture
def arm_figure():
    fig, slider_theta1, slider_theta2 = create_arm_figure()
    yield fig, slider_theta1, slider_theta2
    plt.close(fig)


def _arm_line_points(fig) -> np.ndarray:
    # 第一個 axes 是手臂圖，第一條線是手臂折線
    arm_line = fig.axes[0].lines[0]
    return np.column_stack(arm_line.get_data())


class TestArmVisualizer:
    def test_initial_pose_matches_slider_values(self, arm_figure):
        fig, slider_theta1, slider_theta2 = arm_figure

        expected = joint_positions(
            np.deg2rad(slider_theta1.val), np.deg2rad(slider_theta2.val), L1, L2
        )
        np.testing.assert_allclose(_arm_line_points(fig), expected, atol=ATOL)

    def test_moving_sliders_updates_arm(self, arm_figure):
        fig, slider_theta1, slider_theta2 = arm_figure

        slider_theta1.set_val(90.0)
        slider_theta2.set_val(-90.0)

        # 對應 P0-T2 手算表的 (π/2, −π/2) → 末端 (l2, l1)
        expected = joint_positions(np.pi / 2, -np.pi / 2, L1, L2)
        np.testing.assert_allclose(_arm_line_points(fig), expected, atol=ATOL)
        np.testing.assert_allclose(expected[2], [L2, L1], atol=ATOL)

    def test_title_shows_end_effector(self, arm_figure):
        fig, slider_theta1, slider_theta2 = arm_figure

        slider_theta1.set_val(0.0)
        slider_theta2.set_val(0.0)

        assert fig.axes[0].get_title() == f"end effector = ({L1 + L2:.3f}, {0.0:.3f})"
