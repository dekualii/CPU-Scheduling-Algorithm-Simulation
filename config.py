WIDTH = 1100
HEIGHT = 700
FPS = 60

GAME_TITLE = "CPU Arena"

THEMES = {
    "light": {
        "name": "light",
        "is_dark": False,
        "BACKGROUND": (244, 246, 250),
        "WHITE": (255, 255, 255),
        "SURFACE": (255, 255, 255),
        "SURFACE_ALT": (248, 250, 252),
        "SURFACE_MUTED": (233, 238, 245),
        "ON_ACCENT": (255, 255, 255),
        "ON_ACCENT_MUTED": (232, 244, 255),
        # Stronger ink hierarchy for sharper readability
        "DARK": (15, 23, 42),
        "TEXT_SECONDARY": (51, 65, 85),
        "GREY": (71, 85, 105),
        "TEXT_MUTED": (100, 116, 139),
        "LIGHT_GREY": (208, 216, 228),
        "BORDER": (208, 216, 228),
        "BORDER_STRONG": (172, 184, 202),
        "DOT_COLOR": (218, 225, 236),
        "IDLE_SEG": (219, 226, 236),
        "IDLE_FUTURE": (236, 240, 246),
        "BLUE": (37, 99, 235),
        "BLUE_HOVER": (29, 78, 216),
        "BLUE_SOFT": (235, 243, 255),
        "BLUE_BORDER": (178, 209, 254),
        "TEAL": (13, 148, 136),
        "TEAL_HOVER": (15, 118, 110),
        "TEAL_SOFT": (232, 251, 248),
        "TEAL_BORDER": (134, 234, 218),
        "GREEN": (21, 128, 61),
        "GREEN_SOFT": (234, 252, 240),
        "GREEN_BORDER": (162, 235, 186),
        "AMBER": (180, 83, 9),
        "AMBER_SOFT": (254, 247, 224),
        "AMBER_BORDER": (249, 214, 122),
        "STAR_FILL": (234, 152, 12),
        "RED": (198, 34, 34),
        "RED_HOVER": (165, 24, 24),
        "RED_SOFT": (254, 238, 238),
        "RED_BORDER": (250, 188, 188),
        "INDIGO": (79, 70, 229),
        "SHADOW_RGB": (15, 23, 42),
        "SHADOW_ALPHA": 14,
        "FUTURE_TINT": 0.78,
        "LOGO_PIN": (147, 197, 253),
    },
    "dark": {
        "name": "dark",
        "is_dark": True,
        "BACKGROUND": (13, 19, 33),
        "WHITE": (24, 33, 50),
        "SURFACE": (24, 33, 50),
        "SURFACE_ALT": (18, 26, 41),
        "SURFACE_MUTED": (37, 49, 70),
        "ON_ACCENT": (255, 255, 255),
        "ON_ACCENT_MUTED": (224, 240, 255),
        # Bright crisp typography on slate canvas
        "DARK": (248, 250, 252),
        "TEXT_SECONDARY": (214, 223, 235),
        "GREY": (176, 190, 209),
        "TEXT_MUTED": (142, 159, 182),
        "LIGHT_GREY": (52, 66, 89),
        "BORDER": (52, 66, 89),
        "BORDER_STRONG": (78, 95, 122),
        "DOT_COLOR": (33, 45, 67),
        "IDLE_SEG": (58, 72, 95),
        "IDLE_FUTURE": (39, 50, 69),
        "BLUE": (59, 130, 246),
        "BLUE_HOVER": (96, 165, 250),
        "BLUE_SOFT": (24, 42, 74),
        "BLUE_BORDER": (59, 130, 246),
        "TEAL": (20, 184, 166),
        "TEAL_HOVER": (45, 212, 191),
        "TEAL_SOFT": (16, 52, 52),
        "TEAL_BORDER": (20, 184, 166),
        "GREEN": (74, 222, 128),
        "GREEN_SOFT": (17, 49, 34),
        "GREEN_BORDER": (34, 197, 94),
        "AMBER": (251, 191, 36),
        "AMBER_SOFT": (58, 40, 15),
        "AMBER_BORDER": (217, 119, 6),
        "STAR_FILL": (251, 191, 36),
        "RED": (248, 113, 113),
        "RED_HOVER": (252, 145, 145),
        "RED_SOFT": (61, 24, 30),
        "RED_BORDER": (220, 38, 38),
        "INDIGO": (129, 140, 248),
        "SHADOW_RGB": (0, 0, 0),
        "SHADOW_ALPHA": 42,
        "FUTURE_TINT": 0.30,
        "LOGO_PIN": (191, 219, 254),
    },
}


class Theme:
    """Mutable active theme object so all screens re-skin instantaneously."""

    def __init__(self, name="light"):
        self.apply(name)

    def apply(self, name):
        palette = THEMES.get(name, THEMES["light"])
        for key, value in palette.items():
            setattr(self, key, value)
        return self.name


theme = Theme("light")


def set_theme(name):
    return theme.apply(name)


def toggle_theme():
    next_name = "dark" if theme.name == "light" else "light"
    return set_theme(next_name)


def get_theme_name():
    return theme.name


# Backwards-compatible module constants (reflect default light theme)
BACKGROUND = theme.BACKGROUND
WHITE = theme.WHITE
SURFACE = theme.SURFACE
SURFACE_ALT = theme.SURFACE_ALT
SURFACE_MUTED = theme.SURFACE_MUTED

DARK = theme.DARK
TEXT_SECONDARY = theme.TEXT_SECONDARY
GREY = theme.GREY
TEXT_MUTED = theme.TEXT_MUTED

LIGHT_GREY = theme.LIGHT_GREY
BORDER = theme.BORDER
BORDER_STRONG = theme.BORDER_STRONG

BLUE = theme.BLUE
BLUE_HOVER = theme.BLUE_HOVER
BLUE_SOFT = theme.BLUE_SOFT
BLUE_BORDER = theme.BLUE_BORDER

TEAL = theme.TEAL
TEAL_HOVER = theme.TEAL_HOVER
TEAL_SOFT = theme.TEAL_SOFT
TEAL_BORDER = theme.TEAL_BORDER

GREEN = theme.GREEN
GREEN_SOFT = theme.GREEN_SOFT
GREEN_BORDER = theme.GREEN_BORDER

AMBER = theme.AMBER
AMBER_SOFT = theme.AMBER_SOFT
AMBER_BORDER = theme.AMBER_BORDER

RED = theme.RED
RED_HOVER = theme.RED_HOVER
RED_SOFT = theme.RED_SOFT
RED_BORDER = theme.RED_BORDER

INDIGO = theme.INDIGO

# Accessible, harmonious series palette for process IDs
PROCESS_COLORS = [
    (37, 99, 235),    # Cobalt
    (13, 148, 136),   # Teal
    (217, 119, 6),    # Amber
    (124, 58, 237),   # Violet
    (225, 29, 72),    # Rose
    (8, 145, 178),    # Cyan
    (79, 70, 229),    # Indigo
    (22, 163, 74),    # Emerald
]

ALGORITHM_NAMES = {
    "FCFS": "First-Come, First-Served",
    "SJF": "Shortest Job First",
    "PRIORITY": "Priority Scheduling",
    "ROUND_ROBIN": "Round Robin",
}

ALGORITHM_SHORT = {
    "FCFS": "FCFS",
    "SJF": "SJF",
    "PRIORITY": "Priority",
    "ROUND_ROBIN": "Round Robin",
}
