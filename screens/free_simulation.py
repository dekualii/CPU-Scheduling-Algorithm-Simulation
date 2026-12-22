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
    get_font,
    algorithm_name,
)


class FreeSimulationScreen:

    def __init__(self):
        self.fields = {
            "PID": "",
            "Arrival": "0",
            "Burst": "5",
            "Priority": "1",
        }
        self.placeholders = {
            "PID": "e.g. P1",
            "Arrival": "0",
            "Burst": "1+",
            "Priority": "1 (highest)",
        }

        self.field_rects = {}
        self.focused = "PID"

        self.processes = []
        self.algorithm = "FCFS"
        self.quantum = 2

        self.buttons = []
        self.back_rect = pygame.Rect(WIDTH - 248, 22, 124, 38)

        self.message = "Add one or more processes to build a custom workload."
        self.message_type = "info"

        self.algorithms = [
            ("FCFS", "FCFS"),
            ("SJF", "SJF"),
            ("Priority", "PRIORITY"),
            ("Round Robin", "ROUND_ROBIN"),
        ]

    def _draw_input_field(self, screen, key, label, rect):
        focused = self.focused == key
        lbl_surf = get_font(13, bold=True).render(label, True, theme.TEXT_SECONDARY)
        screen.blit(lbl_surf, (rect.x, rect.y - 20))

        bg = theme.SURFACE_ALT if theme.is_dark else theme.WHITE
        bdr = theme.BLUE if focused else theme.BORDER
        pygame.draw.rect(screen, bg, rect, border_radius=8)
        pygame.draw.rect(screen, bdr, rect, width=2 if focused else 1, border_radius=8)

        value = self.fields[key]
        if value:
            txt_surf = get_font(15, mono=True).render(value, True, theme.DARK)
            screen.blit(txt_surf, (rect.x + 12, rect.y + (rect.height - txt_surf.get_height()) // 2))
            cursor_x = rect.x + 12 + txt_surf.get_width() + 2
        else:
            ph_surf = get_font(14).render(self.placeholders[key], True, theme.TEXT_MUTED)
            screen.blit(ph_surf, (rect.x + 12, rect.y + (rect.height - ph_surf.get_height()) // 2))
            cursor_x = rect.x + 12

        if focused and (pygame.time.get_ticks() // 500) % 2 == 0:
            pygame.draw.line(screen, theme.BLUE, (cursor_x, rect.y + 8), (cursor_x, rect.bottom - 8), 2)

        self.field_rects[key] = rect

    def draw(self, screen):
        draw_app_background(screen)
        self.buttons = []

        draw_header(
            screen,
            "Free Simulation",
            subtitle="Design a custom workload and experiment with scheduling strategies.",
        )
        draw_button(screen, self.back_rect, "Main Menu", variant="secondary")

        form_rect = pygame.Rect(30, 102, 460, 326)
        draw_card(screen, form_rect, title="Add Process")

        self.field_rects = {}
        half_w = (form_rect.width - 52) // 2

        self._draw_input_field(screen, "PID", "Process ID", pygame.Rect(form_rect.x + 18, form_rect.y + 80, half_w, 38))
        self._draw_input_field(screen, "Arrival", "Arrival Time", pygame.Rect(form_rect.x + 34 + half_w, form_rect.y + 80, half_w, 38))
        self._draw_input_field(screen, "Burst", "Burst Time", pygame.Rect(form_rect.x + 18, form_rect.y + 152, half_w, 38))
        self._draw_input_field(screen, "Priority", "Priority (lower = higher)", pygame.Rect(form_rect.x + 34 + half_w, form_rect.y + 152, half_w, 38))

        add_rect = pygame.Rect(form_rect.x + 18, form_rect.y + 216, form_rect.width - 36, 40)
        draw_button(screen, add_rect, "Add to Workload", variant="primary")
        self.buttons.append((add_rect, "ADD"))

        hint = get_font(12).render("Tip: Tab switches fields · Enter adds process.", True, theme.GREY)
        screen.blit(hint, (form_rect.x + 18, form_rect.y + 266))

        msg_fg = theme.TEAL if self.message_type == "ok" else (theme.RED if self.message_type == "error" else theme.TEXT_SECONDARY)
        msg_bg = theme.TEAL_SOFT if self.message_type == "ok" else (theme.RED_SOFT if self.message_type == "error" else theme.SURFACE_ALT)
        msg_bdr = theme.TEAL_BORDER if self.message_type == "ok" else (theme.RED_BORDER if self.message_type == "error" else theme.BORDER)
        banner = pygame.Rect(form_rect.x + 18, form_rect.bottom - 38, form_rect.width - 36, 28)
        pygame.draw.rect(screen, msg_bg, banner, border_radius=6)
        pygame.draw.rect(screen, msg_bdr, banner, width=1, border_radius=6)
        msg_surf = get_font(13).render(self.message, True, msg_fg)
        screen.blit(msg_surf, (banner.x + 10, banner.y + (banner.height - msg_surf.get_height()) // 2))

        table_rect = pygame.Rect(510, 102, 560, 326)
        draw_card(
            screen,
            table_rect,
            title="Custom Workload",
            badge=f"{len(self.processes)} processes",
        )

        hdr = pygame.Rect(table_rect.x + 1, table_rect.y + 43, table_rect.width - 2, 31)
        pygame.draw.rect(screen, theme.SURFACE_ALT, hdr)
        pygame.draw.line(screen, theme.BORDER, (hdr.x, hdr.bottom), (hdr.right, hdr.bottom), 1)

        hdr_font = get_font(12, bold=True)
        for label, x in [("PROCESS", 538), ("ARRIVAL", 648), ("BURST", 748), ("PRIORITY", 848), ("ACTION", 974)]:
            s = hdr_font.render(label, True, theme.GREY)
            screen.blit(s, (x, hdr.y + 8))

        if not self.processes:
            empty_t = get_font(15, bold=True).render("No processes yet", True, theme.GREY)
            empty_s = get_font(13).render("Use the form on the left to add processes.", True, theme.TEXT_MUTED)
            screen.blit(empty_t, empty_t.get_rect(center=(table_rect.centerx, table_rect.centery + 8)))
            screen.blit(empty_s, empty_s.get_rect(center=(table_rect.centerx, table_rect.centery + 32)))
        else:
            avail_h = table_rect.bottom - hdr.bottom - 10
            row_h = min(32, max(24, avail_h // max(1, len(self.processes))))
            cell_font = get_font(14, mono=True)
            pid_font = get_font(14, bold=True, mono=True)

            for idx, process in enumerate(self.processes):
                ry = hdr.bottom + 4 + idx * row_h
                if ry + row_h > table_rect.bottom - 4:
                    break
                if idx % 2 == 1:
                    pygame.draw.rect(screen, theme.SURFACE_ALT, pygame.Rect(table_rect.x + 2, ry, table_rect.width - 4, row_h))

                p_color = PROCESS_COLORS[idx % len(PROCESS_COLORS)]
                pygame.draw.circle(screen, p_color, (530, ry + row_h // 2), 4)

                p_surf = pid_font.render(process.pid, True, theme.DARK)
                screen.blit(p_surf, (542, ry + (row_h - p_surf.get_height()) // 2))

                for val, vx in [(process.arrival_time, 668), (process.burst_time, 764), (process.priority, 872)]:
                    s = cell_font.render(str(val), True, theme.TEXT_SECONDARY)
                    screen.blit(s, (vx - s.get_width() // 2, ry + (row_h - s.get_height()) // 2))

                rm_h = max(22, row_h - 6)
                rm_rect = pygame.Rect(962, ry + (row_h - rm_h) // 2, 74, rm_h)
                draw_button(screen, rm_rect, "Remove", variant="danger", font=get_font(12, bold=True), radius=6)
                self.buttons.append((rm_rect, f"REMOVE_{process.pid}"))

        algo_rect = pygame.Rect(30, 448, 1040, 120)
        draw_card(
            screen,
            algo_rect,
            title="Select Algorithm",
            badge=algorithm_name(self.algorithm, short=True),
            badge_style=(theme.BLUE, theme.BLUE_SOFT, theme.BLUE_BORDER),
        )

        btn_w = 180
        gap = 14
        for idx, (label, value) in enumerate(self.algorithms):
            rect = pygame.Rect(algo_rect.x + 18 + idx * (btn_w + gap), algo_rect.y + 56, btn_w, 46)
            draw_button(
                screen,
                rect,
                label,
                variant="tab",
                active=(self.algorithm == value),
                font=get_font(14, bold=True),
            )
            self.buttons.append((rect, value))

        if self.algorithm == "ROUND_ROBIN":
            q_lbl = get_font(12, bold=True).render("QUANTUM", True, theme.GREY)
            screen.blit(q_lbl, (824, algo_rect.y + 71))

            r_down = pygame.Rect(904, algo_rect.y + 62, 34, 34)
            draw_button(screen, r_down, "-", variant="secondary", disabled=(self.quantum <= 1))
            self.buttons.append((r_down, "QUANTUM_DOWN"))

            q_box = pygame.Rect(944, algo_rect.y + 62, 50, 34)
            pygame.draw.rect(screen, theme.SURFACE_ALT, q_box, border_radius=8)
            pygame.draw.rect(screen, theme.BORDER, q_box, width=1, border_radius=8)
            q_val = get_font(15, bold=True, mono=True).render(str(self.quantum), True, theme.DARK)
            screen.blit(q_val, q_val.get_rect(center=q_box.center))

            r_up = pygame.Rect(1000, algo_rect.y + 62, 34, 34)
            draw_button(screen, r_up, "+", variant="secondary")
            self.buttons.append((r_up, "QUANTUM_UP"))

        footer = pygame.Rect(30, 588, 1040, 74)
        draw_card(screen, footer, radius=12, header_divider=False)

        clear_rect = pygame.Rect(footer.x + 20, footer.y + 17, 148, 40)
        draw_button(screen, clear_rect, "Clear Workload", variant="danger", disabled=(not self.processes))
        self.buttons.append((clear_rect, "CLEAR"))

        run_rect = pygame.Rect(footer.right - 226, footer.y + 17, 206, 40)
        draw_button(screen, run_rect, "Launch Simulation", variant="accent", disabled=(not self.processes))
        self.buttons.append((run_rect, "RUN"))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "MENU"

            self.focused = None
            for key, rect in self.field_rects.items():
                if rect.collidepoint(event.pos):
                    self.focused = key
                    return None

            for rect, action in self.buttons:
                if rect.collidepoint(event.pos):
                    if action in ["FCFS", "SJF", "PRIORITY", "ROUND_ROBIN"]:
                        if self.algorithm != action:
                            self.algorithm = action
                            sound.play("select")
                    elif action == "QUANTUM_UP":
                        self.quantum += 1
                        sound.play("toggle")
                    elif action == "QUANTUM_DOWN":
                        new_q = max(1, self.quantum - 1)
                        if new_q != self.quantum:
                            self.quantum = new_q
                            sound.play("toggle")
                    elif action == "ADD":
                        self.add_process()
                    elif action == "CLEAR":
                        if self.processes:
                            self.processes.clear()
                            self.message = "Workload cleared."
                            self.message_type = "info"
                            sound.play("remove")
                    elif action.startswith("REMOVE_"):
                        pid = action.replace("REMOVE_", "")
                        self.processes = [p for p in self.processes if p.pid != pid]
                        self.message = f"Removed {pid}."
                        self.message_type = "info"
                        sound.play("remove")
                    elif action == "RUN":
                        if not self.processes:
                            self.message = "Add at least one process first."
                            self.message_type = "error"
                            sound.play("error")
                            return None
                        self.result = run_simulation(
                            self.processes,
                            self.algorithm,
                            self.quantum,
                        )
                        return "FREE_SIMULATION_READY"
                    return None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "MENU"
            if self.focused:
                key = self.focused
                value = self.fields[key]

                if event.key == pygame.K_RETURN:
                    self.add_process()
                elif event.key == pygame.K_BACKSPACE:
                    self.fields[key] = value[:-1]
                elif event.key == pygame.K_TAB:
                    keys = list(self.fields.keys())
                    index = keys.index(key)
                    self.focused = keys[(index + 1) % len(keys)]
                elif event.unicode.isprintable():
                    if key == "PID":
                        if len(value) < 6 and event.unicode.isalnum():
                            self.fields[key] += event.unicode.upper()
                    elif event.unicode.isdigit() and len(value) < 4:
                        self.fields[key] += event.unicode

        return None

    def add_process(self):
        try:
            pid = self.fields["PID"].strip()
            if not pid:
                raise ValueError("Enter a process ID.")
            if any(p.pid == pid for p in self.processes):
                raise ValueError(f"{pid} already exists in workload.")

            process = Process(
                pid,
                int(self.fields["Arrival"]),
                int(self.fields["Burst"]),
                int(self.fields["Priority"]),
            )
            self.processes.append(process)
            self.fields["PID"] = ""
            self.message = f"Added {pid} to workload."
            self.message_type = "ok"
            sound.play("add")
        except ValueError as error:
            self.message = str(error)
            self.message_type = "error"
            sound.play("error")
