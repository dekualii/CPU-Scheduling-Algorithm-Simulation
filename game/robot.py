import math
import pygame

from config import theme
from screens.ui import draw_shadow, get_font, get_status_style, blend_color


class Robot:
    """Visual process node used in scheduling simulation views.

    Retains the legacy `Robot` class name and interface for compatibility
    while rendering as a clean, professional process card/module.
    """

    def __init__(self, x, y, pid, color, meta=None):
        self.x = float(x)
        self.y = float(y)

        self.target_x = float(x)
        self.target_y = float(y)

        self.pid = pid
        self.color = color
        self.meta = meta

        self.status = "READY"
        self.animation_time = 0.0

        self.width = 114
        self.height = 56

    def move_to(self, x, y):
        self.target_x = float(x)
        self.target_y = float(y)

    def set_status(self, status):
        self.status = status

    def update(self, dt):
        self.animation_time += dt

        speed = min(1.0, dt * 8.5)
        self.x += (self.target_x - self.x) * speed
        self.y += (self.target_y - self.y) * speed

    def draw(self, screen, size=None):
        w, h = size if size is not None else (self.width, self.height)
        cx = int(self.x)
        cy = int(self.y)
        rect = pygame.Rect(cx - w // 2, cy - h // 2, w, h)

        fg, bg, bdr, status_label = get_status_style(self.status)
        is_running = self.status == "RUNNING"

        # Subtle pulsing outer ring when actively executing
        if is_running:
            pulse = (math.sin(self.animation_time * 5.0) + 1.0) * 0.5
            glow_rect = rect.inflate(8, 8)
            glow_color = blend_color(self.color, theme.WHITE, 0.35 + pulse * 0.28)
            pygame.draw.rect(screen, glow_color, glow_rect, width=2, border_radius=13)

        # Elevation shadow
        draw_shadow(
            screen,
            rect,
            radius=10,
            offset_y=3 if is_running else 2,
            alpha=22 if is_running else 12,
        )

        # Card background & crisp border
        pygame.draw.rect(screen, theme.WHITE, rect, border_radius=10)
        border_color = self.color if is_running else theme.BORDER
        border_width = 2 if is_running else 1
        pygame.draw.rect(screen, border_color, rect, width=border_width, border_radius=10)

        # Left color accent bar
        accent_rect = pygame.Rect(rect.x + 6, rect.y + 8, 4, rect.height - 16)
        pygame.draw.rect(screen, self.color, accent_rect, border_radius=2)

        # PID label (crisp bold monospace)
        pid_font = get_font(15 if w >= 104 else 13, bold=True, mono=True)
        pid_surf = pid_font.render(str(self.pid), True, theme.DARK)
        screen.blit(pid_surf, (rect.x + 17, rect.y + (8 if h >= 52 else 5)))

        # Status dot (top right)
        dot_center = (rect.right - 13, rect.y + (16 if h >= 52 else 13))
        pygame.draw.circle(screen, bg, dot_center, 7)
        pygame.draw.circle(screen, fg, dot_center, 4)

        # Bottom line: metadata or status label
        sub_text = self.meta if (self.meta and h >= 58) else status_label
        sub_font = get_font(12, bold=False)
        sub_color = theme.TEXT_SECONDARY if (self.meta and h >= 58) else fg
        sub_surf = sub_font.render(sub_text, True, sub_color)
        screen.blit(sub_surf, (rect.x + 17, rect.y + (30 if h >= 52 else 24)))
