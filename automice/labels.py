"""Label definitions for AutoMICE output.

The model outputs an 8-class segmentation. Class 0 is background and the
remaining indices correspond to the organs trained on the mouse micro-CT
dataset described in Jiang et al.
"""

LABEL_NAMES = {
    0: "background",
    1: "bladder",
    2: "lung",
    3: "heart",
    4: "liver",
    5: "intestine",
    6: "kidney",
    7: "spleen",
}

LABEL_COLORS = {
    0: (0, 0, 0),
    1: (255, 215, 0),
    2: (135, 206, 250),
    3: (220, 20, 60),
    4: (210, 105, 30),
    5: (124, 252, 0),
    6: (186, 85, 211),
    7: (255, 105, 180),
}
