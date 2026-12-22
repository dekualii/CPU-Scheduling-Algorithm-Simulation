import pygame

from config import WIDTH, theme
from game.sound import sound
from screens.ui import (
    draw_app_background,
    draw_header,
    draw_card,
    draw_button,
    draw_badge,
    get_font,
)


class LearningScreen:

    def __init__(self):
        self.selected = 0
        self.buttons = []
        self.back_rect = pygame.Rect(WIDTH - 248, 22, 124, 38)

        self.topics = [
            {
                "short": "FCFS",
                "name": "First-Come, First-Served",
                "type": "Non-Preemptive",
                "summary": (
                    "Processes are executed strictly in the order they enter the ready queue. "
                    "Once a process obtains the CPU, it runs to completion without interruption."
                ),
                "sequence": ["P1", "P2", "P3"],
                "pros": [
                    "Simple to understand and straightforward to implement.",
                    "No starvation: every process eventually receives CPU time.",
                ],
                "cons": [
                    "Convoy effect: a single long process delays all shorter jobs behind it.",
                    "Average waiting time can be significantly higher than optimal.",
                ],
                "best_for": "Batch workloads with similar execution durations.",
            },
            {
                "short": "SJF",
                "name": "Shortest Job First",
                "type": "Non-Preemptive",
                "summary": (
                    "Among all processes currently available in the ready queue, the scheduler "
                    "selects the one with the smallest CPU burst time next."
                ),
                "sequence": ["P2", "P3", "P1"],
                "pros": [
                    "Minimizes average waiting time for a given set of available jobs.",
                    "Clears short interactive tasks quickly.",
                ],
                "cons": [
                    "Long processes may suffer starvation if short jobs arrive continuously.",
                    "Requires estimating or knowing burst times in advance.",
                ],
                "best_for": "Known-duration workloads prioritizing low average wait time.",
            },
            {
                "short": "Priority",
                "name": "Priority Scheduling",
                "type": "Non-Preemptive",
                "summary": (
                    "Each process is assigned a numeric priority. When the CPU becomes free, "
                    "the waiting process with the highest priority executes next. "
                    "In CPU Arena, a lower number denotes a higher priority (e.g., 1 before 2)."
                ),
                "sequence": ["P2 (1)", "P3 (2)", "P1 (3)"],
                "pros": [
                    "Ensures critical or time-sensitive tasks run before background jobs.",
                    "Flexible policy for mixed-importance workloads.",
                ],
                "cons": [
                    "Low-priority tasks can experience indefinite starvation.",
                    "Typically requires aging in real operating systems to stay fair.",
                ],
                "best_for": "Systems where task criticality differs significantly.",
            },
            {
                "short": "Round Robin",
                "name": "Round Robin",
                "type": "Preemptive",
                "summary": (
                    "Every process receives a fixed CPU slice called the time quantum. "
                    "If a process is not finished when its quantum expires, it is preempted "
                    "and moved to the back of the ready queue."
                ),
                "sequence": ["P1", "P2", "P3", "P1"],
                "pros": [
                    "Fair CPU allocation with strong responsiveness across all jobs.",
                    "Prevents any single long process from monopolizing the processor.",
                ],
                "cons": [
                    "Very small time quanta increase context-switching overhead.",
                    "Very large quanta degrade behavior toward FCFS.",
                ],
                "best_for": "Time-sharing and interactive multi-user environments.",
            },
        ]

    def _wrap_text(self, text, font, max_w):
        words = text.split()
        lines = []
        current = ""
        for word in words:
            candidate = (current + " " + word).strip()
            if font.size(candidate)[0] <= max_w:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def draw(self, screen):
        draw_app_background(screen)
        self.buttons = []

        draw_header(
            screen,
            "Learning Center",
            subtitle="Reference overview of CPU scheduling algorithms and trade-offs.",
        )
        draw_button(screen, self.back_rect, "Main Menu", variant="secondary")

        nav_rect = pygame.Rect(30, 102, 260, 560)
        draw_card(screen, nav_rect, title="Algorithms")

        mouse = pygame.mouse.get_pos()
        for idx, topic in enumerate(self.topics):
            rect = pygame.Rect(nav_rect.x + 14, nav_rect.y + 56 + idx * 68, nav_rect.width - 28, 56)
            selected = idx == self.selected
            hovered = rect.collidepoint(mouse)

            bg = theme.BLUE_SOFT if selected else (theme.SURFACE_ALT if hovered else theme.WHITE)
            bdr = theme.BLUE if selected else (theme.BORDER_STRONG if hovered else theme.BORDER)
            pygame.draw.rect(screen, bg, rect, border_radius=9)
            pygame.draw.rect(screen, bdr, rect, width=1, border_radius=9)

            if selected:
                pygame.draw.rect(screen, theme.BLUE, pygame.Rect(rect.x, rect.y + 10, 4, rect.height - 20), border_radius=2)

            title_s = get_font(15, bold=True).render(topic["short"], True, theme.BLUE if selected else theme.DARK)
            type_s = get_font(12).render(topic["type"], True, theme.GREY)
            screen.blit(title_s, (rect.x + 16, rect.y + 9))
            screen.blit(type_s, (rect.x + 16, rect.y + 31))

            self.buttons.append((rect, idx))

        note_box = pygame.Rect(nav_rect.x + 14, nav_rect.bottom - 98, nav_rect.width - 28, 82)
        pygame.draw.rect(screen, theme.SURFACE_ALT, note_box, border_radius=8)
        pygame.draw.rect(screen, theme.BORDER, note_box, width=1, border_radius=8)
        n_hdr = get_font(12, bold=True).render("KEY METRICS", True, theme.TEXT_SECONDARY)
        screen.blit(n_hdr, (note_box.x + 12, note_box.y + 10))
        n_body = get_font(12).render("Wait = Turnaround − Burst", True, theme.GREY)
        n_body2 = get_font(12).render("Turnaround = Finish − Arrival", True, theme.GREY)
        screen.blit(n_body, (note_box.x + 12, note_box.y + 33))
        screen.blit(n_body2, (note_box.x + 12, note_box.y + 53))

        topic = self.topics[self.selected]
        panel = pygame.Rect(312, 102, 758, 560)
        is_preemptive = topic["type"] == "Preemptive"
        draw_card(
            screen,
            panel,
            title=topic["short"],
            badge=topic["type"].upper(),
            badge_style=(
                (theme.TEAL, theme.TEAL_SOFT, theme.TEAL_BORDER)
                if is_preemptive
                else (theme.BLUE, theme.BLUE_SOFT, theme.BLUE_BORDER)
            ),
        )

        name_surf = get_font(27, bold=True).render(topic["name"], True, theme.DARK)
        screen.blit(name_surf, (panel.x + 28, panel.y + 60))

        body_font = get_font(15)
        y = panel.y + 105
        for line in self._wrap_text(topic["summary"], body_font, panel.width - 56):
            s = body_font.render(line, True, theme.TEXT_SECONDARY)
            screen.blit(s, (panel.x + 28, y))
            y += 24

        flow_y = max(y + 18, panel.y + 188)
        flow_box = pygame.Rect(panel.x + 28, flow_y, panel.width - 56, 80)
        pygame.draw.rect(screen, theme.SURFACE_ALT, flow_box, border_radius=10)
        pygame.draw.rect(screen, theme.BORDER, flow_box, width=1, border_radius=10)

        f_lbl = get_font(12, bold=True).render("EXAMPLE EXECUTION ORDER", True, theme.GREY)
        screen.blit(f_lbl, (flow_box.x + 16, flow_box.y + 12))

        fx = flow_box.x + 16
        for i, item in enumerate(topic["sequence"]):
            pill = draw_badge(
                screen,
                (fx, flow_box.y + 39),
                item,
                fg=theme.BLUE if i % 2 == 0 else theme.TEAL,
                bg=theme.BLUE_SOFT if i % 2 == 0 else theme.TEAL_SOFT,
                border=theme.BLUE_BORDER if i % 2 == 0 else theme.TEAL_BORDER,
                font=get_font(13, bold=True, mono=True),
                pad_x=12,
                pad_y=5,
            )
            fx = pill.right + 10
            if i < len(topic["sequence"]) - 1:
                arr = get_font(17, bold=True).render("→", True, theme.TEXT_MUTED)
                screen.blit(arr, (fx, flow_box.y + 39))
                fx += arr.get_width() + 10

        col_y = flow_box.bottom + 22
        col_w = (panel.width - 56 - 20) // 2
        col_h = 156

        pros_rect = pygame.Rect(panel.x + 28, col_y, col_w, col_h)
        pygame.draw.rect(screen, theme.GREEN_SOFT, pros_rect, border_radius=10)
        pygame.draw.rect(screen, theme.GREEN_BORDER, pros_rect, width=1, border_radius=10)
        screen.blit(get_font(13, bold=True).render("ADVANTAGES", True, theme.GREEN), (pros_rect.x + 16, pros_rect.y + 14))
        py = pros_rect.y + 42
        for item in topic["pros"]:
            for line in self._wrap_text("• " + item, get_font(14), col_w - 32):
                screen.blit(get_font(14).render(line, True, theme.DARK), (pros_rect.x + 16, py))
                py += 21
            py += 6

        cons_rect = pygame.Rect(pros_rect.right + 20, col_y, col_w, col_h)
        pygame.draw.rect(screen, theme.AMBER_SOFT, cons_rect, border_radius=10)
        pygame.draw.rect(screen, theme.AMBER_BORDER, cons_rect, width=1, border_radius=10)
        screen.blit(get_font(13, bold=True).render("TRADE-OFFS", True, theme.AMBER), (cons_rect.x + 16, cons_rect.y + 14))
        cy = cons_rect.y + 42
        for item in topic["cons"]:
            for line in self._wrap_text("• " + item, get_font(14), col_w - 32):
                screen.blit(get_font(14).render(line, True, theme.DARK), (cons_rect.x + 16, cy))
                cy += 21
            cy += 6

        best_rect = pygame.Rect(panel.x + 28, cons_rect.bottom + 20, panel.width - 56, 58)
        pygame.draw.rect(screen, theme.BLUE_SOFT, best_rect, border_radius=10)
        pygame.draw.rect(screen, theme.BLUE_BORDER, best_rect, width=1, border_radius=10)
        screen.blit(get_font(12, bold=True).render("BEST SUITED FOR", True, theme.BLUE), (best_rect.x + 16, best_rect.y + 9))
        screen.blit(get_font(14).render(topic["best_for"], True, theme.DARK), (best_rect.x + 16, best_rect.y + 29))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "MENU"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MENU"

            for rect, index in self.buttons:
                if rect.collidepoint(event.pos):
                    if self.selected != index:
                        self.selected = index
                        sound.play("select")

        return None
