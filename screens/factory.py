import pygame

from config import WIDTH, theme, PROCESS_COLORS
from game.robot import Robot
from screens.ui import (
    draw_app_background,
    draw_header,
    draw_card,
    draw_button,
    get_font,
)


class FactoryScreen:

    def __init__(self):
        self.back_rect = pygame.Rect(WIDTH - 248, 22, 124, 38)

        self.robots = [
            Robot(168, 250, "P1", PROCESS_COLORS[0]),
            Robot(309, 250, "P2", PROCESS_COLORS[1]),
            Robot(450, 250, "P3", PROCESS_COLORS[2]),
            Robot(591, 250, "P4", PROCESS_COLORS[3]),
        ]

    def draw(self, screen):
        draw_app_background(screen)

        draw_header(
            screen,
            "Simulation Workspace",
            subtitle="CPU Scheduling Environment Overview",
            badge="IDLE",
        )
        draw_button(screen, self.back_rect, "Main Menu", variant="secondary")

        queue_rect = pygame.Rect(30, 108, 700, 250)
        draw_card(
            screen,
            queue_rect,
            title="Ready Queue",
            badge=str(len(self.robots)),
        )

        for robot in self.robots:
            robot.draw(screen)

        cpu_rect = pygame.Rect(756, 108, 314, 250)
        draw_card(
            screen,
            cpu_rect,
            title="Processor (CPU)",
            badge="IDLE",
        )

        bay = pygame.Rect(cpu_rect.x + 52, cpu_rect.y + 76, cpu_rect.width - 104, 120)
        pygame.draw.rect(screen, theme.SURFACE_ALT, bay, border_radius=12)
        pygame.draw.rect(screen, theme.BORDER_STRONG, bay, width=1, border_radius=12)

        cpu_text = get_font(19, bold=True, mono=True).render("CPU", True, theme.BLUE)
        screen.blit(cpu_text, cpu_text.get_rect(center=(bay.centerx, bay.centery - 12)))

        status = get_font(13, bold=True).render("Awaiting Instructions", True, theme.TEXT_MUTED)
        screen.blit(status, status.get_rect(center=(bay.centerx, bay.centery + 16)))

        completed_rect = pygame.Rect(30, 382, 1040, 210)
        draw_card(
            screen,
            completed_rect,
            title="Completed Processes",
            badge="0",
        )

        completed_text = get_font(14).render(
            "Completed processes will appear here after execution.",
            True,
            theme.TEXT_MUTED,
        )
        screen.blit(
            completed_text,
            completed_text.get_rect(center=(completed_rect.centerx, completed_rect.centery + 18)),
        )

        footer = pygame.Rect(30, 614, 1040, 50)
        draw_card(screen, footer, radius=10, header_divider=False)
        status_line = get_font(13, bold=True).render(
            "SYSTEM STATUS:  READY FOR SCHEDULING INSTRUCTIONS",
            True,
            theme.GREY,
        )
        screen.blit(status_line, (footer.x + 20, footer.y + 16))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MENU"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MENU"
        return None
