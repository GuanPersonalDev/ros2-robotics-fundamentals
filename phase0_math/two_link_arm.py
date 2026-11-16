import numpy as np

def joint_positions(theta1, theta2, l1, l2)-> np.ndarray:
    """
    給定關節角度與桿長，計算關節位置
    """
    base = np.array([0, 0])
    joint1 = np.array([l1 * np.cos(theta1), l1 * np.sin(theta1)])
    t2 = theta1 + theta2
    joint2 = joint1 + np.array([l2 * np.cos(t2), l2 * np.sin(t2)])
    return np.array([base, joint1, joint2])

def forward_kinematics(theta1: float, theta2: float, l1: float, l2: float) -> np.ndarray:
    """
    return End Effector Position relative to the base frame
    """
    return joint_positions(theta1, theta2, l1, l2)[-1]
