import pygame

from config import WIDTH, theme
from game.missions import MISSIONS
from game.progress import get_mission_stars, is_mission_unlocked
from game.sound import sound
from screens.ui import (
    draw_app_background,
    draw_header,
    draw_card,
    draw_button,
    draw_badge,
    draw_star,
    draw_shadow,
    get_font,
    algorithm_name,
)


class CampaignScreen:

    def __init__(self):
        self.selected_index = 0
        self.buttons = []

        self.back_rect = pygame.Rect(WIDTH - 248, 22, 124, 38)
        self.start_rect = pygame.Rect(WIDTH - 246, 615, 196, 40)

    def draw(self, screen):
        draw_app_background(screen)
        self.buttons = []

        total_stars = sum(get_mission_stars(m["id"]) for m in MISSIONS)
        max_stars = len(MISSIONS) * 3

        draw_header(
            screen,
            "Career Missions",
            subtitle="Complete scheduling scenarios, earn ratings, and unlock new challenges.",
            badge=f"{total_stars}/{max_stars} Stars",
        )
        draw_button(screen, self.back_rect, "Main Menu", variant="secondary")

        mouse = pygame.mouse.get_pos()

        gap_x = 20
        gap_y = 18
        card_w = (1040 - gap_x) // 2
        card_h = 148

        for index, mission in enumerate(MISSIONS):
            col = index % 2
            row = index // 2

            x = 30 + col * (card_w + gap_x)
            y = 104 + row * (card_h + gap_y)
            rect = pygame.Rect(x, y, card_w, card_h)

            unlocked = is_mission_unlocked(index)
            selected = index == self.selected_index
            hovered = rect.collidepoint(mouse) and unlocked

            if unlocked:
                draw_shadow(screen, rect, radius=12, offset_y=2, alpha=16 if selected else 10)
                fill = theme.WHITE
                bdr = theme.TEAL if selected else (theme.BORDER_STRONG if hovered else theme.BORDER)
                bdr_w = 2 if selected else 1
            else:
                fill = theme.SURFACE_MUTED
                bdr = theme.BORDER
                bdr_w = 1

            pygame.draw.rect(screen, fill, rect, border_radius=12)
            pygame.draw.rect(screen, bdr, rect, width=bdr_w, border_radius=12)

            if selected and unlocked:
                accent = pygame.Rect(rect.x, rect.y + 16, 4, rect.height - 32)
                pygame.draw.rect(screen, theme.TEAL, accent, border_radius=2)

            num_surf = get_font(12, bold=True).render(
                f"MISSION {index + 1:02d}",
                True,
                theme.TEAL if selected else (theme.BLUE if unlocked else theme.TEXT_MUTED),
            )
            screen.blit(num_surf, (rect.x + 20, rect.y + 15))

            algo_short = algorithm_name(mission["algorithm"], short=True)
            draw_badge(
                screen,
                (rect.right - 18, rect.y + 12),
                algo_short,
                fg=theme.BLUE if unlocked else theme.TEXT_MUTED,
                bg=theme.BLUE_SOFT if unlocked else theme.SURFACE_ALT,
                border=theme.BLUE_BORDER if unlocked else theme.BORDER,
                align="right",
            )

            name_surf = get_font(19, bold=True).render(
                mission["name"],
                True,
                theme.DARK if unlocked else theme.GREY,
            )
            screen.blit(name_surf, (rect.x + 20, rect.y + 40))

            desc_surf = get_font(14).render(
                mission["description"],
                True,
                theme.TEXT_SECONDARY if unlocked else theme.TEXT_MUTED,
            )
            screen.blit(desc_surf, (rect.x + 20, rect.y + 69))

            pygame.draw.line(
                screen,
                theme.BORDER,
                (rect.x + 20, rect.bottom - 44),
                (rect.right - 20, rect.bottom - 44),
                1,
            )

            proc_count = len(mission["processes"])
            meta_txt = f"{proc_count} processes  ·  Target ≤ {mission['star3']} wait"
            meta_surf = get_font(12, mono=True).render(
                meta_txt,
                True,
                theme.GREY if unlocked else theme.TEXT_MUTED,
            )
            screen.blit(meta_surf, (rect.right - 20 - meta_surf.get_width(), rect.bottom - 30))

            if unlocked:
                stars = get_mission_stars(mission["id"])
                for s in range(3):
                    cx = rect.x + 29 + s * 22
                    cy = rect.bottom - 23
                    filled = s < stars
                    draw_star(
                        screen,
                        (cx, cy),
                        8,
                        theme.STAR_FILL if filled else theme.SURFACE_MUTED,
                        outline_color=theme.STAR_FILL if filled else theme.BORDER_STRONG,
                    )
            else:
                draw_badge(
                    screen,
                    (rect.x + 20, rect.bottom - 33),
                    "LOCKED",
                    fg=theme.GREY,
                    bg=theme.SURFACE_ALT,
                    border=theme.BORDER,
                    font=get_font(11, bold=True),
                )

            self.buttons.append((rect, index))

        bar = pygame.Rect(30, 598, 1040, 74)
        draw_card(screen, bar, radius=12, header_divider=False)

        selected_mission = MISSIONS[self.selected_index]
        selected_unlocked = is_mission_unlocked(self.selected_index)

        sel_title = get_font(16, bold=True).render(
            f"Selected: {selected_mission['name']}",
            True,
            theme.DARK,
        )
        screen.blit(sel_title, (bar.x + 24, bar.y + 14))

        sel_sub = get_font(13).render(
            f"{algorithm_name(selected_mission['algorithm'])}  ·  {len(selected_mission['processes'])} processes  ·  3-star avg wait ≤ {selected_mission['star3']}",
            True,
            theme.GREY,
        )
        screen.blit(sel_sub, (bar.x + 24, bar.y + 40))

        self.start_rect = pygame.Rect(bar.right - 222, bar.y + 17, 200, 40)
        draw_button(
            screen,
            self.start_rect,
            "Start Mission" if selected_unlocked else "Locked",
            variant="accent",
            disabled=not selected_unlocked,
        )

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MENU"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MENU"

            if self.start_rect.collidepoint(event.pos):
                if is_mission_unlocked(self.selected_index):
                    self.selected_mission = MISSIONS[self.selected_index]
                    return "START_MISSION"

            for rect, index in self.buttons:
                if rect.collidepoint(event.pos):
                    if is_mission_unlocked(index):
                        if self.selected_index != index:
                            self.selected_index = index
                            sound.play("select")
                    else:
                        sound.play("error")

        return None
