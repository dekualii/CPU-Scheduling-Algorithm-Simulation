import pygame

from config import WIDTH, theme, PROCESS_COLORS
from core.process import Process
from core.simulation import run_simulation
from game.sound import sound
from screens.ui import (
    draw_app_background,
    draw_header,
    draw_card,
    draw_button,
    draw_badge,
    get_font,
    algorithm_name,
    format_number,
)


class SchedulerScreen:

    def __init__(self):
        self.algorithm = "FCFS"
        self.quantum = 2
        self.mission = None

        self.result = None
        self.buttons = []
        self.back_rect = pygame.Rect(WIDTH - 248, 22, 124, 38)

        self.processes = [
            Process("P1", 0, 5, 2),
            Process("P2", 1, 3, 1),
            Process("P3", 2, 2, 3),
            Process("P4", 3, 4, 2),
        ]

        self.algorithm_buttons = [
            ("FCFS", "First-Come, First-Served", "Non-preemptive · arrival order"),
            ("SJF", "Shortest Job First", "Lowest burst time runs next"),
            ("PRIORITY", "Priority Scheduling", "Lower number = higher priority"),
            ("ROUND_ROBIN", "Round Robin", "Fixed time quantum rotation"),
        ]

    def draw_algorithm_card(self, screen):
        card_rect = pygame.Rect(30, 102, 1040, 168)
        draw_card(
            screen,
            card_rect,
            title="Scheduling Algorithm",
            subtitle="Select a strategy for execution",
            badge=algorithm_name(self.algorithm, short=True),
            badge_style=(theme.BLUE, theme.BLUE_SOFT, theme.BLUE_BORDER),
        )

        mouse = pygame.mouse.get_pos()
        gap = 16
        tile_w = (card_rect.width - 36 - gap * 3) // 4
        tile_h = 98
        y = card_rect.y + 54

        for idx, (value, title, desc) in enumerate(self.algorithm_buttons):
            x = card_rect.x + 18 + idx * (tile_w + gap)
            rect = pygame.Rect(x, y, tile_w, tile_h)
            selected = self.algorithm == value
            hovered = rect.collidepoint(mouse)

            bg = theme.BLUE_SOFT if selected else (theme.SURFACE_ALT if hovered else theme.WHITE)
            bdr = theme.BLUE if selected else (theme.BORDER_STRONG if hovered else theme.BORDER)
            pygame.draw.rect(screen, bg, rect, border_radius=10)
            pygame.draw.rect(screen, bdr, rect, width=2 if selected else 1, border_radius=10)

            radio_c = (rect.right - 18, rect.y + 18)
            pygame.draw.circle(
                screen,
                theme.BLUE if selected else theme.BORDER_STRONG,
                radio_c,
                7,
                width=2 if not selected else 0,
            )
            if selected:
                pygame.draw.circle(screen, theme.ON_ACCENT, radio_c, 3)

            title_surf = get_font(15, bold=True).render(title, True, theme.BLUE if selected else theme.DARK)
            screen.blit(title_surf, (rect.x + 14, rect.y + 15))

            desc_surf = get_font(13).render(desc, True, theme.TEXT_SECONDARY if selected else theme.GREY)
            screen.blit(desc_surf, (rect.x + 14, rect.y + 42))

            tag = "PREEMPTIVE" if value == "ROUND_ROBIN" else "NON-PREEMPTIVE"
            draw_badge(
                screen,
                (rect.x + 14, rect.bottom - 27),
                tag,
                fg=theme.TEAL if value == "ROUND_ROBIN" else theme.GREY,
                bg=theme.TEAL_SOFT if value == "ROUND_ROBIN" else theme.SURFACE_MUTED,
                border=theme.TEAL_BORDER if value == "ROUND_ROBIN" else theme.BORDER,
                font=get_font(11, bold=True),
                pad_x=7,
                pad_y=2,
            )

            self.buttons.append((rect, value))

    def draw_processes(self, screen):
        card_rect = pygame.Rect(30, 290, 1040, 224)
        draw_card(
            screen,
            card_rect,
            title="Process Workload",
            badge=f"{len(self.processes)} processes",
        )

        hdr_rect = pygame.Rect(card_rect.x + 1, card_rect.y + 43, card_rect.width - 2, 32)
        pygame.draw.rect(screen, theme.SURFACE_ALT, hdr_rect)
        pygame.draw.line(screen, theme.BORDER, (hdr_rect.x, hdr_rect.bottom), (hdr_rect.right, hdr_rect.bottom), 1)

        columns = [
            ("PROCESS", card_rect.x + 28, "left"),
            ("ARRIVAL TIME", card_rect.x + 300, "right"),
            ("BURST TIME", card_rect.x + 560, "right"),
            ("PRIORITY", card_rect.x + 810, "right"),
            ("DEADLINE", card_rect.x + 1004, "right"),
        ]

        hdr_font = get_font(12, bold=True)
        for label, cx, align in columns:
            surf = hdr_font.render(label, True, theme.GREY)
            tx = cx if align == "left" else cx - surf.get_width()
            screen.blit(surf, (tx, hdr_rect.y + 8))

        avail_h = card_rect.bottom - hdr_rect.bottom - 8
        row_h = min(30, max(20, avail_h // max(1, len(self.processes))))
        num_font = get_font(14 if row_h >= 24 else 12, mono=True)
        pid_font = get_font(14 if row_h >= 24 else 12, bold=True, mono=True)

        for idx, process in enumerate(self.processes):
            ry = hdr_rect.bottom + 4 + idx * row_h
            if ry + row_h > card_rect.bottom - 4:
                break
            if idx % 2 == 1:
                pygame.draw.rect(
                    screen,
                    theme.SURFACE_ALT,
                    pygame.Rect(card_rect.x + 2, ry, card_rect.width - 4, row_h),
                )

            p_color = PROCESS_COLORS[idx % len(PROCESS_COLORS)]
            pygame.draw.circle(screen, p_color, (card_rect.x + 24, ry + row_h // 2), 4)

            pid_surf = pid_font.render(process.pid, True, theme.DARK)
            screen.blit(pid_surf, (card_rect.x + 36, ry + (row_h - pid_surf.get_height()) // 2))

            deadline = getattr(process, "deadline", None)
            deadline_str = str(deadline) if deadline is not None else "—"

            vals = [
                (str(process.arrival_time), card_rect.x + 300),
                (str(process.burst_time), card_rect.x + 560),
                (str(process.priority), card_rect.x + 810),
                (deadline_str, card_rect.x + 1004),
            ]
            for val, rx in vals:
                s = num_font.render(val, True, theme.TEXT_SECONDARY)
                screen.blit(s, (rx - s.get_width(), ry + (row_h - s.get_height()) // 2))

    def draw_action_bar(self, screen):
        bar = pygame.Rect(30, 534, 1040, 74)
        draw_card(screen, bar, radius=12, header_divider=False)

        y = bar.y + 17

        if self.algorithm == "ROUND_ROBIN":
            lbl = get_font(12, bold=True).render("TIME QUANTUM", True, theme.GREY)
            screen.blit(lbl, (bar.x + 24, y + 12))

            minus_rect = pygame.Rect(bar.x + 140, y + 3, 34, 34)
            draw_button(screen, minus_rect, "-", variant="secondary", disabled=(self.quantum <= 1))
            self.buttons.append((minus_rect, "QUANTUM_DOWN"))

            q_box = pygame.Rect(bar.x + 180, y + 3, 52, 34)
            pygame.draw.rect(screen, theme.SURFACE_ALT, q_box, border_radius=8)
            pygame.draw.rect(screen, theme.BORDER, q_box, width=1, border_radius=8)
            q_val = get_font(15, bold=True, mono=True).render(str(self.quantum), True, theme.DARK)
            screen.blit(q_val, q_val.get_rect(center=q_box.center))

            plus_rect = pygame.Rect(bar.x + 238, y + 3, 34, 34)
            draw_button(screen, plus_rect, "+", variant="secondary")
            self.buttons.append((plus_rect, "QUANTUM_UP"))
        else:
            info = get_font(14).render(
                "Ready to run live step-by-step execution simulation.",
                True,
                theme.GREY,
            )
            screen.blit(info, (bar.x + 24, y + 10))

        run_rect = pygame.Rect(bar.right - 230, y, 206, 40)
        draw_button(screen, run_rect, "Launch Simulation", variant="accent")
        self.buttons.append((run_rect, "RUN"))

    def draw_results_summary(self, screen):
        if not self.result:
            return
        metrics = self.result["metrics"]
        strip = pygame.Rect(30, 622, 1040, 56)
        draw_card(screen, strip, radius=10, header_divider=False)

        items = [
            ("Avg Wait", f"{metrics['average_waiting_time']:.2f}"),
            ("Avg Turnaround", f"{metrics['average_turnaround_time']:.2f}"),
            ("Avg Response", f"{metrics['average_response_time']:.2f}"),
            ("Utilization", f"{metrics['cpu_utilization']:.1f}%"),
            ("Total Time", f"{format_number(metrics['elapsed_time'], 1)}"),
        ]
        x = strip.x + 24
        for label, value in items:
            lbl_s = get_font(12, bold=True).render(label.upper(), True, theme.GREY)
            val_s = get_font(15, bold=True, mono=True).render(value, True, theme.TEAL)
            screen.blit(lbl_s, (x, strip.y + 9))
            screen.blit(val_s, (x, strip.y + 27))
            x += 196

    def draw(self, screen):
        draw_app_background(screen)
        self.buttons = []

        mission_name = self.mission["name"] if self.mission else None
        subtitle = (
            f"Mission: {mission_name}  ·  Configure algorithm and launch"
            if mission_name
            else "Configure your scheduling algorithm and inspect the workload."
        )
        draw_header(
            screen,
            "Scheduling Configuration",
            subtitle=subtitle,
            badge="MISSION" if mission_name else None,
        )

        draw_button(screen, self.back_rect, "Main Menu", variant="secondary")

        self.draw_algorithm_card(screen)
        self.draw_processes(screen)
        self.draw_action_bar(screen)
        self.draw_results_summary(screen)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MENU"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MENU"

            for rect, action in self.buttons:
                if rect.collidepoint(event.pos):
                    if action in ["FCFS", "SJF", "PRIORITY", "ROUND_ROBIN"]:
                        if self.algorithm != action:
                            self.algorithm = action
                            self.result = None
                            sound.play("select")
                    elif action == "QUANTUM_UP":
                        self.quantum += 1
                        sound.play("toggle")
                    elif action == "QUANTUM_DOWN":
                        new_q = max(1, self.quantum - 1)
                        if new_q != self.quantum:
                            self.quantum = new_q
                            sound.play("toggle")
                    elif action == "RUN":
                        self.result = run_simulation(
                            self.processes,
                            self.algorithm,
                            self.quantum,
                        )
                        return "SIMULATION"
                    return None

        return None
