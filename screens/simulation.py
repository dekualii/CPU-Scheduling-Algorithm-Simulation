import pygame

from config import WIDTH, theme, PROCESS_COLORS
from game.robot import Robot
from game.sound import sound
from screens.ui import (
    draw_app_background,
    draw_header,
    draw_card,
    draw_button,
    draw_progress_bar,
    draw_rounded_bar_surface,
    get_font,
    algorithm_name,
    format_number,
)

# Kept for backwards compatibility if anything imports ROBOT_COLORS
ROBOT_COLORS = PROCESS_COLORS


class SimulationScreen:

    def __init__(self, processes, result):
        self.processes = processes
        self.result = result

        self.intervals = result["intervals"]
        self.timeline = result.get("timeline", [])
        self.metrics = result["metrics"]

        self.simulation_time = 0.0
        self.playing = False
        self.speed = 1.0

        self.buttons = []
        self.timeline_rect = pygame.Rect(52, 508, 996, 32)

        self.colors = {
            process.pid: PROCESS_COLORS[i % len(PROCESS_COLORS)]
            for i, process in enumerate(processes)
        }

        self.robots = {
            process.pid: Robot(
                0,
                0,
                process.pid,
                self.colors[process.pid],
                meta=f"Burst {process.burst_time} · Arr {process.arrival_time}",
            )
            for process in processes
        }

        self.ready_rect = pygame.Rect(30, 102, 340, 340)
        self.cpu_rect = pygame.Rect(390, 102, 320, 340)
        self.completed_rect = pygame.Rect(730, 102, 340, 340)
        self.socket_rect = pygame.Rect(442, 186, 216, 132)

        states = self.get_process_states()
        positions = self.get_robot_positions(states)

        for pid, position in positions.items():
            robot = self.robots[pid]
            robot.x, robot.y = position
            robot.target_x, robot.target_y = position
            robot.set_status(states[pid])

        self._sync_audio_state(states)

    def _sync_audio_state(self, states=None):
        if states is None:
            states = self.get_process_states()
        self._last_states = dict(states)
        running = [pid for pid, st in states.items() if st == "RUNNING"]
        self._last_running_pid = running[0] if running else None
        duration = self.metrics["elapsed_time"]
        self._was_completed = self.simulation_time >= duration

    def _emit_transition_sounds(self):
        states = self.get_process_states()
        duration = self.metrics["elapsed_time"]
        completed_now = self.simulation_time >= duration

        if completed_now and not self._was_completed:
            sound.play("complete")
        else:
            newly_done = [
                pid for pid, st in states.items()
                if st == "COMPLETED" and self._last_states.get(pid) != "COMPLETED"
            ]
            if newly_done:
                sound.play("process_done")
            else:
                running = [pid for pid, st in states.items() if st == "RUNNING"]
                cur_running = running[0] if running else None
                if cur_running is not None and cur_running != self._last_running_pid:
                    sound.play("dispatch")

        self._sync_audio_state(states)

    def update(self, dt):
        duration = self.metrics["elapsed_time"]

        if self.playing:
            self.simulation_time += dt * self.speed
            if self.simulation_time >= duration:
                self.simulation_time = duration
                self.playing = False
            self._emit_transition_sounds()

        states = self.get_process_states()
        positions = self.get_robot_positions(states)
        for pid, robot in self.robots.items():
            robot.move_to(*positions[pid])
            robot.set_status(states[pid])
            robot.update(dt)

    def get_process_states(self):
        states = {}

        for process in self.processes:
            if process.arrival_time > self.simulation_time:
                states[process.pid] = "UPCOMING"
                continue

            process_intervals = [
                item for item in self.intervals
                if item["pid"] == process.pid
            ]

            if not process_intervals:
                states[process.pid] = "UPCOMING"
                continue

            completion = max(
                item["completion_time"] for item in process_intervals
            )

            if self.simulation_time >= completion:
                states[process.pid] = "COMPLETED"
            elif any(
                item["start_time"] <= self.simulation_time < item["completion_time"]
                for item in process_intervals
            ):
                states[process.pid] = "RUNNING"
            else:
                states[process.pid] = "READY"

        return states

    def _compute_grid_layout(self, panel_rect, count):
        usable_x = panel_rect.x + 18
        usable_y = panel_rect.y + 56
        usable_w = panel_rect.width - 36
        usable_h = panel_rect.height - 72

        cols = 2
        gap_x = 12
        gap_y = 12

        rows = max(1, (count + cols - 1) // cols)
        if rows > 4:
            cols = 3
            gap_x = 8
            gap_y = 8
            rows = max(1, (count + cols - 1) // cols)

        node_w = (usable_w - gap_x * (cols - 1)) // cols
        node_h = min(62, max(42, (usable_h - gap_y * (rows - 1)) // max(1, min(rows, 4))))
        if rows > 4:
            node_h = max(36, (usable_h - gap_y * (rows - 1)) // rows)

        positions = []
        for i in range(count):
            r = i // cols
            c = i % cols
            cx = usable_x + c * (node_w + gap_x) + node_w // 2
            cy = usable_y + r * (node_h + gap_y) + node_h // 2
            positions.append((cx, cy))

        return (node_w, node_h), positions

    def get_robot_positions(self, states):
        positions = {}

        ready = [p for p in self.processes if states[p.pid] == "READY"]
        completed = [p for p in self.processes if states[p.pid] == "COMPLETED"]
        running = [p for p in self.processes if states[p.pid] == "RUNNING"]
        upcoming = [p for p in self.processes if states[p.pid] == "UPCOMING"]

        _, ready_coords = self._compute_grid_layout(self.ready_rect, len(ready))
        for process, coord in zip(ready, ready_coords):
            positions[process.pid] = coord

        _, comp_coords = self._compute_grid_layout(self.completed_rect, len(completed))
        for process, coord in zip(completed, comp_coords):
            positions[process.pid] = coord

        for process in running:
            positions[process.pid] = (self.socket_rect.centerx, self.socket_rect.centery)

        for i, process in enumerate(upcoming):
            positions[process.pid] = (-160, 500 + i * 24)

        return positions

    def _get_active_interval(self, pid):
        for item in self.intervals:
            if (
                item["pid"] == pid
                and item["start_time"] <= self.simulation_time < item["completion_time"]
            ):
                return item
        return None

    def _draw_connector_arrow(self, screen, x1, x2, y, active=False):
        color = theme.BLUE if active else theme.BORDER_STRONG
        pygame.draw.line(screen, color, (x1, y), (x2 - 4, y), 2)
        pygame.draw.polygon(
            screen,
            color,
            [(x2, y), (x2 - 7, y - 4), (x2 - 7, y + 4)],
        )

    def _draw_cpu_socket(self, screen, running_process):
        socket = self.socket_rect
        active = running_process is not None

        pin_color = theme.BLUE_BORDER if active else theme.BORDER
        for offset in (-64, -32, 0, 32, 64):
            px = socket.centerx + offset
            pygame.draw.line(screen, pin_color, (px, socket.top - 7), (px, socket.top), 2)
            pygame.draw.line(screen, pin_color, (px, socket.bottom), (px, socket.bottom + 7), 2)

        bg = theme.BLUE_SOFT if active else theme.SURFACE_ALT
        bdr = theme.BLUE if active else theme.BORDER_STRONG

        pygame.draw.rect(screen, bg, socket, border_radius=14)
        pygame.draw.rect(screen, bdr, socket, width=2 if active else 1, border_radius=14)

        tick_c = theme.BLUE if active else theme.BORDER_STRONG
        t = 10
        m = 10
        pygame.draw.lines(screen, tick_c, False, [(socket.x + m, socket.y + m + t), (socket.x + m, socket.y + m), (socket.x + m + t, socket.y + m)], 2)
        pygame.draw.lines(screen, tick_c, False, [(socket.right - m - t, socket.y + m), (socket.right - m, socket.y + m), (socket.right - m, socket.y + m + t)], 2)
        pygame.draw.lines(screen, tick_c, False, [(socket.x + m, socket.bottom - m - t), (socket.x + m, socket.bottom - m), (socket.x + m + t, socket.bottom - m)], 2)
        pygame.draw.lines(screen, tick_c, False, [(socket.right - m - t, socket.bottom - m), (socket.right - m, socket.bottom - m), (socket.right - m, socket.bottom - m - t)], 2)

        if running_process:
            interval = self._get_active_interval(running_process.pid)
            if interval:
                span = max(1e-6, interval["completion_time"] - interval["start_time"])
                frac = (self.simulation_time - interval["start_time"]) / span
                bar_rect = pygame.Rect(socket.x + 28, socket.bottom + 24, socket.width - 56, 9)
                draw_progress_bar(
                    screen,
                    bar_rect,
                    frac,
                    fill=self.colors[running_process.pid],
                    track=theme.SURFACE_MUTED,
                    radius=4,
                )
                meta = (
                    f"Slice {format_number(interval['start_time'], 1)} → "
                    f"{format_number(interval['completion_time'], 1)}"
                )
                meta_surf = get_font(13, mono=True).render(meta, True, theme.TEXT_SECONDARY)
                screen.blit(meta_surf, meta_surf.get_rect(center=(socket.centerx, socket.bottom + 49)))

                active_label = get_font(14, bold=True).render(
                    f"Executing {running_process.pid}", True, theme.DARK
                )
                screen.blit(active_label, active_label.get_rect(center=(socket.centerx, socket.bottom + 74)))
        else:
            idle_title = get_font(15, bold=True).render("IDLE", True, theme.GREY)
            screen.blit(idle_title, idle_title.get_rect(center=(socket.centerx, socket.centery - 7)))
            idle_sub = get_font(13).render("Awaiting next process", True, theme.TEXT_MUTED)
            screen.blit(idle_sub, idle_sub.get_rect(center=(socket.centerx, socket.centery + 17)))

            duration = self.metrics["elapsed_time"]
            if self.simulation_time >= duration and duration > 0:
                done_surf = get_font(14, bold=True).render(
                    "All processes completed", True, theme.TEAL
                )
                screen.blit(done_surf, done_surf.get_rect(center=(socket.centerx, socket.bottom + 48)))

    def _draw_timeline_panel(self, screen, states):
        panel_rect = pygame.Rect(30, 462, 1040, 114)
        upcoming = [p.pid for p in self.processes if states[p.pid] == "UPCOMING"]
        upcoming_label = "Pending: " + ", ".join(upcoming) if upcoming else "All arrived"
        upcoming_style = (
            (theme.GREY, theme.SURFACE_MUTED, theme.BORDER)
            if upcoming
            else (theme.TEAL, theme.TEAL_SOFT, theme.TEAL_BORDER)
        )

        draw_card(
            screen,
            panel_rect,
            title="Execution Timeline",
            subtitle="Click to scrub",
            badge=upcoming_label,
            badge_style=upcoming_style,
        )

        bar = self.timeline_rect
        bar_surf = pygame.Surface((bar.width, bar.height), pygame.SRCALPHA)
        bar_surf.fill(theme.SURFACE_MUTED)

        duration = self.metrics["elapsed_time"]
        if duration <= 0:
            return

        last_tick_x = -999
        tick_font = get_font(12, mono=True)
        seg_font = get_font(12, bold=True, mono=True)

        future_mix = theme.FUTURE_TINT
        target_bg = theme.WHITE if theme.is_dark else (255, 255, 255)

        for item in self.timeline:
            start = item["start_time"]
            end = item["completion_time"]

            lx1 = int((start / duration) * bar.width)
            lx2 = int((end / duration) * bar.width)
            w = max(1, lx2 - lx1)
            seg_local = pygame.Rect(lx1, 0, w, bar.height)
            x1 = bar.x + lx1

            if item["type"] == "idle":
                base_color = theme.IDLE_SEG
                future_color = theme.IDLE_FUTURE
                label = "IDLE"
                text_color = theme.DARK if theme.is_dark else theme.GREY
            else:
                c = self.colors[item["pid"]]
                base_color = c
                future_color = (
                    int(c[0] * (1.0 - future_mix) + target_bg[0] * future_mix),
                    int(c[1] * (1.0 - future_mix) + target_bg[1] * future_mix),
                    int(c[2] * (1.0 - future_mix) + target_bg[2] * future_mix),
                )
                label = item["pid"]
                text_color = theme.ON_ACCENT

            pygame.draw.rect(bar_surf, future_color, seg_local)

            if self.simulation_time > start:
                elapsed_end = min(end, self.simulation_time)
                ex2 = int((elapsed_end / duration) * bar.width)
                ew = max(1, ex2 - lx1)
                pygame.draw.rect(bar_surf, base_color, pygame.Rect(lx1, 0, ew, bar.height))

            if lx1 > 0:
                pygame.draw.line(bar_surf, theme.WHITE, (lx1, 0), (lx1, bar.height), 1)

            if w >= 34:
                is_future = self.simulation_time <= start + (end - start) * 0.35
                if item["type"] == "idle":
                    txt_c = text_color
                elif is_future and not theme.is_dark:
                    txt_c = theme.DARK
                else:
                    txt_c = theme.ON_ACCENT
                t_surf = seg_font.render(label, True, txt_c)
                bar_surf.blit(t_surf, t_surf.get_rect(center=seg_local.center))

            if x1 - last_tick_x >= 32:
                tick_surf = tick_font.render(format_number(start, 1), True, theme.GREY)
                screen.blit(tick_surf, (x1 - tick_surf.get_width() // 2, bar.bottom + 5))
                last_tick_x = x1

        mask = draw_rounded_bar_surface(bar.width, bar.height, radius=6)
        bar_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(bar_surf, bar.topleft)

        end_surf = tick_font.render(format_number(duration, 1), True, theme.GREY)
        screen.blit(end_surf, (bar.right - end_surf.get_width(), bar.bottom + 5))

        pygame.draw.rect(screen, theme.BORDER_STRONG, bar, width=1, border_radius=6)

        head_x = bar.x + int((min(self.simulation_time, duration) / duration) * bar.width)
        pygame.draw.line(screen, theme.DARK, (head_x, bar.y - 4), (head_x, bar.bottom + 4), 2)
        pygame.draw.circle(screen, theme.DARK, (head_x, bar.y - 4), 4)

    def _draw_controls_bar(self, screen):
        bar_rect = pygame.Rect(30, 594, 1040, 74)
        draw_card(screen, bar_rect, radius=12, header_divider=False)

        duration = self.metrics["elapsed_time"]
        completed = self.simulation_time >= duration

        y = bar_rect.y + 17
        h = 40

        play_label = "Pause" if self.playing else ("Restart" if completed and duration > 0 else "Play")
        play_action = "PAUSE" if self.playing else ("RESTART_AND_PLAY" if completed and duration > 0 else "PLAY")
        r_play = pygame.Rect(50, y, 124, h)
        draw_button(screen, r_play, play_label, variant="primary", font=get_font(14, bold=True))
        self.buttons.append((r_play, play_action))

        r_step = pygame.Rect(184, y, 94, h)
        draw_button(screen, r_step, "Step +1", variant="secondary", disabled=completed)
        self.buttons.append((r_step, "STEP"))

        r_reset = pygame.Rect(288, y, 86, h)
        draw_button(screen, r_reset, "Reset", variant="secondary", disabled=(self.simulation_time == 0))
        self.buttons.append((r_reset, "RESTART"))

        pygame.draw.line(screen, theme.BORDER, (394, y + 6), (394, y + h - 6), 1)

        speed_lbl = get_font(12, bold=True).render("SPEED", True, theme.GREY)
        screen.blit(speed_lbl, (412, y + 12))

        r_slow = pygame.Rect(464, y + 3, 34, 34)
        draw_button(screen, r_slow, "-", variant="secondary", disabled=(self.speed <= 0.5))
        self.buttons.append((r_slow, "SLOW"))

        spd_box = pygame.Rect(504, y + 3, 66, 34)
        pygame.draw.rect(screen, theme.SURFACE_ALT, spd_box, border_radius=8)
        pygame.draw.rect(screen, theme.BORDER, spd_box, width=1, border_radius=8)
        spd_surf = get_font(14, bold=True, mono=True).render(f"{self.speed:.1f}x", True, theme.DARK)
        screen.blit(spd_surf, spd_surf.get_rect(center=spd_box.center))

        r_fast = pygame.Rect(576, y + 3, 34, 34)
        draw_button(screen, r_fast, "+", variant="secondary", disabled=(self.speed >= 5.0))
        self.buttons.append((r_fast, "FAST"))

        r_results = pygame.Rect(760, y, 162, h)
        draw_button(
            screen,
            r_results,
            "View Results",
            variant="accent",
            disabled=not completed,
        )
        self.buttons.append((r_results, "RESULTS"))

        r_back = pygame.Rect(934, y, 116, h)
        draw_button(screen, r_back, "Back", variant="secondary")
        self.buttons.append((r_back, "BACK"))

    def draw(self, screen):
        draw_app_background(screen)
        self.buttons = []

        states = self.get_process_states()
        positions = self.get_robot_positions(states)

        duration = self.metrics["elapsed_time"]
        is_completed = self.simulation_time >= duration

        if self.playing:
            state_badge = "RUNNING"
            state_style = (theme.GREEN, theme.GREEN_SOFT, theme.GREEN_BORDER)
        elif is_completed:
            state_badge = "COMPLETED"
            state_style = (theme.TEAL, theme.TEAL_SOFT, theme.TEAL_BORDER)
        elif self.simulation_time > 0:
            state_badge = "PAUSED"
            state_style = (theme.AMBER, theme.AMBER_SOFT, theme.AMBER_BORDER)
        else:
            state_badge = "READY"
            state_style = (theme.BLUE, theme.BLUE_SOFT, theme.BLUE_BORDER)

        algo_label = algorithm_name(self.result["algorithm"])
        subtitle = f"{algo_label}  ·  {len(self.processes)} processes"
        draw_header(
            screen,
            "Execution Simulation",
            subtitle=subtitle,
            badge=state_badge,
            badge_style=state_style,
        )

        # Clock pill (leaves space for Theme + Mute buttons on far right)
        clock_rect = pygame.Rect(WIDTH - 344, 22, 220, 40)
        pygame.draw.rect(screen, theme.SURFACE_ALT, clock_rect, border_radius=10)
        pygame.draw.rect(screen, theme.BORDER, clock_rect, width=1, border_radius=10)
        t_lbl = get_font(12, bold=True).render("TIME", True, theme.GREY)
        screen.blit(t_lbl, (clock_rect.x + 14, clock_rect.y + 12))
        t_val = get_font(17, bold=True, mono=True).render(
            f"{self.simulation_time:.1f} / {format_number(duration, 1)}",
            True,
            theme.BLUE if self.playing else (theme.TEAL if is_completed else theme.DARK),
        )
        screen.blit(t_val, (clock_rect.right - 14 - t_val.get_width(), clock_rect.y + 9))

        # READY QUEUE
        ready = [p for p in self.processes if states[p.pid] == "READY"]
        draw_card(
            screen,
            self.ready_rect,
            title="Ready Queue",
            badge=str(len(ready)),
            badge_style=(
                (theme.AMBER, theme.AMBER_SOFT, theme.AMBER_BORDER)
                if ready
                else (theme.GREY, theme.SURFACE_MUTED, theme.BORDER)
            ),
        )
        ready_size, _ = self._compute_grid_layout(self.ready_rect, len(ready))
        for process in ready:
            x, y = positions[process.pid]
            robot = self.robots[process.pid]
            robot.move_to(x, y)
            robot.set_status("READY")
            robot.draw(screen, size=ready_size)

        if not ready:
            empty = get_font(14).render("Queue is empty", True, theme.TEXT_MUTED)
            screen.blit(empty, empty.get_rect(center=(self.ready_rect.centerx, self.ready_rect.centery + 18)))

        # CPU STATION
        running = [p for p in self.processes if states[p.pid] == "RUNNING"]
        running_proc = running[0] if running else None
        draw_card(
            screen,
            self.cpu_rect,
            title="Processor (CPU)",
            badge="ACTIVE" if running_proc else "IDLE",
            badge_style=(
                (theme.GREEN, theme.GREEN_SOFT, theme.GREEN_BORDER)
                if running_proc
                else (theme.GREY, theme.SURFACE_MUTED, theme.BORDER)
            ),
        )
        self._draw_cpu_socket(screen, running_proc)

        if running_proc:
            x, y = positions[running_proc.pid]
            robot = self.robots[running_proc.pid]
            robot.move_to(x, y)
            robot.set_status("RUNNING")
            robot.draw(screen, size=(170, 74))

        # COMPLETED
        completed = [p for p in self.processes if states[p.pid] == "COMPLETED"]
        draw_card(
            screen,
            self.completed_rect,
            title="Completed",
            badge=f"{len(completed)}/{len(self.processes)}",
            badge_style=(
                (theme.TEAL, theme.TEAL_SOFT, theme.TEAL_BORDER)
                if completed
                else (theme.GREY, theme.SURFACE_MUTED, theme.BORDER)
            ),
        )
        comp_size, _ = self._compute_grid_layout(self.completed_rect, len(completed))
        for process in completed:
            x, y = positions[process.pid]
            robot = self.robots[process.pid]
            robot.move_to(x, y)
            robot.set_status("COMPLETED")
            robot.draw(screen, size=comp_size)

        if not completed:
            empty = get_font(14).render("No completed processes yet", True, theme.TEXT_MUTED)
            screen.blit(empty, empty.get_rect(center=(self.completed_rect.centerx, self.completed_rect.centery + 18)))

        self._draw_connector_arrow(screen, self.ready_rect.right + 2, self.cpu_rect.left - 2, 260, active=bool(ready and not running_proc))
        self._draw_connector_arrow(screen, self.cpu_rect.right + 2, self.completed_rect.left - 2, 260, active=bool(running_proc))

        self._draw_timeline_panel(screen, states)
        self._draw_controls_bar(screen)

    def handle_event(self, event):
        duration = self.metrics["elapsed_time"]

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if self.playing:
                    self.playing = False
                    sound.play("pause")
                elif self.simulation_time < duration:
                    self.playing = True
                    sound.play("start")
                else:
                    self.simulation_time = 0.0
                    self.playing = True
                    self._sync_audio_state()
                    sound.play("start")
            elif event.key == pygame.K_RIGHT:
                self.playing = False
                prev = self.simulation_time
                self.simulation_time = min(self.simulation_time + 1, duration)
                if self.simulation_time != prev:
                    self._emit_transition_sounds()
            elif event.key == pygame.K_LEFT:
                self.playing = False
                prev = self.simulation_time
                self.simulation_time = max(0.0, self.simulation_time - 1)
                if self.simulation_time != prev:
                    self._sync_audio_state()
                    sound.play("toggle")
            elif event.key == pygame.K_r:
                self.simulation_time = 0.0
                self.playing = False
                self._sync_audio_state()
                sound.play("click")
            elif event.key == pygame.K_ESCAPE:
                self.playing = False
                return "SCHEDULER"
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.timeline_rect.collidepoint(event.pos) and duration > 0:
                ratio = (event.pos[0] - self.timeline_rect.x) / self.timeline_rect.width
                self.simulation_time = max(0.0, min(duration, ratio * duration))
                self.playing = False
                self._sync_audio_state()
                sound.play("toggle")
                return None

            for rect, action in self.buttons:
                if rect.collidepoint(event.pos):
                    if action == "PLAY":
                        if self.simulation_time < duration:
                            self.playing = True
                            sound.play("start")
                    elif action == "RESTART_AND_PLAY":
                        self.simulation_time = 0.0
                        self.playing = True
                        self._sync_audio_state()
                        sound.play("start")
                    elif action == "PAUSE":
                        self.playing = False
                        sound.play("pause")
                    elif action == "STEP":
                        self.playing = False
                        prev = self.simulation_time
                        self.simulation_time = min(self.simulation_time + 1, duration)
                        if self.simulation_time != prev:
                            self._emit_transition_sounds()
                    elif action == "RESTART":
                        self.simulation_time = 0.0
                        self.playing = False
                        self._sync_audio_state()
                        sound.play("click")
                    elif action == "SLOW":
                        new_spd = max(0.5, round(self.speed - 0.5, 1))
                        if new_spd != self.speed:
                            self.speed = new_spd
                            sound.play("toggle")
                    elif action == "FAST":
                        new_spd = min(5.0, round(self.speed + 0.5, 1))
                        if new_spd != self.speed:
                            self.speed = new_spd
                            sound.play("toggle")
                    elif action == "BACK":
                        self.playing = False
                        return "SCHEDULER"
                    elif action == "RESULTS":
                        if self.simulation_time >= duration:
                            self.playing = False
                            return "RESULTS"
                    return None

        return None
