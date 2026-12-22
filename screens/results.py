import math
import pygame

from config import WIDTH, theme, PROCESS_COLORS
from screens.ui import (
    draw_app_background,
    draw_header,
    draw_card,
    draw_button,
    draw_kpi_card,
    draw_rounded_bar_surface,
    get_font,
    algorithm_name,
    format_number,
)


class ResultsScreen:

    def __init__(self, processes, result):
        self.processes = processes
        self.result = result
        self.metrics = result["metrics"]

        self.back_rect = pygame.Rect(WIDTH - 290, 22, 166, 38)
        self.score = self.calculate_score()

        self.process_colors = {
            p.pid: PROCESS_COLORS[i % len(PROCESS_COLORS)]
            for i, p in enumerate(self.processes)
        }

    def calculate_score(self):
        elapsed = self.metrics["elapsed_time"]
        if elapsed == 0:
            return 0

        utilization = self.metrics["cpu_utilization"] / 100
        waiting_ratio = self.metrics["average_waiting_time"] / elapsed
        efficiency = max(0, 1 - waiting_ratio)
        score = (utilization * 400) + (efficiency * 600)
        return round(min(1000, max(0, score)))

    def _score_tier(self):
        if self.score >= 850:
            return ("Excellent", theme.TEAL, theme.TEAL_SOFT, theme.TEAL_BORDER)
        if self.score >= 700:
            return ("Strong", theme.BLUE, theme.BLUE_SOFT, theme.BLUE_BORDER)
        if self.score >= 500:
            return ("Moderate", theme.AMBER, theme.AMBER_SOFT, theme.AMBER_BORDER)
        return ("Needs Tuning", theme.RED, theme.RED_SOFT, theme.RED_BORDER)

    def draw_gantt_chart(self, screen):
        rect = pygame.Rect(30, 100, 1040, 148)
        total_time = self.metrics["elapsed_time"]
        draw_card(
            screen,
            rect,
            title="Gantt Timeline",
            subtitle=f"Total elapsed: {format_number(total_time, 1)} units",
        )

        lx = rect.right - 20
        legend_font = get_font(12, bold=True, mono=True)
        for p in reversed(self.processes[:8]):
            lbl = legend_font.render(p.pid, True, theme.TEXT_SECONDARY)
            lx -= lbl.get_width()
            screen.blit(lbl, (lx, rect.y + 14))
            lx -= 12
            pygame.draw.circle(screen, self.process_colors[p.pid], (lx + 4, rect.y + 22), 4)
            lx -= 14

        if total_time <= 0:
            empty = get_font(14).render("No execution intervals recorded.", True, theme.TEXT_MUTED)
            screen.blit(empty, empty.get_rect(center=(rect.centerx, rect.centery + 18)))
            return

        chart_x = rect.x + 24
        chart_y = rect.y + 64
        chart_w = rect.width - 48
        chart_h = 46

        bar_bg = pygame.Rect(chart_x, chart_y, chart_w, chart_h)
        bar_surf = pygame.Surface((chart_w, chart_h), pygame.SRCALPHA)
        bar_surf.fill(theme.SURFACE_MUTED)

        timeline = self.result["timeline"]
        seg_font = get_font(13, bold=True, mono=True)
        tick_font = get_font(12, mono=True)
        last_tick_x = -999

        for item in timeline:
            start = item["start_time"]
            end = item["completion_time"]

            lx1 = int((start / total_time) * chart_w)
            lx2 = int((end / total_time) * chart_w)
            w = max(1, lx2 - lx1)
            seg_local = pygame.Rect(lx1, 0, w, chart_h)
            x1 = chart_x + lx1

            if item["type"] == "idle":
                color = theme.IDLE_SEG
                fg = theme.DARK if theme.is_dark else theme.GREY
                label = "IDLE"
            else:
                color = self.process_colors[item["pid"]]
                fg = theme.ON_ACCENT
                label = item["pid"]

            pygame.draw.rect(bar_surf, color, seg_local)
            if lx1 > 0:
                pygame.draw.line(bar_surf, theme.WHITE, (lx1, 0), (lx1, chart_h), 1)

            if w >= 36:
                text = seg_font.render(label, True, fg)
                bar_surf.blit(text, text.get_rect(center=seg_local.center))

            if x1 - last_tick_x >= 34:
                s_lbl = tick_font.render(format_number(start, 1), True, theme.GREY)
                screen.blit(s_lbl, (x1 - s_lbl.get_width() // 2, chart_y + chart_h + 8))
                last_tick_x = x1

        mask = draw_rounded_bar_surface(chart_w, chart_h, radius=6)
        bar_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(bar_surf, (chart_x, chart_y))

        end_lbl = tick_font.render(format_number(total_time, 1), True, theme.GREY)
        screen.blit(end_lbl, (chart_x + chart_w - end_lbl.get_width(), chart_y + chart_h + 8))
        pygame.draw.rect(screen, theme.BORDER_STRONG, bar_bg, width=1, border_radius=6)

    def draw_metrics(self, screen):
        values = [
            ("Avg Waiting Time", f"{self.metrics['average_waiting_time']:.2f}", theme.BLUE, "units"),
            ("Avg Turnaround", f"{self.metrics['average_turnaround_time']:.2f}", theme.INDIGO, "units"),
            ("Avg Response", f"{self.metrics['average_response_time']:.2f}", theme.TEAL, "units"),
            ("CPU Utilization", f"{self.metrics['cpu_utilization']:.1f}%", theme.GREEN, "active"),
            ("Throughput", f"{self.metrics['throughput']:.2f}", theme.AMBER, "proc / unit"),
            ("Idle Time", format_number(self.metrics["idle_time"], 1), theme.GREY, "units"),
        ]

        gap_x = 18
        gap_y = 14
        card_w = (1040 - gap_x * 2) // 3
        card_h = 66

        for i, (label, value, accent, unit) in enumerate(values):
            col = i % 3
            row = i // 3
            x = 30 + col * (card_w + gap_x)
            y = 266 + row * (card_h + gap_y)
            draw_kpi_card(
                screen,
                pygame.Rect(x, y, card_w, card_h),
                label=label,
                value=value,
                accent=accent,
                sublabel=unit,
            )

    def draw_process_table(self, screen):
        rect = pygame.Rect(30, 428, 706, 242)
        rows = self.metrics["process_results"]
        draw_card(
            screen,
            rect,
            title="Process Breakdown",
            badge=f"{len(rows)} processes",
        )

        hdr_rect = pygame.Rect(rect.x + 1, rect.y + 43, rect.width - 2, 31)
        pygame.draw.rect(screen, theme.SURFACE_ALT, hdr_rect)
        pygame.draw.line(screen, theme.BORDER, (hdr_rect.x, hdr_rect.bottom), (hdr_rect.right, hdr_rect.bottom), 1)

        columns = [
            ("PROCESS", rect.x + 28, "left"),
            ("COMPLETION", rect.x + 230, "right"),
            ("TURNAROUND", rect.x + 380, "right"),
            ("WAITING", rect.x + 520, "right"),
            ("RESPONSE", rect.x + 668, "right"),
        ]

        hdr_font = get_font(12, bold=True)
        for label, cx, align in columns:
            surf = hdr_font.render(label, True, theme.GREY)
            tx = cx if align == "left" else cx - surf.get_width()
            screen.blit(surf, (tx, hdr_rect.y + 8))

        avail_h = rect.bottom - hdr_rect.bottom - 10
        row_h = min(30, max(20, avail_h // max(1, len(rows))))
        cell_font = get_font(14 if row_h >= 24 else 12, mono=True)
        pid_font = get_font(14 if row_h >= 24 else 12, bold=True, mono=True)

        for idx, item in enumerate(rows):
            ry = hdr_rect.bottom + 4 + idx * row_h
            if ry + row_h > rect.bottom - 4:
                break
            if idx % 2 == 1:
                pygame.draw.rect(
                    screen,
                    theme.SURFACE_ALT,
                    pygame.Rect(rect.x + 2, ry, rect.width - 4, row_h),
                )

            p_color = self.process_colors.get(item["pid"], theme.BLUE)
            pygame.draw.circle(screen, p_color, (rect.x + 24, ry + row_h // 2), 4)

            pid_surf = pid_font.render(item["pid"], True, theme.DARK)
            screen.blit(pid_surf, (rect.x + 36, ry + (row_h - pid_surf.get_height()) // 2))

            nums = [
                (format_number(item["completion_time"], 1), rect.x + 230),
                (format_number(item["turnaround_time"], 1), rect.x + 380),
                (format_number(item["waiting_time"], 1), rect.x + 520),
                (format_number(item["response_time"], 1), rect.x + 668),
            ]
            for val, rx in nums:
                s = cell_font.render(val, True, theme.TEXT_SECONDARY)
                screen.blit(s, (rx - s.get_width(), ry + (row_h - s.get_height()) // 2))

    def draw_score(self, screen):
        rect = pygame.Rect(756, 428, 314, 242)
        tier_label, tier_fg, tier_bg, tier_bdr = self._score_tier()
        draw_card(
            screen,
            rect,
            title="Efficiency Score",
            badge=tier_label,
            badge_style=(tier_fg, tier_bg, tier_bdr),
        )

        center = (rect.centerx, rect.y + 124)
        radius = 56
        thickness = 10
        scale = 2
        size = (radius + thickness) * 2 * scale
        sc = size // 2
        sr = (radius - thickness // 2) * scale
        st = thickness * scale

        gauge_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(gauge_surf, theme.SURFACE_MUTED, (sc, sc), sr + st // 2, width=st)

        ratio = max(0.0, min(1.0, self.score / 1000.0))
        if ratio > 0:
            steps = max(40, int(180 * ratio))
            cap_r = st // 2
            for s in range(steps + 1):
                a = math.radians(90) - math.radians(360 * ratio) * (s / steps)
                px = int(sc + math.cos(a) * sr)
                py = int(sc - math.sin(a) * sr)
                pygame.draw.circle(gauge_surf, tier_fg, (px, py), cap_r)

        smooth = pygame.transform.smoothscale(gauge_surf, (size // scale, size // scale))
        screen.blit(smooth, smooth.get_rect(center=center))

        score_surf = get_font(30, bold=True, mono=True).render(str(self.score), True, theme.DARK)
        screen.blit(score_surf, score_surf.get_rect(center=(center[0], center[1] - 7)))

        denom_surf = get_font(12, mono=True).render("out of 1000", True, theme.GREY)
        screen.blit(denom_surf, denom_surf.get_rect(center=(center[0], center[1] + 19)))

        note = get_font(12).render("Weighted by CPU utilization (40%)", True, theme.GREY)
        note2 = get_font(12).render("and waiting efficiency (60%).", True, theme.GREY)
        screen.blit(note, note.get_rect(center=(rect.centerx, rect.bottom - 38)))
        screen.blit(note2, note2.get_rect(center=(rect.centerx, rect.bottom - 20)))

    def draw(self, screen):
        draw_app_background(screen)

        algo = algorithm_name(self.result["algorithm"])
        draw_header(
            screen,
            "Simulation Results",
            subtitle=f"{algo}  ·  Completed workload analysis",
            badge=algorithm_name(self.result["algorithm"], short=True),
        )

        draw_button(screen, self.back_rect, "Back to Scheduler", variant="secondary")

        self.draw_gantt_chart(screen)
        self.draw_metrics(screen)
        self.draw_process_table(screen)
        self.draw_score(screen)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "SCHEDULER"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "SCHEDULER"
        return None
