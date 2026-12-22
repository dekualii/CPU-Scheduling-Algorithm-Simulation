import pygame

from config import WIDTH, HEIGHT, theme
from screens.ui import (
    draw_app_background,
    draw_card,
    draw_button,
    draw_badge,
    draw_logo_mark,
    draw_chevron,
    get_font,
)


class MenuScreen:

    def __init__(self):
        self.buttons = [
            ("Career Missions", "CAREER", "Structured scheduling scenarios with scoring", "accent"),
            ("Free Simulation", "FREE", "Build custom workloads and test algorithms", "primary"),
            ("Learning Center", "LEARNING", "Reference guide for scheduling strategies", "secondary"),
            ("Exit", "EXIT", None, "ghost"),
        ]
        self.button_rects = []

    def draw(self, screen):
        draw_app_background(screen, subtle_grid=True)

        card_rect = pygame.Rect(WIDTH // 2 - 256, 88, 512, 528)
        draw_card(screen, card_rect, radius=16, header_divider=False)

        draw_logo_mark(screen, card_rect.centerx - 28, card_rect.y + 36, size=56)

        title = get_font(36, bold=True).render("CPU Arena", True, theme.DARK)
        screen.blit(title, title.get_rect(center=(card_rect.centerx, card_rect.y + 125)))

        subtitle = get_font(15).render(
            "CPU Scheduling Simulator & Strategy Suite",
            True,
            theme.GREY,
        )
        screen.blit(subtitle, subtitle.get_rect(center=(card_rect.centerx, card_rect.y + 160)))

        pills = ["FCFS", "SJF", "Priority", "Round Robin"]
        pill_font = get_font(12, bold=True)
        total_w = sum(pill_font.size(p)[0] + 18 for p in pills) + (len(pills) - 1) * 8
        px = card_rect.centerx - total_w // 2
        for p in pills:
            r = draw_badge(
                screen,
                (px, card_rect.y + 186),
                p,
                fg=theme.BLUE,
                bg=theme.BLUE_SOFT,
                border=theme.BLUE_BORDER,
                font=pill_font,
            )
            px = r.right + 8

        pygame.draw.line(
            screen,
            theme.BORDER,
            (card_rect.x + 40, card_rect.y + 230),
            (card_rect.right - 40, card_rect.y + 230),
            1,
        )

        self.button_rects = []
        mouse_pos = pygame.mouse.get_pos()

        y = card_rect.y + 252
        btn_w = card_rect.width - 80

        for label, action, hint, variant in self.buttons:
            if action == "EXIT":
                rect = pygame.Rect(card_rect.centerx - 70, card_rect.bottom - 52, 140, 34)
                draw_button(
                    screen,
                    rect,
                    label,
                    variant="ghost",
                    hovered=rect.collidepoint(mouse_pos),
                    font=get_font(14, bold=False),
                )
                self.button_rects.append((rect, action))
                continue

            rect = pygame.Rect(card_rect.x + 40, y, btn_w, 60)
            hovered = rect.collidepoint(mouse_pos)
            self.button_rects.append((rect, action))

            if variant == "secondary":
                bg = theme.SURFACE_ALT if hovered else theme.WHITE
                bdr = theme.BLUE if hovered else theme.BORDER
                fg = theme.DARK
                sub_fg = theme.GREY
            else:
                bg = None
                bdr = None
                fg = theme.ON_ACCENT
                sub_fg = theme.ON_ACCENT_MUTED

            if variant in ("primary", "accent"):
                draw_button(
                    screen,
                    rect,
                    "",
                    variant=variant,
                    hovered=hovered,
                    radius=10,
                )
            else:
                pygame.draw.rect(screen, bg, rect, border_radius=10)
                pygame.draw.rect(screen, bdr, rect, width=1, border_radius=10)

            lbl_surf = get_font(16, bold=True).render(label, True, fg)
            screen.blit(lbl_surf, (rect.x + 20, rect.y + 10))

            if hint:
                hint_surf = get_font(13).render(hint, True, sub_fg)
                screen.blit(hint_surf, (rect.x + 20, rect.y + 34))

            draw_chevron(screen, (rect.right - 22, rect.centery), fg, size=5, thickness=2)

            y += 74

        footer = get_font(13).render(
            "Analyze  ·  Simulate  ·  Compare  ·  Optimize",
            True,
            theme.TEXT_MUTED,
        )
        screen.blit(footer, footer.get_rect(center=(WIDTH // 2, 650)))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in self.button_rects:
                if rect.collidepoint(event.pos):
                    return action
        return None


class PlaceholderScreen:

    def __init__(self, title):
        self.title = title
        self.back_rect = pygame.Rect(30, 26, 120, 38)

    def draw(self, screen):
        draw_app_background(screen)
        draw_button(screen, self.back_rect, "Back", variant="secondary")

        card = pygame.Rect(WIDTH // 2 - 220, HEIGHT // 2 - 90, 440, 180)
        draw_card(screen, card, radius=14, header_divider=False)

        title = get_font(26, bold=True).render(self.title, True, theme.DARK)
        screen.blit(title, title.get_rect(center=(card.centerx, card.centery - 16)))

        message = get_font(15).render("This section is coming soon.", True, theme.GREY)
        screen.blit(message, message.get_rect(center=(card.centerx, card.centery + 22)))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MENU"
        return None
