"""Pose selection follows simulation time, including slow machines and pause."""

from bisect import bisect_right

# Screen origins register back foot on load and front foot through extension.
BAT_ORIGINS = (107, 107, 150, 193, 208, 171)
NUMBERS = (
    (238, 170, 40, 50, -12),
    (205, 168, 31, 45, -19),
    (245, 191, 56, 58, -13),
    (200, 151, 52, 59, -16),
    (163, 142, 43, 54, -12),
    (248, 151, 53, 59, -14),
)
WINDUP = 0.44
TO_CONTACT = 0.085
FINISH = 0.19


def pitcher_pose(wind, pitch):
    if pitch < 0:
        return bisect_right((0.12, 0.50, 0.76), wind)
    return 4 if pitch < 0.095 else 5


def batter_pose(pitch, swing):
    """Swing is measured in units of one trip from launch to contact."""
    if swing > 0:
        return 2 + bisect_right((0.30, 1.33, 2.04), swing)
    if pitch < 0 or pitch > 1.03:
        return 0
    return bisect_right((0.21, 0.63), pitch)
