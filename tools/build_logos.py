#!/usr/bin/env python3
"""
Generate 7 distinct, precision Arrhetos logos matching the exact dimensions,
typography, layout, and studio line-art aesthetic of dioptra_logo.jpg (1376x768).

Project: Arrhetos — Census harness & independent verifier for the Rhin-Viola
zeta(3) irrationality-measure family (Acta Arithmetica 97 (2001), 269-293).
Greek: ἄρρητος (arrhetos) — incommensurable / irrational / unspoken.

Concepts:
  01 - Dihedral Theta_16 & 16-Form Rhin-Viola Symmetry Orbit
  02 - Coset Level Stratification (1-12-32-30-32-12-1 Quotient Spindle)
  03 - Triple-Integral Unit Cube & Dual Saddle Stationary Locus (x0,y0,z0 / x1,y1,z1)
  04 - Digamma Measure dpsi & Omega_E / Omega'_E Fractional Interval Sieve
  05 - Theodorus Spiral of Incommensurables (Pythagorean Arrhetos Root Fan)
  06 - Box-19 Census Convergence & Isolated 5.513891 Horizon Gate
  07 - Independent Dual-Path Certificate Seal (20-Check Zero-Import Verifier)
"""

import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Exact reference dimensions from /home/akarta/Projects/dioptra/assets/dioptra_logo.jpg
WIDTH = 1376
HEIGHT = 768
SCALE = 4  # 4x supersampling for ultra-crisp anti-aliased line art and typography
W_S = WIDTH * SCALE
H_S = HEIGHT * SCALE

# Studio paper off-white palette matching dioptra_logo.jpg
BG_FILL_RGBA = (232, 232, 230, 255)
INK = (0, 0, 0, 255)

# Exact 1x layout anchors matched pixel-for-pixel to dioptra_logo.jpg:
# - Vertical divider at x=632, y=185..582
# - Single-word bold title 'Arrhetos' at y_draw=182 (cap y=217..323, cap_h=107, matching Dioptra cap_h=108)
# - Three-line subtitle 'Stratum' / 'Research' / 'Group' at y=336, 411, 486 (matching Dioptra y=356..583)
DIVIDER_X = 632
DIVIDER_TOP = 185
DIVIDER_BOT = 582
DIVIDER_WIDTH = 9

TEXT_X = 688
TITLE_Y = 182
SUB_X = 690
SUB_Y1 = 336
SUB_Y2 = 411
SUB_Y3 = 486

EMBLEM_CX = 382
EMBLEM_CY = 384

ADWAITA_FONT = "/usr/share/fonts/Adwaita/AdwaitaSans-Regular.ttf"
FALLBACK_BOLD = "/usr/share/fonts/gsfonts/NimbusSans-Bold.otf"
FALLBACK_REG = "/usr/share/fonts/gsfonts/NimbusSans-Regular.otf"


def load_fonts(scale: int):
    """Load geometric grotesque fonts matching dioptra_logo.jpg."""
    if os.path.exists(ADWAITA_FONT):
        font_title = ImageFont.truetype(ADWAITA_FONT, int(144 * scale))
        font_title.set_variation_by_axes([32, 740])  # Bold display weight
        font_sub = ImageFont.truetype(ADWAITA_FONT, int(84 * scale))
        font_sub.set_variation_by_axes([32, 520])    # Medium subtitle weight
    else:
        font_title = ImageFont.truetype(FALLBACK_BOLD, int(144 * scale))
        font_sub = ImageFont.truetype(FALLBACK_REG, int(84 * scale))
    return font_title, font_sub


def create_studio_background(w: int, h: int, seed: int = 108) -> Image.Image:
    """Generate subtle studio paper off-white background matching dioptra_logo.jpg."""
    rng = np.random.default_rng(seed)
    y_grad = np.linspace(232.2, 230.8, h)[:, None]
    x_grad = np.linspace(231.8, 231.0, w)[None, :]
    base_luma = (y_grad + x_grad) / 2.0

    bg = np.zeros((h, w, 3), dtype=np.float32)
    bg[:, :, 0] = base_luma
    bg[:, :, 1] = base_luma
    bg[:, :, 2] = base_luma - 1.0

    noise = rng.normal(0.0, 1.15, size=(h, w, 3))
    bg = np.clip(bg + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(bg)


def render_base_template(draw: ImageDraw.ImageDraw, scale: int = SCALE) -> None:
    """Render the vertical divider bar and right-hand typography stack."""
    div_x = DIVIDER_X * scale
    div_w = DIVIDER_WIDTH * scale
    y0 = DIVIDER_TOP * scale
    y1 = DIVIDER_BOT * scale
    draw.rectangle([div_x - div_w // 2, y0, div_x + div_w // 2, y1], fill=INK)

    font_title, font_sub = load_fonts(scale)

    # Project Name: Arrhetos
    draw.text((int(TEXT_X * scale), int(TITLE_Y * scale)), "Arrhetos", font=font_title, fill=INK)

    # Research Group Subtitle: Stratum Research Group
    draw.text((int(SUB_X * scale), int(SUB_Y1 * scale)), "Stratum", font=font_sub, fill=INK)
    draw.text((int(SUB_X * scale), int(SUB_Y2 * scale)), "Research", font=font_sub, fill=INK)
    draw.text((int(SUB_X * scale), int(SUB_Y3 * scale)), "Group", font=font_sub, fill=INK)


# ---------------------------------------------------------------------------
# GEOMETRY HELPERS (4x supersampled vector primitives)
# ---------------------------------------------------------------------------

def draw_thick_line(draw: ImageDraw.ImageDraw, p0, p1, width: float) -> None:
    w = max(1, int(round(width)))
    draw.line([p0, p1], fill=INK, width=w)
    r = w / 2.0
    for px, py in (p0, p1):
        draw.ellipse([px - r, py - r, px + r, py + r], fill=INK)


def draw_dashed_line(draw: ImageDraw.ImageDraw, p0, p1, width: float, dash_len: float, gap_len: float) -> None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    if dist < 1e-6:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash_len, dist)
        q0 = (p0[0] + ux * pos, p0[1] + uy * pos)
        q1 = (p0[0] + ux * end, p0[1] + uy * end)
        draw_thick_line(draw, q0, q1, width)
        pos += dash_len + gap_len


def draw_node(draw: ImageDraw.ImageDraw, pt, radius: float, filled: bool = True, stroke: float = 0.0) -> None:
    x, y = pt
    if filled:
        draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=INK)
    else:
        draw.ellipse([x - radius, y - radius, x + radius, y + radius],
                     fill=BG_FILL_RGBA, outline=INK, width=max(1, int(round(stroke))))


def draw_polyline(draw: ImageDraw.ImageDraw, pts, width: float) -> None:
    for i in range(len(pts) - 1):
        draw_thick_line(draw, pts[i], pts[i + 1], width)


# ---------------------------------------------------------------------------
# 7 EMBLEM CONCEPTS FOR ARRHETOS
# ---------------------------------------------------------------------------

def draw_concept_01_rhin_viola_orbit(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    """
    Concept 01: Dihedral Theta_16 & 16-Form Rhin-Viola Symmetry Orbit.
    Outer octagon of the 8 base parameters (h,j,k,l,m,q,r,s) interlocked with
    the rotated inner octagon of the 8 primed linear forms (h',j',k',l',m',q',r',s')
    modulo the two conservation relations h+m = k+r and j+q = l+s.
    """
    draw = ImageDraw.Draw(overlay)
    r_base = 160 * s
    r_primed = 98 * s

    base_pts = []
    primed_pts = []
    for i in range(8):
        a_b = math.radians(-90.0 + i * 45.0)
        a_p = math.radians(-90.0 + 22.5 + i * 45.0)
        base_pts.append((cx + r_base * math.cos(a_b), cy + r_base * math.sin(a_b)))
        primed_pts.append((cx + r_primed * math.cos(a_p), cy + r_primed * math.sin(a_p)))

    # Outer 8-cycle of base tuple (h,j,k,l,m,q,r,s) under generator theta
    for i in range(8):
        draw_thick_line(draw, base_pts[i], base_pts[(i + 1) % 8], 8.5 * s)

    # Primed linear-form couplings: each primed form combines 3 base variables (e.g. h' = h + l - j)
    for i in range(8):
        draw_thick_line(draw, base_pts[i], primed_pts[i], 5.0 * s)
        draw_thick_line(draw, primed_pts[i], base_pts[(i + 1) % 8], 5.0 * s)
        draw_thick_line(draw, primed_pts[i], primed_pts[(i + 3) % 8], 4.2 * s)

    # Orthogonal conservation axes R1 (h+m = k+r) and R2 (j+q = l+s)
    draw_dashed_line(draw, base_pts[0], base_pts[4], 5.0 * s, 12 * s, 10 * s)
    draw_dashed_line(draw, base_pts[2], base_pts[6], 5.0 * s, 12 * s, 10 * s)

    # Highlighted isolated Phi-orbit witness triangle/chord
    draw_thick_line(draw, base_pts[0], primed_pts[0], 10.5 * s)
    draw_thick_line(draw, primed_pts[0], primed_pts[3], 10.5 * s)

    # 8 Base nodes (solid) & 8 Primed nodes (hollow rings)
    for i, pt in enumerate(base_pts):
        draw_node(draw, pt, (13.0 if i == 0 else 10.5) * s, filled=True)
    for i, pt in enumerate(primed_pts):
        draw_node(draw, pt, 9.5 * s, filled=False, stroke=5.8 * s)

    # Central zeta(3) invariant core
    draw_node(draw, (cx, cy), 22 * s, filled=False, stroke=7.0 * s)
    draw_node(draw, (cx, cy), 8.0 * s, filled=True)


def draw_concept_02_coset_level_spindle(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    """
    Concept 02: Coset Level Stratification (1 - 12 - 32 - 30 - 32 - 12 - 1).
    Geometric representation of the 120 left cosets of Theta in Phi (|Phi| = 1920)
    graded across 7 discrete symmetry levels, featuring the canonical equator of
    all 30 level-4 quotients (Proposition: E = F is canonical & weakly optimal).
    """
    draw = ImageDraw.Draw(overlay)

    # 7 horizontal strata y-positions and widths proportional to the exact level profile 1,12,32,30,32,12,1
    # Note the signature subtle waist at the level-4 equator (30 between two 32s)!
    levels = [
        (-152 * s,  0 * s,  1),   # Level 1: 1 coset (top pole)
        (-104 * s, 86 * s,  3),   # Level 2: 12 cosets
        ( -52 * s, 148 * s, 5),   # Level 3: 32 cosets
        (   0 * s, 138 * s, 6),   # Level 4: 30 cosets (canonical E = F equator!)
        (  52 * s, 148 * s, 5),   # Level 5: 32 cosets
        ( 104 * s, 86 * s,  3),   # Level 6: 12 cosets
        ( 152 * s,  0 * s,  1),   # Level 7: 1 coset (bottom pole)
    ]

    # Outer meridian envelope connecting the 7 level strata
    left_env = [(cx - hw, cy + dy) for dy, hw, _ in levels]
    right_env = [(cx + hw, cy + dy) for dy, hw, _ in levels]
    draw_polyline(draw, left_env, 8.5 * s)
    draw_polyline(draw, right_env, 8.5 * s)

    # Inner meridian lattice curves
    inner_l = [(cx - hw * 0.48, cy + dy) for dy, hw, _ in levels]
    inner_r = [(cx + hw * 0.48, cy + dy) for dy, hw, _ in levels]
    draw_polyline(draw, inner_l, 4.8 * s)
    draw_polyline(draw, inner_r, 4.8 * s)
    draw_thick_line(draw, (cx, cy - 152 * s), (cx, cy + 152 * s), 5.0 * s)

    # Horizontal level strata chords
    for idx, (dy, hw, n_nodes) in enumerate(levels):
        y = cy + dy
        if hw == 0:
            continue
        if idx == 3:
            # Canonical Level-4 Equator (E = F, all 30 quotients): bold highlighted band + outer ticks
            draw_thick_line(draw, (cx - hw - 22 * s, y), (cx + hw + 22 * s, y), 12.0 * s)
        else:
            draw_thick_line(draw, (cx - hw, y), (cx + hw, y), 5.5 * s)

    # Pole & stratum nodes
    draw_node(draw, (cx, cy - 152 * s), 11.5 * s, filled=True)
    draw_node(draw, (cx, cy + 152 * s), 11.5 * s, filled=True)

    for idx in (1, 2, 4, 5):
        dy, hw, _ = levels[idx]
        draw_node(draw, (cx - hw, cy + dy), 8.5 * s, filled=True)
        draw_node(draw, (cx + hw, cy + dy), 8.5 * s, filled=True)

    # Equator E = F nodes (hollow precision rings along the level-4 waist)
    eq_hw = levels[3][1]
    for frac in (-1.0, -0.48, 0.0, 0.48, 1.0):
        px = cx + eq_hw * frac
        r_n = (14.5 if frac == 0.0 else 11.0) * s
        draw_node(draw, (px, cy), r_n, filled=False, stroke=6.5 * s)
        if frac == 0.0:
            draw_node(draw, (px, cy), 5.5 * s, filled=True)


def draw_concept_03_triple_integral_saddles(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    """
    Concept 03: Triple-Integral Unit Cube [0,1]^3 & Dual Stationary Points.
    Isometric projection of the Beukers / Rhin-Viola triple-integral domain I(h,j,k,l,m,q,r,s)
    on [0,1]^3, showing the interior stationary peak (x0,y0,z0) -> c0 and exterior
    conjugate saddle (x1,y1,z1) -> c1 solved by damped 3x3 Newton iteration.
    """
    draw = ImageDraw.Draw(overlay)
    R = 148 * s

    # Isometric cube vertices centered slightly right/down to balance exterior saddle spur
    c_cx = cx + 10 * s
    c_cy = cy + 6 * s

    def iso(ix, iy, iz):
        # Map [0,1]^3 centered at (0.5,0.5,0.5) to isometric 2D
        dx = ix - 0.5
        dy = iy - 0.5
        dz = iz - 0.5
        px = c_cx + (dx - dy) * math.cos(math.radians(30)) * R * 1.12
        py = c_cy + (dx + dy) * math.sin(math.radians(30)) * R * 1.12 - dz * R * 1.12
        return (px, py)

    # Back hidden edges of [0,1]^3 (dashed)
    v000 = iso(0, 0, 0)
    v100 = iso(1, 0, 0)
    v010 = iso(0, 1, 0)
    v001 = iso(0, 0, 1)
    v110 = iso(1, 1, 0)
    v101 = iso(1, 0, 1)
    v011 = iso(0, 1, 1)
    v111 = iso(1, 1, 1)

    for p_a, p_b in [(v000, v100), (v000, v010), (v000, v001)]:
        draw_dashed_line(draw, p_a, p_b, 4.8 * s, 11 * s, 10 * s)

    # Visible outer hexagonal silhouette + front internal edges of [0,1]^3
    outer_hex = [v001, v101, v100, v110, v010, v011]
    for i in range(6):
        draw_thick_line(draw, outer_hex[i], outer_hex[(i + 1) % 6], 8.5 * s)
    for p_a in (v101, v110, v011):
        draw_thick_line(draw, v111, p_a, 6.5 * s)

    # Interior stationary point p0 = (0.335, 0.448, 0.855) -> c0 inside [0,1]^3
    p0 = iso(0.34, 0.45, 0.78)
    # Conjugate exterior saddle p1 -> c1 in negative orthant extension
    p1 = (cx - 142 * s, cy + 108 * s)

    # Saddle-point steepest-descent trajectory arc linking p1 <-> p0
    steps = 45
    arc_pts = []
    ctrl = (cx - 105 * s, cy - 55 * s)
    for i in range(steps + 1):
        t = i / steps
        ax = (1 - t) ** 2 * p1[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * p0[0]
        ay = (1 - t) ** 2 * p1[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * p0[1]
        arc_pts.append((ax, ay))
    draw_polyline(draw, arc_pts, 9.5 * s)

    # Orthogonal Newton coordinate crosshairs at interior stationary point p0
    ch = 26 * s
    draw_thick_line(draw, (p0[0] - ch, p0[1]), (p0[0] + ch, p0[1]), 4.5 * s)
    draw_thick_line(draw, (p0[0], p0[1] - ch), (p0[0], p0[1] + ch), 4.5 * s)

    # Cube corner vertices
    for v in outer_hex + [v111]:
        draw_node(draw, v, 8.5 * s, filled=True)

    # Stationary point nodes: p0 (bullseye c0) and p1 (hollow ring c1)
    draw_node(draw, p0, 17 * s, filled=False, stroke=7.0 * s)
    draw_node(draw, p0, 6.5 * s, filled=True)
    draw_node(draw, p1, 14 * s, filled=False, stroke=7.0 * s)


def draw_concept_04_digamma_omega_sieve(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    """
    Concept 04: Digamma Stieltjes Measure dpsi & Omega_E / Omega'_E Interval Sieve.
    Circular/square analytic frame displaying the strictly increasing digamma curve
    psi(w) = Gamma'(w)/Gamma(w) over w in (0, 1) paired with the discrete Farey/floor
    interval barcode of Omega_E (5 intervals) and Omega'_E (17 intervals) whose
    dpsi-integrals subtract from M + N + Q to yield c2.
    """
    draw = ImageDraw.Draw(overlay)
    half = 152 * s
    left, right = cx - half, cx + half
    top, bot = cy - half, cy + half

    # Outer analytical aperture ring
    r = 156 * s
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=int(9.5 * s))

    # Interior horizontal axis separating rising dpsi curve above and Omega_E / Omega'_E interval tracks below
    y_axis = cy + 20 * s
    x0, x1 = cx - 108 * s, cx + 108 * s
    draw_thick_line(draw, (x0, y_axis), (x1, y_axis), 6.0 * s)

    # Strictly increasing digamma-like concave curve psi(w) across w in [0, 1] kept comfortably inside r=156*s
    curve_pts = []
    for i in range(60):
        t = i / 59.0
        wx = x0 + (x1 - x0) * t
        val = 1.0 - 1.0 / (1.0 + 3.4 * t)  # 0 at t=0 -> 0.773 at t=1
        wy = (y_axis - 12 * s) - val * (112 * s)
        curve_pts.append((wx, wy))
    draw_polyline(draw, curve_pts, 10.0 * s)

    # Vertical Stieltjes projection risers psi(b) - psi(a) over the 5 Omega_E intervals
    omega_e_spans = [(0.06, 0.19), (0.27, 0.40), (0.48, 0.60), (0.68, 0.79), (0.86, 0.96)]
    y_bar1 = y_axis + 32 * s
    y_bar2 = y_axis + 64 * s

    for a, b in omega_e_spans:
        xa = x0 + (x1 - x0) * a
        xb = x0 + (x1 - x0) * b
        va = 1.0 - 1.0 / (1.0 + 3.4 * a)
        vb = 1.0 - 1.0 / (1.0 + 3.4 * b)
        ya = (y_axis - 12 * s) - va * (112 * s)
        yb = (y_axis - 12 * s) - vb * (112 * s)
        # Vertical dashed projection lines from psi curve down to Omega_E interval bar
        draw_dashed_line(draw, (xa, ya), (xa, y_bar1), 4.0 * s, 9 * s, 8 * s)
        draw_dashed_line(draw, (xb, yb), (xb, y_bar1), 4.0 * s, 9 * s, 8 * s)
        # Bold Omega_E interval segment (5 intervals)
        draw_thick_line(draw, (xa, y_bar1), (xb, y_bar1), 11.0 * s)

    # Finer Omega'_E interval track below (representative dense sub-intervals)
    for k in range(8):
        a = 0.14 + k * 0.10
        b = a + 0.055
        if b <= 0.94:
            xa = x0 + (x1 - x0) * a
            xb = x0 + (x1 - x0) * b
            draw_thick_line(draw, (xa, y_bar2), (xb, y_bar2), 6.5 * s)

    # Endpoint anchor nodes on the digamma curve
    draw_node(draw, curve_pts[4], 10.5 * s, filled=False, stroke=5.8 * s)
    draw_node(draw, curve_pts[-1], 11.5 * s, filled=True)


def draw_concept_05_theodorus_incommensurable(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    """
    Concept 05: Spiral of Theodorus — Geometric Emblem of Arrhetos (ἄρρητος).
    Classical Greek construction of incommensurable/irrational magnitudes
    (sqrt(2), sqrt(3), ..., sqrt(17)), uniting the ancient Greek etymology of
    Arrhetos ("irrational / incommensurable") with Dioptra's crisp geometric ray fan.
    """
    draw = ImageDraw.Draw(overlay)
    unit = 44.5 * s
    # Center the 16-triangle Theodorus spiral symmetrically inside the left emblem zone
    ox = cx - 4 * s
    oy = cy - 12 * s

    pts = [(ox + unit, oy)]  # v_1 at distance sqrt(1) = 1
    angle = 0.0
    n_steps = 15  # builds sqrt(1) through sqrt(16), sweeping ~335 degrees
    for n in range(1, n_steps + 1):
        angle -= math.atan(1.0 / math.sqrt(n))
        r_n = unit * math.sqrt(n + 1)
        pts.append((ox + r_n * math.cos(angle), oy + r_n * math.sin(angle)))

    # Radial hypotenuse spokes from origin (ox, oy) to each sqrt(n) vertex
    for i, pt in enumerate(pts):
        w = (8.5 * s) if i in (0, len(pts) - 1) else (5.0 * s)
        draw_thick_line(draw, (ox, oy), pt, w)

    # Outer unit-leg spiral rim (each step has exact length 1 perpendicular to the previous spoke)
    draw_polyline(draw, pts, 9.5 * s)

    # Right-angle geometric square tick on the outer final triangle to signal exact orthogonality
    p_prev = pts[-2]
    p_last = pts[-1]
    # Unit vectors at p_prev: u_rad towards origin, u_tan towards p_last
    dx_r, dy_r = ox - p_prev[0], oy - p_prev[1]
    lr = math.hypot(dx_r, dy_r)
    ur = (dx_r / lr, dy_r / lr)
    dx_t, dy_t = p_last[0] - p_prev[0], p_last[1] - p_prev[1]
    lt = math.hypot(dx_t, dy_t)
    ut = (dx_t / lt, dy_t / lt)
    sq = 13 * s
    c1 = (p_prev[0] + ur[0] * sq, p_prev[1] + ur[1] * sq)
    c2 = (c1[0] + ut[0] * sq, c1[1] + ut[1] * sq)
    c3 = (p_prev[0] + ut[0] * sq, p_prev[1] + ut[1] * sq)
    draw_polyline(draw, [c1, c2, c3], 4.5 * s)

    # Vertex markers along the spiral rim
    for i, pt in enumerate(pts):
        if i == len(pts) - 1:
            draw_node(draw, pt, 12.5 * s, filled=False, stroke=6.5 * s)
        elif i % 2 == 0:
            draw_node(draw, pt, 8.0 * s, filled=True)

    # Central origin bullseye
    draw_node(draw, (ox, oy), 16.5 * s, filled=False, stroke=7.0 * s)
    draw_node(draw, (ox, oy), 6.5 * s, filled=True)


def draw_concept_06_census_isolation_gate(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    """
    Concept 06: Box-19 Census Descent & Isolated 5.513891 Measure Horizon.
    Metrological benchmark frame showing the Rhin-Viola census optimum across
    boxes B = 8 (7.543), B = 12 (6.688), B = 16 (6.102), and the discontinuous
    0.59-unit drop at B = 19 onto the isolated irrationality-measure floor
    mu(zeta(3)) <= 5.513891 (separated by an explicit >1.17-unit isolation gap).
    """
    draw = ImageDraw.Draw(overlay)
    half = 148 * s
    left, right = cx - half, cx + half
    top, bot = cy - half, cy + half

    # Precision rounded metrological frame (matching LGB logo 07's benchmark caliper aesthetic)
    draw.rounded_rectangle([left, top, right, bot], radius=int(18 * s), outline=INK, width=int(9.5 * s))

    # Box B axis ticks along bottom (B = 8, 12, 16, 19)
    x_fracs = [0.18, 0.42, 0.66, 0.84]
    for xf in x_fracs:
        tx = left + (right - left) * xf
        draw_thick_line(draw, (tx, bot - 16 * s), (tx, bot), 5.5 * s)

    # Irrationality measure horizon y = 5.513891 near lower third
    y_rv = bot - 58 * s
    draw_dashed_line(draw, (left + 14 * s, y_rv), (right - 14 * s, y_rv), 5.5 * s, 12 * s, 10 * s)

    # Second-best runner-up ceiling line in Box 19 (6.6878 -> large isolation gap above 5.5139)
    y_gap_top = cy - 6 * s
    draw_dashed_line(draw, (left + (right - left) * 0.74, y_gap_top), (right - 18 * s, y_gap_top), 4.2 * s, 8 * s, 8 * s)

    # Census step/descent trajectory: B=8 (7.54) -> B=12 (6.69) -> B=16 (6.10)
    p_b8  = (left + (right - left) * x_fracs[0], top + 54 * s)
    p_b12 = (left + (right - left) * x_fracs[1], cy - 6 * s)
    p_b16 = (left + (right - left) * x_fracs[2], cy + 32 * s)
    p_b19 = (left + (right - left) * x_fracs[3], y_rv)

    draw_polyline(draw, [p_b8, p_b12, p_b16], 8.5 * s)
    # Discontinuous jump from B=16 down to the isolated Box-19 Rhin-Viola orbit optimum
    draw_dashed_line(draw, p_b16, (p_b19[0], p_b16[1]), 5.5 * s, 10 * s, 9 * s)
    draw_thick_line(draw, (p_b19[0], p_b16[1]), p_b19, 9.0 * s)

    # Nodes for B=8, 12, 16 (hollow rings: mu > 5.513891)
    for pt in (p_b8, p_b12, p_b16):
        draw_node(draw, pt, 10.5 * s, filled=False, stroke=6.0 * s)

    # Isolated Box-19 Rhin-Viola optimum bullseye at 5.513891
    draw_node(draw, p_b19, 16.5 * s, filled=False, stroke=7.5 * s)
    draw_node(draw, p_b19, 6.5 * s, filled=True)

    # Left y-axis target anchor tick at y_rv
    draw_thick_line(draw, (left, y_rv), (left + 16 * s, y_rv), 7.0 * s)


def draw_concept_07_independent_verifier_seal(overlay: Image.Image, cx: float, cy: float, s: int) -> None:
    """
    Concept 07: Dual-Path Zero-Import Certificate Verifier & Optical Prism.
    Two strictly disjoint computational paths — Path A (searcher / loggamma-Stirling
    certify.py) and Path B (zero-import Euler-Maclaurin verify.py) — converging from
    a single integer 8-tuple apex onto an identical 20-check verified certificate ring.
    Echoes Dioptra's horizontal left-to-right optical geometry in pure mathematical form.
    """
    draw = ImageDraw.Draw(overlay)

    # Left tuple source node (the 8-tuple input alone)
    src = (cx - 148 * s, cy)
    # Right verified certificate target ring (20 checks, 0 failures)
    dst = (cx + 108 * s, cy)

    # Upper & lower independent derivation paths (certify.py vs verify.py)
    mid_top_1 = (cx - 64 * s, cy - 106 * s)
    mid_top_2 = (cx + 26 * s, cy - 106 * s)
    mid_bot_1 = (cx - 64 * s, cy + 106 * s)
    mid_bot_2 = (cx + 26 * s, cy + 106 * s)

    # Path A (top solid heavy derivation rail: searcher + Stirling/recurrence)
    draw_polyline(draw, [src, mid_top_1, mid_top_2, dst], 9.0 * s)
    # Path B (bottom independent verifier rail: Euler-Maclaurin series, dashed inner + solid outer)
    draw_polyline(draw, [src, mid_bot_1, mid_bot_2, dst], 9.0 * s)

    # Zero-import isolation barrier separating the two engines horizontally
    draw_dashed_line(draw, (cx - 88 * s, cy), (cx + 42 * s, cy), 5.5 * s, 13 * s, 11 * s)

    # Cross-verification gate rungs at the two intermediate checkpoints (stationary points & dpsi intervals)
    draw_dashed_line(draw, mid_top_1, (mid_top_1[0], cy - 18 * s), 4.5 * s, 9 * s, 8 * s)
    draw_dashed_line(draw, mid_bot_1, (mid_bot_1[0], cy + 18 * s), 4.5 * s, 9 * s, 8 * s)
    draw_dashed_line(draw, mid_top_2, (mid_top_2[0], cy - 18 * s), 4.5 * s, 9 * s, 8 * s)
    draw_dashed_line(draw, mid_bot_2, (mid_bot_2[0], cy + 18 * s), 4.5 * s, 9 * s, 8 * s)

    # Intermediate checkpoint nodes
    for pt in (mid_top_1, mid_top_2):
        draw_node(draw, pt, 10.5 * s, filled=True)
    for pt in (mid_bot_1, mid_bot_2):
        draw_node(draw, pt, 10.5 * s, filled=False, stroke=6.0 * s)

    # Source 8-tuple node
    draw_node(draw, src, 15.5 * s, filled=False, stroke=7.5 * s)
    draw_node(draw, src, 6.0 * s, filled=True)

    # Destination 20-check verified certificate seal
    r_seal = 46 * s
    draw_node(draw, dst, r_seal, filled=False, stroke=9.0 * s)
    draw_node(draw, dst, 24 * s, filled=False, stroke=5.5 * s)
    draw_node(draw, dst, 9.0 * s, filled=True)


CONCEPTS = [
    {
        "id": "arrhetos_logo_01_rhin_viola_orbit",
        "title": "Dihedral Theta_16 & 16-Form Rhin-Viola Symmetry Orbit",
        "desc": "Interlocking octagons of the 8 base tuple parameters and 8 primed linear forms modulo R1, R2",
        "draw_fn": draw_concept_01_rhin_viola_orbit,
    },
    {
        "id": "arrhetos_logo_02_coset_level_spindle",
        "title": "120-Coset Stratification & Canonical Level-4 Equator",
        "desc": "Exact 1-12-32-30-32-12-1 quotient grading of Phi/Theta highlighting the canonical 30-element E = F waist",
        "draw_fn": draw_concept_02_coset_level_spindle,
    },
    {
        "id": "arrhetos_logo_03_triple_integral_saddles",
        "title": "Triple-Integral Unit Cube & Dual Saddle Stationary Locus",
        "desc": "Isometric [0,1]^3 Beukers-Rhin-Viola domain linking interior peak (x0,y0,z0) -> c0 and exterior saddle (x1,y1,z1) -> c1",
        "draw_fn": draw_concept_03_triple_integral_saddles,
    },
    {
        "id": "arrhetos_logo_04_digamma_omega_sieve",
        "title": "Digamma Measure dpsi & Omega_E / Omega'_E Interval Sieve",
        "desc": "Strictly increasing digamma curve psi(w) projecting Stieltjes dpsi weights onto the 5 Omega_E and 17 Omega'_E intervals",
        "draw_fn": draw_concept_04_digamma_omega_sieve,
    },
    {
        "id": "arrhetos_logo_05_theodorus_incommensurable",
        "title": "Spiral of Theodorus (Pythagorean Arrhetos Incommensurables)",
        "desc": "Classical Greek sqrt(n) right-triangle spiral embodying arrhetos ('incommensurable / irrational')",
        "draw_fn": draw_concept_05_theodorus_incommensurable,
    },
    {
        "id": "arrhetos_logo_06_census_isolation_gate",
        "title": "Box-19 Census Descent & Isolated 5.513891 Horizon Gate",
        "desc": "Metrological census staircase across B = 8, 12, 16 dropping onto the isolated mu(zeta(3)) <= 5.513891 floor at B = 19",
        "draw_fn": draw_concept_06_census_isolation_gate,
    },
    {
        "id": "arrhetos_logo_07_independent_verifier_seal",
        "title": "Dual-Path Zero-Import Certificate Verifier",
        "desc": "Two disjoint arithmetic engines (certify.py vs zero-import verify.py) converging from one 8-tuple onto a 20-check seal",
        "draw_fn": draw_concept_07_independent_verifier_seal,
    },
]


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    out_dir = repo_root / "assets" / "logos"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[*] Building 7 Arrhetos logos at {WIDTH}x{HEIGHT} ({SCALE}x supersampled to {W_S}x{H_S})...")
    base_bg = create_studio_background(WIDTH, HEIGHT, seed=108)

    for idx, concept in enumerate(CONCEPTS, start=1):
        print(f"[{idx}/7] Rendering {concept['id']}: {concept['title']}...")
        overlay = Image.new("RGBA", (W_S, H_S), (0, 0, 0, 0))

        # 1. Render Left Emblem
        concept["draw_fn"](overlay, EMBLEM_CX * SCALE, EMBLEM_CY * SCALE, SCALE)

        # 2. Render Vertical Divider + Right Typography
        draw_overlay = ImageDraw.Draw(overlay)
        render_base_template(draw_overlay, scale=SCALE)

        # 3. Downsample with Lanczos anti-aliasing
        overlay_1x = overlay.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)

        # 4. Composite onto warm studio paper background
        composite = base_bg.copy()
        composite.paste(overlay_1x, (0, 0), overlay_1x)

        jpg_path = out_dir / f"{concept['id']}.jpg"
        png_path = out_dir / f"{concept['id']}.png"
        composite.save(jpg_path, quality=98, subsampling=0)
        composite.save(png_path)
        print(f"      -> Saved {jpg_path} & {png_path}")

        # Concept 05 (Spiral of Theodorus) is the canonical project logo for Arrhetos
        if concept["id"] == "arrhetos_logo_05_theodorus_incommensurable":
            main_jpg = repo_root / "assets" / "arrhetos_logo.jpg"
            main_png = repo_root / "assets" / "arrhetos_logo.png"
            composite.save(main_jpg, quality=98, subsampling=0)
            composite.save(main_png)
            print(f"      -> Promoted primary logo to {main_jpg} & {main_png}")

    print("[+] All 7 Arrhetos logos rendered successfully.")


if __name__ == "__main__":
    main()
