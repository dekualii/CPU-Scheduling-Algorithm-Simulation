import math
import pygame

from config import (
    WIDTH, HEIGHT,
    theme,
    ALGORITHM_NAMES, ALGORITHM_SHORT,
)

_FONT_CACHE = {}
_SHADOW_CACHE = {}
_UI_FONT_FAMILY = None
_MONO_FONT_FAMILY = None


def _pick_font_family(candidates, fallback="arial"):
    try:
        available = set(pygame.font.get_fonts())
    except Exception:
        return fallback
    for name in candidates:
        if name.lower() in available:
            return name
    return fallback


def get_font(size, bold=False, mono=False):
    global _UI_FONT_FAMILY, _MONO_FONT_FAMILY
    if _UI_FONT_FAMILY is None:
        _UI_FONT_FAMILY = _pick_font_family(
            ["segoeui", "inter", "roboto", "calibri", "arial"]
        )
    if _MONO_FONT_FAMILY is None:
        _MONO_FONT_FAMILY = _pick_font_family(
            ["cascadiacode", "consolas", "dejavusansmono", "couriernew"],
            fallback=_UI_FONT_FAMILY,
        )
    family = _MONO_FONT_FAMILY if mono else _UI_FONT_FAMILY
    key = (family, size, bold)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = pygame.font.SysFont(family, size, bold=bold)
    return _FONT_CACHE[key]


def get_fonts():
    return {
        "display": get_font(46, bold=True),
        "title": get_font(26, bold=True),
        "heading": get_font(17, bold=True),
        "subheading": get_font(15, bold=True),
        "body": get_font(15, bold=False),
        "body_bold": get_font(15, bold=True),
        "small": get_font(13, bold=False),
        "small_bold": get_font(13, bold=True),
        "caption": get_font(12, bold=True),
        "kpi": get_font(24, bold=True, mono=True),
        "mono": get_font(14, bold=False, mono=True),
        "mono_bold": get_font(14, bold=True, mono=True),
        "mono_small": get_font(12, bold=False, mono=True),
        "mono_lg": get_font(19, bold=True, mono=True),
    }


def algorithm_name(code, short=False):
    if short:
        return ALGORITHM_SHORT.get(code, str(code))
    return ALGORITHM_NAMES.get(code, str(code))


def format_number(value, decimals=2):
    if isinstance(value, int):
        return str(value)
    if abs(value - round(value)) < 1e-6:
        return str(int(round(value)))
    return f"{value:.{decimals}f}"


def draw_shadow(screen, rect, radius=12, offset_y=3, alpha=None):
    if alpha is None:
        alpha = theme.SHADOW_ALPHA
    elif theme.is_dark:
        alpha = min(90, int(alpha * 2.6))
    rgb = theme.SHADOW_RGB
    key = (rect.width, rect.height, radius, alpha, rgb)
    if key not in _SHADOW_CACHE:
        if len(_SHADOW_CACHE) > 96:
            _SHADOW_CACHE.clear()
        pad = 6
        surf = pygame.Surface(
            (rect.width + pad * 2, rect.height + pad * 2),
            pygame.SRCALPHA,
        )
        inner = pygame.Rect(pad - 2, pad - 1, rect.width + 4, rect.height + 2)
        pygame.draw.rect(surf, (*rgb, max(4, alpha // 2)), inner, border_radius=radius + 2)
        core = pygame.Rect(pad, pad, rect.width, rect.height)
        pygame.draw.rect(surf, (*rgb, alpha), core, border_radius=radius)
        _SHADOW_CACHE[key] = (surf, pad)
    surf, pad = _SHADOW_CACHE[key]
    screen.blit(surf, (rect.x - pad, rect.y - pad + offset_y))


def draw_app_background(screen, subtle_grid=False):
    screen.fill(theme.BACKGROUND)
    # Crisp top accent line
    pygame.draw.rect(screen, theme.BLUE, (0, 0, WIDTH, 3))
    if subtle_grid:
        step = 36
        dot_color = theme.DOT_COLOR
        for gx in range(18, WIDTH, step):
            for gy in range(18, HEIGHT, step):
                screen.set_at((gx, gy), dot_color)


def draw_logo_mark(screen, x, y, size=36, bg_color=None):
    bg_color = bg_color or theme.BLUE
    rect = pygame.Rect(x, y, size, size)
    pygame.draw.rect(screen, bg_color, rect, border_radius=max(6, size // 4))

    pin_color = theme.LOGO_PIN
    pin_len = max(3, size // 10)
    pin_w = max(2, size // 18)
    for frac in (0.3, 0.5, 0.7):
        px = int(x + size * frac)
        py = int(y + size * frac)
        pygame.draw.line(screen, pin_color, (px, y + 3), (px, y + 3 + pin_len), pin_w)
        pygame.draw.line(screen, pin_color, (px, y + size - 3 - pin_len), (px, y + size - 3), pin_w)
        pygame.draw.line(screen, pin_color, (x + 3, py), (x + 3 + pin_len, py), pin_w)
        pygame.draw.line(screen, pin_color, (x + size - 3 - pin_len, py), (x + size - 3, py), pin_w)

    margin = max(7, int(size * 0.27))
    inner = pygame.Rect(x + margin, y + margin, size - margin * 2, size - margin * 2)
    pygame.draw.rect(screen, theme.ON_ACCENT, inner, border_radius=max(3, size // 10))
    core_m = max(3, int(inner.width * 0.28))
    core = inner.inflate(-core_m * 2, -core_m * 2)
    if core.width > 2 and core.height > 2:
        pygame.draw.rect(screen, bg_color, core, border_radius=2)


def draw_header(screen, title, subtitle=None, badge=None, badge_style=None, right_x=None):
    header_rect = pygame.Rect(0, 3, WIDTH, 78)
    pygame.draw.rect(screen, theme.WHITE, header_rect)
    pygame.draw.line(screen, theme.BORDER, (0, 81), (WIDTH, 81), 1)

    draw_logo_mark(screen, 30, 24, size=36)

    title_font = get_font(23, bold=True)
    title_surf = title_font.render(title, True, theme.DARK)
    title_y = 19 if subtitle else 28
    screen.blit(title_surf, (78, title_y))

    if badge:
        bx = 78 + title_surf.get_width() + 12
        fg, bg, bdr = badge_style or (theme.BLUE, theme.BLUE_SOFT, theme.BLUE_BORDER)
        draw_badge(screen, (bx, title_y + 4), badge, fg=fg, bg=bg, border=bdr)

    if subtitle:
        sub_font = get_font(14, bold=False)
        sub_surf = sub_font.render(subtitle, True, theme.GREY)
        screen.blit(sub_surf, (78, 50))


def draw_card(
    screen,
    rect,
    title=None,
    subtitle=None,
    radius=12,
    fill=None,
    border=None,
    border_width=1,
    shadow=True,
    header_divider=True,
    badge=None,
    badge_style=None,
):
    fill = fill if fill is not None else theme.WHITE
    border = border if border is not None else theme.BORDER

    if shadow:
        draw_shadow(screen, rect, radius=radius, offset_y=2)

    pygame.draw.rect(screen, fill, rect, border_radius=radius)
    if border_width > 0:
        pygame.draw.rect(screen, border, rect, width=border_width, border_radius=radius)

    if title:
        heading_font = get_font(14, bold=True)
        title_surf = heading_font.render(title.upper(), True, theme.TEXT_SECONDARY)
        screen.blit(title_surf, (rect.x + 18, rect.y + 13))

        if subtitle:
            sub_font = get_font(13, bold=False)
            sub_surf = sub_font.render(subtitle, True, theme.GREY)
            screen.blit(sub_surf, (rect.x + 18 + title_surf.get_width() + 12, rect.y + 14))

        if badge is not None:
            fg, bg, bdr = badge_style or (theme.TEXT_SECONDARY, theme.SURFACE_MUTED, theme.BORDER)
            draw_badge(
                screen,
                (rect.right - 18, rect.y + 10),
                badge,
                fg=fg,
                bg=bg,
                border=bdr,
                align="right",
            )

        if header_divider:
            pygame.draw.line(
                screen,
                theme.BORDER,
                (rect.x + 1, rect.y + 42),
                (rect.right - 1, rect.y + 42),
                1,
            )


def draw_badge(
    screen,
    pos,
    text,
    fg=None,
    bg=None,
    border=None,
    align="left",
    font=None,
    pad_x=9,
    pad_y=3,
):
    fg = fg if fg is not None else theme.BLUE
    bg = bg if bg is not None else theme.BLUE_SOFT
    border = theme.BLUE_BORDER if border is None else border

    f = font or get_font(12, bold=True)
    text_surf = f.render(text, True, fg)
    w = text_surf.get_width() + pad_x * 2
    h = text_surf.get_height() + pad_y * 2
    x, y = pos
    if align == "right":
        x = x - w
    elif align == "center":
        x = x - w // 2
    rect = pygame.Rect(int(x), int(y), int(w), int(h))
    pygame.draw.rect(screen, bg, rect, border_radius=h // 2)
    if border:
        pygame.draw.rect(screen, border, rect, width=1, border_radius=h // 2)
    screen.blit(text_surf, text_surf.get_rect(center=rect.center))
    return rect


def draw_button(
    screen,
    rect,
    label,
    variant="primary",
    hovered=None,
    active=False,
    disabled=False,
    font=None,
    radius=8,
):
    if hovered is None:
        hovered = rect.collidepoint(pygame.mouse.get_pos())

    border_color = None
    border_width = 0

    if disabled:
        bg = theme.SURFACE_MUTED
        fg = theme.TEXT_MUTED
        border_color = theme.BORDER
        border_width = 1
    elif variant == "primary":
        bg = theme.BLUE_HOVER if hovered else theme.BLUE
        fg = theme.ON_ACCENT
        if active:
            bg = theme.TEAL_HOVER if hovered else theme.TEAL
    elif variant == "accent":
        bg = theme.TEAL_HOVER if hovered else theme.TEAL
        fg = theme.ON_ACCENT
    elif variant == "secondary":
        bg = theme.SURFACE_ALT if hovered else theme.WHITE
        fg = theme.DARK if not active else theme.BLUE
        border_color = theme.BORDER_STRONG if hovered else theme.BORDER
        border_width = 1
        if active:
            bg = theme.BLUE_SOFT
            border_color = theme.BLUE
    elif variant == "danger":
        bg = theme.RED_SOFT if hovered else theme.WHITE
        fg = theme.RED_HOVER if hovered else theme.RED
        border_color = theme.RED_BORDER if hovered else theme.BORDER
        border_width = 1
    elif variant == "ghost":
        bg = theme.SURFACE_MUTED if hovered else None
        fg = theme.DARK if hovered else theme.TEXT_SECONDARY
    elif variant == "tab":
        if active:
            bg = theme.BLUE_SOFT
            fg = theme.BLUE
            border_color = theme.BLUE
            border_width = 2
        elif hovered:
            bg = theme.SURFACE_ALT
            fg = theme.DARK
            border_color = theme.BORDER_STRONG
            border_width = 1
        else:
            bg = theme.WHITE
            fg = theme.TEXT_SECONDARY
            border_color = theme.BORDER
            border_width = 1
    else:
        bg = theme.BLUE_HOVER if hovered else theme.BLUE
        fg = theme.ON_ACCENT

    if not disabled and variant in ("primary", "accent"):
        draw_shadow(screen, rect, radius=radius, offset_y=2, alpha=16)

    if bg is not None:
        pygame.draw.rect(screen, bg, rect, border_radius=radius)
    if border_color and border_width > 0:
        pygame.draw.rect(screen, border_color, rect, width=border_width, border_radius=radius)

    f = font or get_font(14, bold=(variant in ("primary", "accent", "tab")))
    text_surf = f.render(label, True, fg)
    screen.blit(text_surf, text_surf.get_rect(center=rect.center))
    return rect


def draw_kpi_card(screen, rect, label, value, accent=None, sublabel=None):
    accent = accent if accent is not None else theme.BLUE
    draw_shadow(screen, rect, radius=10, offset_y=2, alpha=11)
    pygame.draw.rect(screen, theme.WHITE, rect, border_radius=10)
    pygame.draw.rect(screen, theme.BORDER, rect, width=1, border_radius=10)

    bar = pygame.Rect(rect.x, rect.y + 10, 4, rect.height - 20)
    pygame.draw.rect(screen, accent, bar, border_radius=2)

    lbl_surf = get_font(12, bold=True).render(label.upper(), True, theme.GREY)
    val_surf = get_font(24, bold=True, mono=True).render(str(value), True, theme.DARK)

    screen.blit(lbl_surf, (rect.x + 16, rect.y + 9))
    screen.blit(val_surf, (rect.x + 16, rect.y + 28))

    if sublabel:
        sub_surf = get_font(12, bold=False).render(sublabel, True, theme.TEXT_MUTED)
        screen.blit(sub_surf, (rect.right - 14 - sub_surf.get_width(), rect.y + 10))


def draw_progress_bar(screen, rect, ratio, fill=None, track=None, radius=5):
    fill = fill if fill is not None else theme.BLUE
    track = track if track is not None else theme.SURFACE_MUTED
    ratio = max(0.0, min(1.0, ratio))
    pygame.draw.rect(screen, track, rect, border_radius=radius)
    if ratio > 0:
        fill_w = max(radius * 2, int(rect.width * ratio))
        fill_w = min(rect.width, fill_w)
        pygame.draw.rect(
            screen,
            fill,
            pygame.Rect(rect.x, rect.y, fill_w, rect.height),
            border_radius=radius,
        )


def draw_star(screen, center, outer_r, fill_color, outline_color=None):
    cx, cy = center
    inner_r = outer_r * 0.44
    points = []
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        r = outer_r if i % 2 == 0 else inner_r
        points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    pygame.draw.polygon(screen, fill_color, points)
    if outline_color:
        pygame.draw.polygon(screen, outline_color, points, 1)


def get_status_style(status):
    styles = {
        "RUNNING": (theme.GREEN, theme.GREEN_SOFT, theme.GREEN_BORDER, "Running"),
        "READY": (theme.AMBER, theme.AMBER_SOFT, theme.AMBER_BORDER, "Ready"),
        "COMPLETED": (theme.TEAL, theme.TEAL_SOFT, theme.TEAL_BORDER, "Done"),
        "UPCOMING": (theme.GREY, theme.SURFACE_MUTED, theme.BORDER, "Pending"),
    }
    return styles.get(status, (theme.GREY, theme.SURFACE_MUTED, theme.BORDER, status.title()))


def blend_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def draw_rounded_bar_surface(width, height, radius=6):
    """Create an alpha-masked surface so segmented bars clip cleanly to rounded corners."""
    mask = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, width, height), border_radius=radius)
    return mask


def draw_chevron(screen, center, color, size=5, thickness=2):
    cx, cy = center
    pts = [
        (cx - size * 0.45, cy - size),
        (cx + size * 0.55, cy),
        (cx - size * 0.45, cy + size),
    ]
    pygame.draw.lines(screen, color, False, pts, thickness)


def draw_sound_toggle(screen, rect, muted=False):
    hovered = rect.collidepoint(pygame.mouse.get_pos())
    bg = theme.SURFACE_ALT if hovered else theme.WHITE
    bdr = theme.BORDER_STRONG if hovered else theme.BORDER
    pygame.draw.rect(screen, bg, rect, border_radius=8)
    pygame.draw.rect(screen, bdr, rect, width=1, border_radius=8)

    cx, cy = rect.centerx - 2, rect.centery
    icon_color = theme.TEXT_MUTED if muted else theme.TEXT_SECONDARY

    pygame.draw.rect(screen, icon_color, (cx - 7, cy - 3, 4, 6), border_radius=1)
    cone = [
        (cx - 3, cy - 3),
        (cx + 2, cy - 7),
        (cx + 2, cy + 7),
        (cx - 3, cy + 3),
    ]
    pygame.draw.polygon(screen, icon_color, cone)

    if muted:
        pygame.draw.line(screen, theme.RED, (cx + 5, cy - 3), (cx + 10, cy + 3), 2)
        pygame.draw.line(screen, theme.RED, (cx + 10, cy - 3), (cx + 5, cy + 3), 2)
    else:
        wave1 = pygame.Rect(cx + 1, cy - 5, 7, 10)
        wave2 = pygame.Rect(cx + 2, cy - 8, 10, 16)
        pygame.draw.arc(screen, theme.BLUE, wave1, -math.pi * 0.36, math.pi * 0.36, 2)
        pygame.draw.arc(screen, theme.BLUE, wave2, -math.pi * 0.36, math.pi * 0.36, 2)


def draw_theme_toggle(screen, rect, is_dark=False):
    hovered = rect.collidepoint(pygame.mouse.get_pos())
    bg = theme.SURFACE_ALT if hovered else theme.WHITE
    bdr = theme.BORDER_STRONG if hovered else theme.BORDER
    pygame.draw.rect(screen, bg, rect, border_radius=8)
    pygame.draw.rect(screen, bdr, rect, width=1, border_radius=8)

    cx, cy = rect.centerx, rect.centery
    if is_dark:
        # Crisp sun icon (click to switch to Light mode)
        sun_c = theme.AMBER
        pygame.draw.circle(screen, sun_c, (cx, cy), 5)
        for i in range(8):
            angle = math.radians(i * 45)
            x1 = cx + math.cos(angle) * 7.5
            y1 = cy + math.sin(angle) * 7.5
            x2 = cx + math.cos(angle) * 10.5
            y2 = cy + math.sin(angle) * 10.5
            pygame.draw.line(screen, sun_c, (x1, y1), (x2, y2), 2)
    else:
        # Crisp crescent moon icon (click to switch to Dark mode)
        moon_c = theme.TEXT_SECONDARY
        pygame.draw.circle(screen, moon_c, (cx, cy), 8)
        pygame.draw.circle(screen, bg, (cx + 4, cy - 3), 7)
