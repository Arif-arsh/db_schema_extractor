"""
LinkedIn Full Explainer & Results Walkthrough Video Generator
===========================================================
Generates a broadcast-quality 1920x1080 (Full HD 1080p @ 30fps) narrated explainer video
designed specifically for attaching to LinkedIn posts.

Covers with synchronized voiceover, subtitles, and real verified results:
  Scene 1: The Problem & Supported Engines (Oracle, SQL Server, Postgres, MySQL, SQLite, MongoDB)
  Scene 2: Architecture & Tech Stack Used (Auto-bootstrap, DB Inspector, ODBC Auto-Detect)
  Scene 3: Inside semantic_learner.py v3.0 (6 Layers, 652 Lexicon Entries, 10 Domains, 32 Rules)
  Scene 4: Verified Multi-Domain Results (Toll/MLFF, HR/Payroll, E-Commerce)
  Scene 5: Live CLI Run (0.194s) & Real Excel Reference (.xlsx) Preview
  Scene 6: Real Outputs — Interactive HTML ER App (.html) + Markdown & Mermaid (.md/.mmd)
  Scene 7: Engineering Takeaways (What I Learned) & Call to Action
"""

import os
import sys
import math
import wave
import argparse
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# ── Video Constants (1080p LinkedIn Landscape) ────────────────────────────────
WIDTH = 1920
HEIGHT = 1080
FPS = 30
SAMPLE_RATE = 44100

# ── Fonts ─────────────────────────────────────────────────────────────────────
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\segoeuisl.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_MONO_B = r"C:\Windows\Fonts\consolab.ttf"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"


def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


F_TITLE = get_font(FONT_BOLD, 54)
F_HEAD = get_font(FONT_BOLD, 38)
F_SUB = get_font(FONT_SEMI, 28)
F_BODY_B = get_font(FONT_BOLD, 24)
F_BODY = get_font(FONT_REG, 23)
F_SMALL_B = get_font(FONT_BOLD, 19)
F_SMALL = get_font(FONT_REG, 19)
F_TINY = get_font(FONT_REG, 16)
F_TAG = get_font(FONT_BOLD, 18)
F_MONO_B = get_font(FONT_MONO_B, 21)
F_MONO = get_font(FONT_MONO, 20)
F_MONO_S = get_font(FONT_MONO, 17)
F_CAPTION = get_font(FONT_BOLD, 26)

# ── Color Palette ─────────────────────────────────────────────────────────────
C_BG_TOP = (8, 13, 26)
C_BG_BOT = (15, 25, 48)
C_PANEL = (16, 24, 42)
C_PANEL_ALT = (22, 33, 56)
C_BORDER = (51, 65, 92)
C_WHITE = (248, 250, 252)
C_MUTED = (148, 163, 184)
C_SLATE = (203, 213, 225)
C_EMERALD = (16, 185, 129)
C_EMERALD_LT = (110, 231, 183)
C_SKY = (14, 165, 233)
C_SKY_LT = (125, 211, 252)
C_INDIGO = (99, 102, 241)
C_PURPLE = (168, 85, 247)
C_PURPLE_LT = (216, 180, 254)
C_AMBER = (245, 158, 11)
C_AMBER_LT = (253, 230, 138)
C_ROSE = (244, 63, 94)
C_ROSE_LT = (253, 164, 175)
C_TEAL_HDR = (29, 78, 107)       # Exact Excel HEADER_FILL #1D4E6B
C_XLS_STRIPE1 = (217, 234, 243)  # Exact Excel TABLE_FILL #D9EAF3
C_XLS_STRIPE2 = (235, 245, 251)  # Exact Excel ALT_FILL #EBF5FB
C_XLS_PK = (255, 243, 205)       # Exact Excel PK_FILL #FFF3CD
C_DARK_TEXT = (15, 23, 42)


# ── Precomputed Static Background (Fast 1080p Rendering) ─────────────────────
def build_static_bg() -> Image.Image:
    y = np.linspace(0.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
    r = (C_BG_TOP[0] * (1 - y) + C_BG_BOT[0] * y).astype(np.uint8)
    g = (C_BG_TOP[1] * (1 - y) + C_BG_BOT[1] * y).astype(np.uint8)
    b = (C_BG_TOP[2] * (1 - y) + C_BG_BOT[2] * y).astype(np.uint8)
    arr = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    arr[:, :, 0] = r
    arr[:, :, 1] = g
    arr[:, :, 2] = b
    arr[:, :, 3] = 255

    # Faint ambient radial glow in upper-right and lower-left
    yy, xx = np.ogrid[:HEIGHT, :WIDTH]
    dist1 = np.sqrt((xx - WIDTH * 0.82) ** 2 + (yy - HEIGHT * 0.18) ** 2)
    glow1 = np.clip(1.0 - dist1 / 520.0, 0.0, 1.0) ** 2
    dist2 = np.sqrt((xx - WIDTH * 0.16) ** 2 + (yy - HEIGHT * 0.80) ** 2)
    glow2 = np.clip(1.0 - dist2 / 480.0, 0.0, 1.0) ** 2

    arr[:, :, 0] = np.clip(arr[:, :, 0] + glow1 * 14 + glow2 * 8, 0, 255).astype(np.uint8)
    arr[:, :, 1] = np.clip(arr[:, :, 1] + glow1 * 38 + glow2 * 45, 0, 255).astype(np.uint8)
    arr[:, :, 2] = np.clip(arr[:, :, 2] + glow1 * 90 + glow2 * 55, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGBA")
    draw = ImageDraw.Draw(img)
    grid_spacing = 60
    for gx in range(0, WIDTH, grid_spacing):
        draw.line([(gx, 0), (gx, HEIGHT)], fill=(21, 33, 60), width=1)
    for gy in range(0, HEIGHT, grid_spacing):
        draw.line([(0, gy), (WIDTH, gy)], fill=(21, 33, 60), width=1)
    return img


STATIC_BG = build_static_bg()


# ── Easing & Drawing Helpers ──────────────────────────────────────────────────
def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _blend_rgb(fg, alpha_u8: int, bg=(14, 22, 40)):
    a = max(0.0, min(1.0, alpha_u8 / 255.0))
    return tuple(int(bg[i] * (1.0 - a) + fg[i] * a) for i in range(3))


def draw_rr(draw, bbox, fill, border=None, border_w=2, radius=14):
    if isinstance(fill, tuple) and len(fill) == 4:
        fill = _blend_rgb(fill[:3], fill[3])
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=border, width=border_w)


def draw_db_icon(draw, cx, cy, size, color):
    """Crisp vector database cylinder icon (no emoji dependency)."""
    w = size
    h = int(size * 1.15)
    x0, x1 = cx - w // 2, cx + w // 2
    y0, y1 = cy - h // 2, cy + h // 2
    eh = max(8, int(h * 0.26))
    body_fill = _blend_rgb(color, 55, C_PANEL_ALT)
    cap_fill = _blend_rgb(color, 110, C_PANEL_ALT)
    # Body
    draw.rectangle([x0, y0 + eh // 2, x1, y1 - eh // 2], fill=body_fill)
    draw.line([(x0, y0 + eh // 2), (x0, y1 - eh // 2)], fill=color, width=2)
    draw.line([(x1, y0 + eh // 2), (x1, y1 - eh // 2)], fill=color, width=2)
    # Bottom arc
    draw.arc([x0, y1 - eh, x1, y1], start=0, end=180, fill=color, width=2)
    # Mid divider arc
    ym = (y0 + y1) // 2
    draw.arc([x0, ym - eh // 2, x1, ym + eh // 2], start=0, end=180, fill=color, width=2)
    # Top ellipse
    draw.ellipse([x0, y0, x1, y0 + eh], fill=cap_fill, outline=color, width=2)


def draw_check_badge(draw, cx, cy, r, bg_color, check_color=(10, 15, 29)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg_color)
    draw.line(
        [(cx - int(r * 0.45), cy + int(r * 0.05)),
         (cx - int(r * 0.1), cy + int(r * 0.40)),
         (cx + int(r * 0.48), cy - int(r * 0.35))],
        fill=check_color, width=max(2, r // 4)
    )


def wrap_lines(draw, text, font, max_px):
    words = text.split()
    lines, cur = [], []
    for w in words:
        cand = " ".join(cur + [w])
        if draw.textlength(cand, font=font) <= max_px:
            cur.append(w)
        else:
            if cur:
                lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def draw_header_bar(draw, scene_idx: int, total_scenes: int, badge_text: str, badge_color, title: str, subtitle: str, t_local: float):
    fade = ease_out_cubic(clip01(t_local / 0.45))
    dy = int((1.0 - fade) * 20)

    # Top-left pill badge
    bw = int(draw.textlength(badge_text, font=F_TAG)) + 44
    draw_rr(draw, [90, 46 + dy, 90 + bw, 82 + dy],
            fill=(badge_color[0], badge_color[1], badge_color[2], 35), border=badge_color, border_w=2, radius=8)
    draw.text((90 + bw // 2, 64 + dy), badge_text, fill=badge_color, font=F_TAG, anchor="mm")

    # Top-right scene indicator dots + text
    step_lbl = f"PART {scene_idx + 1} / {total_scenes}"
    draw.text((WIDTH - 90, 58 + dy), step_lbl, fill=C_MUTED, font=F_TAG, anchor="rm")
    dot_start_x = WIDTH - 90 - 7 * 22
    for i in range(total_scenes):
        dx = dot_start_x + i * 22
        is_curr = (i == scene_idx)
        col = badge_color if is_curr else ((71, 85, 105) if i < scene_idx else (36, 48, 72))
        rad = 6 if is_curr else 4
        draw.ellipse([dx - rad, 84 - rad + dy, dx + rad, 84 + rad + dy], fill=col)

    # Main Title & Subtitle
    draw.text((90, 102 + dy), title, fill=C_WHITE, font=F_TITLE)
    draw.text((90, 166 + dy), subtitle, fill=C_SLATE, font=F_SUB)


def draw_subtitle_caption(draw, captions_list, t_local, scene_dur):
    """
    Draws high-contrast LinkedIn-friendly synchronized captions near bottom of screen.
    captions_list: list of (frac_start, frac_end, text)
    """
    frac = t_local / max(0.1, scene_dur)
    active_txt = ""
    for f0, f1, txt in captions_list:
        if f0 <= frac <= f1:
            active_txt = txt
            break
    if not active_txt:
        return

    lines = wrap_lines(draw, active_txt, F_CAPTION, WIDTH - 320)[:2]
    line_h = 34
    box_h = 20 + len(lines) * line_h
    max_lw = max(draw.textlength(l, font=F_CAPTION) for l in lines)
    box_w = min(WIDTH - 160, int(max_lw) + 72)
    x0 = (WIDTH - box_w) // 2
    y1 = HEIGHT - 28
    y0 = y1 - box_h
    draw_rr(draw, [x0, y0, x0 + box_w, y1], fill=(6, 10, 20, 235), border=(56, 72, 102), border_w=1, radius=12)
    for idx, line in enumerate(lines):
        ly = y0 + 12 + idx * line_h + line_h // 2
        draw.text((WIDTH // 2, ly), line, fill=C_WHITE, font=F_CAPTION, anchor="mm")


# ── SCENE DEFINITIONS & NARRATION SCRIPTS ─────────────────────────────────────
SCENES = [
    {
        "id": "problem",
        "title": "The Problem & Vision",
        "narration": (
            "Inherited an undocumented database with cryptic column names and zero E R diagrams? "
            "Writing schema dictionaries manually takes days and goes stale immediately. "
            "So I built the Database Schema Documentation Suite: a Python tool that inspects any live database "
            "and generates complete documentation in one command."
        ),
        "captions": [
            (0.00, 0.34, "Inherited an undocumented database with cryptic columns & zero ER diagrams?"),
            (0.34, 0.62, "Manual schema dictionaries take days and quickly become outdated."),
            (0.62, 1.00, "DB Schema Documentation Suite inspects live DBs and builds full docs in 1 go."),
        ],
    },
    {
        "id": "architecture",
        "title": "Architecture & Stack Used",
        "narration": (
            "Here is how the pipeline works under the hood. "
            "On first launch, a self-bootstrapping script installs missing drivers automatically. "
            "The universal inspector uses SQL Alchemy reflection and Pie Mongo, normalizing Oracle, "
            "Postgres Q L, MySQL, SQLite, MongoDB, and SQL Server Windows Authentication via local O D B C driver auto-detection."
        ),
        "captions": [
            (0.00, 0.25, "How it works: auto-bootstrapping Python setup checks & installs dependencies on run 1."),
            (0.25, 0.62, "db_inspector.py uses SQLAlchemy inspect() & PyMongo across 6 database engines."),
            (0.62, 1.00, "Auto-detects Windows ODBC drivers + parses .NET XML, JSON, & Windows Auth strings."),
        ],
    },
    {
        "id": "semantic_engine",
        "title": "6-Layer Semantic Engine",
        "narration": (
            "The brain of the tool is semantic learner version three, requiring zero L L M A P I keys. "
            "Across six layers, it strips dialect noise like Oracle numbers and S Q L Server collations, "
            "splits camel case and compressed tokens, matches six hundred fifty two curated terms, "
            "auto-detects ten domains, and runs thirty two type-aware inference rules."
        ),
        "captions": [
            (0.00, 0.28, "semantic_learner.py v3.0 runs 100% locally — zero LLM API key required."),
            (0.28, 0.64, "6 Layers: Dialect normalizer, Morphological tokenizer, & 652 curated lexicon terms."),
            (0.64, 1.00, "Auto-detects 10 business domains, 11 table archetypes & applies 32 column rules."),
        ],
    },
    {
        "id": "multi_domain_results",
        "title": "Verified Multi-DB Outputs",
        "narration": (
            "Here are verified outputs tested across Oracle Toll, SQL Server Payroll, and Postgres E-Commerce schemas. "
            "Created by becomes creator user I D, T D S Amount maps to Tax Deducted at Source, "
            "Pay Month becomes calendar month one to twelve, shipping address explains delivery usage, "
            "and flag characters convert directly into clear boolean definitions."
        ),
        "captions": [
            (0.00, 0.30, "Verified outputs across Oracle (Toll), SQL Server (HR/Payroll), & PostgreSQL (E-Commerce):"),
            (0.30, 0.64, "CRTD_BY -> creator attribution | TDSAmount -> Tax Deducted at Source | PayMonth -> 1-12 period."),
            (0.64, 1.00, "shipping_addr & CHAR(1) IS_BLACKLISTED_FLG resolve into accurate business descriptions."),
        ],
    },
    {
        "id": "excel_showcase",
        "title": "Live Run & Excel Output",
        "narration": (
            "Let us see a real end-to-end export on a six-table, forty-one-column Toll Operations database. "
            "Execution completes in zero point one nine seconds. "
            "Using Open Pie X L, it produces a styled Excel workbook with merged table groups, "
            "gold-highlighted primary keys, alternating row stripes, and a complete Table Summary inventory."
        ),
        "captions": [
            (0.00, 0.32, "Live run: 6 tables & 41 columns extracted and enriched in just 0.194 seconds!"),
            (0.32, 0.68, "Outputs a styled .xlsx workbook via openpyxl with PK highlights & merged table groups."),
            (0.68, 1.00, "Includes both a column-level Schema sheet and a Table Summary inventory tab."),
        ],
    },
    {
        "id": "html_mermaid_showcase",
        "title": "HTML ER & Mermaid Docs",
        "narration": (
            "Simultaneously, all deliverables land inside one timestamped export folder. "
            "You get an offline interactive H T M L E R visualizer built with Tailwind, "
            "featuring domain filters, instant search, and an inspector drawer, "
            "plus Markdown documentation and a sanitized Mermaid E R diagram ready for GitHub wikis."
        ),
        "captions": [
            (0.00, 0.28, "All 4 deliverables export together in one timestamped directory automatically."),
            (0.28, 0.66, "Interactive HTML ER App: offline browser search, domain filters, & Entity Inspector drawer."),
            (0.66, 1.00, "Markdown docs & sanitized .mmd Mermaid ER diagram ready for GitHub, Notion, or wikis."),
        ],
    },
    {
        "id": "learnings_cta",
        "title": "What I Learned & Try It",
        "narration": (
            "Building this sharpened my skills in Python string processing, multi-dialect S Q L normalization, "
            "S Q L Alchemy metadata reflection, automated Excel styling, and dependency-free web visualization. "
            "Connect it to your database with one command. Drop a comment below or check the first comment for the link."
        ),
        "captions": [
            (0.00, 0.45, "What I learned: multi-dialect SQL parsing, morphological tokenizing & SQLAlchemy reflection."),
            (0.45, 0.72, "Plus openpyxl styling, ODBC auto-detection, & dependency-free interactive HTML apps."),
            (0.72, 1.00, "One command. 6 Database engines. Check the first comment or DM to try it out!"),
        ],
    },
]


# ── SCENE RENDERERS (1920x1080) ───────────────────────────────────────────────

def render_scene_0(draw, t_local, dur):
    """Scene 1: The Problem & Vision"""
    draw_header_bar(draw, 0, len(SCENES), "THE PROBLEM & SOLUTION", C_SKY_LT,
                    "Stop Documenting Databases Manually",
                    "Turn undocumented tables and cryptic column names into live docs in seconds", t_local)

    # Left Card: The Pain Points
    lx0, ly0, lx1, ly1 = 90, 230, 880, 910
    p1 = ease_out_cubic(clip01(t_local / 0.6))
    draw_rr(draw, [lx0, ly0, lx1, ly1], fill=C_PANEL, border=C_ROSE, border_w=2, radius=18)
    draw_rr(draw, [lx0 + 28, ly0 + 26, lx0 + 305, ly0 + 66], fill=(244, 63, 94, 40), border=C_ROSE, border_w=1, radius=8)
    draw.text((lx0 + 166, ly0 + 46), "WITHOUT THIS TOOL", fill=C_ROSE_LT, font=F_TAG, anchor="mm")
    draw.text((lx0 + 28, ly0 + 86), "Cryptic Legacy Schemas", fill=C_WHITE, font=F_HEAD)

    pain_rows = [
        ("CRTD_BY", "VARCHAR2", "Who knows if this is ID or username?"),
        ("TDSAmount", "DECIMAL", "Zero comments in SQL Server metadata"),
        ("IS_BLACKLISTED_FLG", "CHAR(1)", "Hidden flag logic across 100+ tables"),
        ("TXN_STATUS_CD", "CHAR(2)", "No FK links or wiki ER diagrams"),
    ]
    for i, (col, dt, desc) in enumerate(pain_rows):
        d = clip01((t_local - (0.3 + i * 0.28)) / 0.45)
        if d > 0:
            ry = ly0 + 155 + i * 115
            draw_rr(draw, [lx0 + 28, ry, lx1 - 28, ry + 95], fill=C_PANEL_ALT, border=(75, 45, 60), border_w=1, radius=12)
            draw.text((lx0 + 50, ry + 20), col, fill=C_AMBER_LT, font=F_MONO_B)
            draw.text((lx0 + 340, ry + 21), dt, fill=C_MUTED, font=F_MONO_S)
            draw.text((lx0 + 50, ry + 56), desc, fill=C_ROSE_LT, font=F_BODY)
            # Small "?" warning badge
            draw_rr(draw, [lx1 - 125, ry + 24, lx1 - 46, ry + 64], fill=(244, 63, 94, 50), border=C_ROSE, border_w=1, radius=8)
            draw.text((lx1 - 85, ry + 44), "? NO DOCS", fill=C_ROSE_LT, font=F_TINY, anchor="mm")

    # Bottom pain stat
    if t_local > 1.8:
        draw_rr(draw, [lx0 + 28, ly1 - 74, lx1 - 28, ly1 - 22], fill=(40, 22, 34), border=C_ROSE, border_w=1, radius=10)
        draw.text(((lx0 + lx1) // 2, ly1 - 48), "Hours wasted digging through SQL queries & stale Confluence wikis",
                  fill=C_ROSE_LT, font=F_SMALL_B, anchor="mm")

    # Animated center arrow
    if t_local > 1.2:
        ax = 935
        ay = 560
        draw.line([(902, ay), (978, ay)], fill=C_EMERALD, width=5)
        draw.polygon([(976, ay - 14), (1004, ay), (976, ay + 14)], fill=C_EMERALD)

    # Right Card: Supported Engines & Promise
    rx0, ry0, rx1, ry1 = 1020, 230, WIDTH - 90, 910
    draw_rr(draw, [rx0, ry0, rx1, ry1], fill=C_PANEL, border=C_EMERALD, border_w=2, radius=18)
    draw_rr(draw, [rx0 + 28, ry0 + 26, rx0 + 390, ry0 + 66], fill=(16, 185, 129, 40), border=C_EMERALD, border_w=1, radius=8)
    draw.text((rx0 + 209, ry0 + 46), "DB SCHEMA DOCUMENTATION SUITE", fill=C_EMERALD_LT, font=F_TAG, anchor="mm")
    draw.text((rx0 + 28, ry0 + 86), "Supports All Major DB Engines", fill=C_WHITE, font=F_HEAD)

    engines = [
        ("Oracle DB", "Service / SID • NUMBER / VARCHAR2", (234, 88, 12)),
        ("SQL Server", "Windows Auth & SQL Auth • ODBC", (14, 165, 233)),
        ("PostgreSQL", "TIMESTAMPTZ • SERIAL • public schema", (59, 130, 246)),
        ("MySQL / MariaDB", "pymysql reflection • TINYINT flags", (245, 158, 11)),
        ("SQLite", "Local .db files • instant audit", (168, 85, 247)),
        ("MongoDB", "Samples BSON docs & nested types", (34, 197, 94)),
    ]
    cw, ch = 370, 128
    for i, (name, sub, col) in enumerate(engines):
        d = clip01((t_local - (0.6 + i * 0.22)) / 0.45)
        if d > 0:
            col_i = i % 2
            row_i = i // 2
            cx0 = rx0 + 28 + col_i * (cw + 22)
            cy0 = ry0 + 148 + row_i * (ch + 16)
            draw_rr(draw, [cx0, cy0, cx0 + cw, cy0 + ch], fill=C_PANEL_ALT, border=col, border_w=2, radius=14)
            draw_db_icon(draw, cx0 + 42, cy0 + 48, 34, col)
            draw.text((cx0 + 78, cy0 + 22), name, fill=C_WHITE, font=F_BODY_B)
            draw.text((cx0 + 78, cy0 + 56), sub, fill=C_SLATE, font=F_TINY)
            draw_check_badge(draw, cx0 + cw - 28, cy0 + 28, 12, C_EMERALD)
            draw.text((cx0 + 22, cy0 + 96), "Auto-documented in 1 command", fill=col, font=F_TINY)

    # Bottom green promise pill
    if t_local > 2.2:
        draw_rr(draw, [rx0 + 28, ly1 - 74, rx1 - 28, ly1 - 22], fill=(12, 46, 38), border=C_EMERALD, border_w=1, radius=10)
        draw.text(((rx0 + rx1) // 2, ly1 - 48), "Excel (.xlsx)  +  Interactive ER (.html)  +  Markdown (.md)  +  Mermaid (.mmd)",
                  fill=C_EMERALD_LT, font=F_SMALL_B, anchor="mm")


def render_scene_1(draw, t_local, dur):
    """Scene 2: Architecture & Tech Stack Used"""
    draw_header_bar(draw, 1, len(SCENES), "ARCHITECTURE & TECH STACK", C_SKY_LT,
                    "How Everything Connects Under the Hood",
                    "Zero manual dependency install • Multi-engine reflection • Single timestamped export", t_local)

    stages = [
        ("1. ENTRY & SETUP", "generate_schema_excel.py", C_EMERALD,
         ["importlib.util.find_spec()", "Auto-installs openpyxl, SQLAlchemy", "Auto-installs oracledb, pyodbc, pymongo", "Interactive CLI wizard or --conn flag"]),
        ("2. DB INSPECTOR", "db_inspector.py", C_SKY,
         ["SQLAlchemy create_engine + inspect()", "Extracts PKs, FKs & native comments", "pyodbc.drivers() Windows Auth detect", "Parses .NET XML, JSON & ADO.NET URIs"]),
        ("3. SEMANTIC ENGINE", "semantic_learner.py v3.0", C_PURPLE,
         ["6-Layer inference pipeline", "652 curated lexicon & acronym entries", "10 business domains + 11 table classes", "Optional Layer 6 Gemini / OpenAI REST"]),
        ("4. ONE-GO EXPORTS", "exports/<DB>_export_<ts>/", C_AMBER,
         ["excel_generator.py (openpyxl styles)", "html_generator.py (Tailwind ER app)", "markdown_generator.py (FK matrix)", "Sanitized standalone .mmd diagram"]),
    ]

    sw, sh = 405, 500
    gap = 38
    start_x = 90
    y0 = 240

    for i, (tag, fname, col, bullets) in enumerate(stages):
        reveal = ease_out_cubic(clip01((t_local - i * 0.65) / 0.55))
        if reveal <= 0.01:
            continue
        x0 = start_x + i * (sw + gap)
        x1 = x0 + sw
        y1 = y0 + sh

        # Active glow border when stage is currently narrating
        is_hl = (t_local >= i * 2.1) and (t_local < (i + 1) * 2.5 or i == 3)
        bw = 3 if is_hl else 2
        draw_rr(draw, [x0, y0, x1, y1], fill=C_PANEL, border=col, border_w=bw, radius=16)

        # Header band
        draw_rr(draw, [x0 + 18, y0 + 20, x0 + 235, y0 + 54], fill=(col[0], col[1], col[2], 40), border=col, border_w=1, radius=8)
        draw.text((x0 + 126, y0 + 37), tag, fill=col, font=F_TINY, anchor="mm")

        draw.text((x0 + 22, y0 + 74), fname, fill=C_WHITE, font=F_BODY_B)
        draw.line([(x0 + 20, y0 + 115), (x1 - 20, y0 + 115)], fill=C_BORDER, width=1)

        for bi, b in enumerate(bullets):
            by = y0 + 142 + bi * 82
            draw_rr(draw, [x0 + 18, by, x1 - 18, by + 64], fill=C_PANEL_ALT, border=(46, 58, 84), border_w=1, radius=10)
            draw_check_badge(draw, x0 + 40, by + 32, 11, col)
            lines = wrap_lines(draw, b, F_SMALL, sw - 92)
            for li, l in enumerate(lines[:2]):
                draw.text((x0 + 62, by + (18 if len(lines) > 1 else 22) + li * 22), l, fill=C_SLATE, font=F_SMALL)

        # Connector arrow to next stage
        if i < 3 and t_local > (i + 1) * 0.65:
            ax0 = x1 + 4
            ax1 = x1 + gap - 6
            ay = y0 + sh // 2
            draw.line([(ax0, ay), (ax1 - 10, ay)], fill=C_EMERALD_LT, width=4)
            draw.polygon([(ax1 - 12, ay - 9), (ax1, ay), (ax1 - 12, ay + 9)], fill=C_EMERALD_LT)

    # Bottom CLI command bar (Windows Auth real verified syntax)
    draw_rr(draw, [90, 780, WIDTH - 90, 910], fill=(10, 15, 28), border=C_SKY, border_w=2, radius=14)
    draw.text((120, 800), "ONE COMMAND SUPPORTING WINDOWS AUTH, SQL AUTH, ORACLE SERVICE/SID, POSTGRES, MYSQL, SQLITE & MONGO:",
              fill=C_SKY_LT, font=F_TINY)
    cmd = r'python generate_schema_excel.py --conn "Server=.\SQLEXPRESS;Database=MyDB;Trusted_Connection=True;"'
    chars = int(min(len(cmd), max(0, (t_local - 1.5) * 32)))
    draw.text((120, 845), f"> {cmd[:chars]}" + ("_" if chars < len(cmd) else ""), fill=C_EMERALD_LT, font=F_MONO_B)


def render_scene_2(draw, t_local, dur):
    """Scene 3: Inside semantic_learner.py v3.0 (6-Layer Architecture + Live Trace)"""
    draw_header_bar(draw, 2, len(SCENES), "SEMANTIC_LEARNER.PY v3.0", C_PURPLE_LT,
                    "How the 6-Layer Semantic Engine Thinks",
                    "Pure Python rule-based intelligence — 652 lexicon entries, 10 domains, 32 rules", t_local)

    layers = [
        ("LAYER 0", "Native Metadata Passthrough", "Reads DB COMMENT ON TABLE / COLUMN & extended properties first", C_SLATE),
        ("LAYER 1", "SQL Dialect Normalizer", "Strips [brackets], COLLATE clauses, NUMBER -> DECIMAL, BIT -> BOOLEAN", C_SKY),
        ("LAYER 2", "Morphological Tokenizer + _singularise", "Splits snake_case, camelCase, Oracle names & fixes plurals cleanly", C_INDIGO),
        ("LAYER 3", "Curated Vocabulary Matcher", "289 Acronyms + 363 Domain Terms = 652 cross-industry entries", C_PURPLE),
        ("LAYER 4", "Schema-Context Graph", "Auto-detects 10 domains & classifies 11 table archetypes (Master/Txn/Audit)", C_AMBER),
        ("LAYER 5 & 6", "32 Type-Aware Rules + Optional AI", "Combines tokens + SQL data types; optional Gemini / OpenAI REST layer", C_EMERALD),
    ]

    # Left panel: 6 Layers Stack
    lx0, ly0, lx1, ly1 = 90, 225, 1050, 915
    draw_rr(draw, [lx0, ly0, lx1, ly1], fill=C_PANEL, border=C_BORDER, border_w=2, radius=16)
    for i, (ltag, lname, ldesc, col) in enumerate(layers):
        row_y = ly0 + 22 + i * 110
        revealed = clip01((t_local - i * 0.45) / 0.4)
        active = int((t_local / max(1.0, dur - 1.5)) * 6) == i
        if revealed > 0:
            draw_rr(draw, [lx0 + 22, row_y, lx1 - 22, row_y + 94],
                    fill=(28, 38, 66) if active else C_PANEL_ALT,
                    border=col if (active or revealed >= 1.0) else C_BORDER,
                    border_w=3 if active else 1, radius=12)
            draw_rr(draw, [lx0 + 38, row_y + 22, lx0 + 180, row_y + 70],
                    fill=(col[0], col[1], col[2], 45), border=col, border_w=1, radius=8)
            draw.text((lx0 + 109, row_y + 46), ltag, fill=col, font=F_SMALL_B, anchor="mm")
            draw.text((lx0 + 202, row_y + 18), lname, fill=C_WHITE, font=F_BODY_B)
            draw.text((lx0 + 202, row_y + 52), ldesc, fill=C_SLATE, font=F_SMALL)

    # Right panel: Live Step-by-Step Trace Example (TDSAmount)
    rx0, ry0, rx1, ry1 = 1085, 225, WIDTH - 90, 915
    draw_rr(draw, [rx0, ry0, rx1, ry1], fill=C_PANEL, border=C_PURPLE, border_w=2, radius=16)
    draw.text((rx0 + 28, ry0 + 24), "LIVE TRACE EXAMPLE", fill=C_PURPLE_LT, font=F_TAG)
    draw.text((rx0 + 28, ry0 + 54), "Raw Input: PAYROLL.TDSAmount", fill=C_WHITE, font=F_HEAD)
    draw.text((rx0 + 28, ry0 + 100), "SQL Type: [decimal](10,2)", fill=C_MUTED, font=F_MONO)

    trace_steps = [
        ("L1 Normalize Type", "[decimal](10,2)  ->  DECIMAL", C_SKY, 1.2),
        ("L2 Split CamelCase", "TDSAmount  ->  ['TDS', 'Amount']", C_INDIGO, 2.2),
        ("L4 Detect Domain", "PAYROLL + EMPLOYEES  ->  HR/Payroll (Transaction)", C_AMBER, 3.2),
        ("L3 + L5 Apply Rule 5", "HR Deduction Acronym 'TDS' + Amount token match", C_PURPLE, 4.2),
        ("Final Output", '"Tax Deducted at Source (TDS) contribution deducted from the gross salary."', C_EMERALD, 5.2),
    ]
    for i, (step_name, step_val, col, delay) in enumerate(trace_steps):
        if t_local > delay:
            sy = ry0 + 150 + i * 105
            box_h = 92 if i < 4 else 112
            draw_rr(draw, [rx0 + 26, sy, rx1 - 26, sy + box_h],
                    fill=(15, 42, 36) if i == 4 else C_PANEL_ALT,
                    border=col, border_w=2 if i == 4 else 1, radius=12)
            draw.text((rx0 + 44, sy + 14), step_name, fill=col, font=F_SMALL_B)
            lines = wrap_lines(draw, step_val, F_MONO_S if i < 4 else F_BODY_B, (rx1 - rx0) - 96)
            for li, l in enumerate(lines[:2]):
                draw.text((rx0 + 44, sy + 44 + li * 26), l, fill=C_WHITE if i == 4 else C_SLATE,
                          font=F_MONO_S if i < 4 else F_SMALL_B)


def render_scene_3(draw, t_local, dur):
    """Scene 4: Verified Multi-Domain Output Results"""
    draw_header_bar(draw, 3, len(SCENES), "VERIFIED MULTI-DB OUTPUTS", C_EMERALD_LT,
                    "Accurate Business Meanings Across Every Dialect",
                    "Verified outputs from Oracle (Toll), SQL Server (HR/Payroll), & PostgreSQL (E-Commerce)", t_local)

    # Top domain pills strip
    domains_shown = [
        ("ORACLE / TOLL OPS", "VEHICLES • TOLL_TRANSACTIONS • AUDIT_LOG", (234, 88, 12)),
        ("SQL SERVER / HR PAYROLL", "EMPLOYEES • PAYROLL • DEPARTMENTS", C_SKY),
        ("POSTGRESQL / E-COMMERCE", "CUSTOMERS • ORDERS • PRODUCTS", C_INDIGO),
    ]
    pw = 560
    for i, (dtitle, dtbls, col) in enumerate(domains_shown):
        px0 = 90 + i * (pw + 30)
        draw_rr(draw, [px0, 225, px0 + pw, 305], fill=C_PANEL, border=col, border_w=2, radius=12)
        draw_db_icon(draw, px0 + 36, 265, 28, col)
        draw.text((px0 + 70, 238), dtitle, fill=col, font=F_SMALL_B)
        draw.text((px0 + 70, 268), dtbls, fill=C_SLATE, font=F_TINY)

    # Results Table
    tx0, ty0, tx1, ty1 = 90, 330, WIDTH - 90, 915
    draw_rr(draw, [tx0, ty0, tx1, ty1], fill=C_PANEL, border=C_BORDER, border_w=2, radius=16)

    # Header Row
    draw_rr(draw, [tx0, ty0, tx1, ty0 + 58], fill=(24, 38, 66), radius=16)
    draw.rectangle([tx0, ty0 + 40, tx1, ty0 + 58], fill=(24, 38, 66))
    draw.line([(tx0, ty0 + 58), (tx1, ty0 + 58)], fill=C_BORDER, width=2)
    draw.text((tx0 + 30, ty0 + 29), "DB COLUMN", fill=C_MUTED, font=F_SMALL_B, anchor="lm")
    draw.text((tx0 + 360, ty0 + 29), "NORMALIZED TYPE", fill=C_MUTED, font=F_SMALL_B, anchor="lm")
    draw.text((tx0 + 590, ty0 + 29), "DOMAIN", fill=C_MUTED, font=F_SMALL_B, anchor="lm")
    draw.text((tx0 + 790, ty0 + 29), "ACTUAL INFERRED BUSINESS DESCRIPTION", fill=C_EMERALD_LT, font=F_SMALL_B, anchor="lm")

    rows = [
        ("AUDIT_LOG.CRTD_BY", "VARCHAR", "Audit", "Username or user ID of the person who created this record.", C_PURPLE),
        ("PAYROLL.TDSAmount", "DECIMAL", "HR/Payroll", "Tax Deducted at Source (TDS) contribution deducted from the gross salary.", C_SKY),
        ("PAYROLL.PayMonth", "INT", "HR/Payroll", "Calendar month number (1–12) of the pay period.", C_SKY),
        ("ORDERS.shipping_addr", "TEXT", "E-Commerce", "Shipping or delivery address where the order/item will be sent.", C_INDIGO),
        ("VEHICLES.IS_BLACKLISTED_FLG", "CHAR", "Toll/MLFF", "Boolean flag indicating whether blacklisted applies (1/true = yes, 0/false = no).", (234, 88, 12)),
        ("VEHICLES.VRN", "VARCHAR", "Toll/MLFF", "Vehicle Registration Number.", (234, 88, 12)),
    ]

    for i, (col_n, dt, dom, desc, col) in enumerate(rows):
        ry = ty0 + 68 + i * 86
        draw.line([(tx0 + 20, ry + 82), (tx1 - 20, ry + 82)], fill=(30, 42, 68), width=1)
        # Col pill
        draw_rr(draw, [tx0 + 24, ry + 14, tx0 + 340, ry + 64], fill=C_PANEL_ALT, border=(56, 72, 102), border_w=1, radius=8)
        draw.text((tx0 + 38, ry + 39), col_n, fill=C_WHITE, font=F_MONO_S, anchor="lm")
        # Type
        draw.text((tx0 + 360, ry + 39), dt, fill=C_AMBER_LT, font=F_MONO_S, anchor="lm")
        # Domain pill
        draw_rr(draw, [tx0 + 580, ry + 18, tx0 + 745, ry + 60], fill=(col[0], col[1], col[2], 40), border=col, border_w=1, radius=8)
        draw.text((tx0 + 662, ry + 39), dom, fill=col, font=F_TINY, anchor="mm")

        # Animated reveal of actual result
        if t_local > 0.25 + i * 0.48:
            draw.line([(tx0 + 754, ry + 39), (tx0 + 776, ry + 39)], fill=C_EMERALD, width=3)
            draw_rr(draw, [tx0 + 784, ry + 10, tx1 - 24, ry + 68], fill=(16, 40, 38), border=C_EMERALD, border_w=1, radius=10)
            draw.text((tx0 + 802, ry + 39), desc, fill=C_WHITE, font=F_SMALL_B, anchor="lm")


def render_scene_4(draw, t_local, dur):
    """Scene 5: Live CLI Run (0.194s) & Real Excel Reference (.xlsx) Preview"""
    draw_header_bar(draw, 4, len(SCENES), "LIVE RESULT #1 • TERMINAL + EXCEL (.XLSX)", C_EMERALD_LT,
                    "0.194s Export -> Styled Excel Reference Workbook",
                    "Real output from running TollOps_Core.db (6 tables, 41 columns) via openpyxl", t_local)

    # Left: Real CLI Terminal Execution
    tx0, ty0, tx1, ty1 = 90, 225, 790, 915
    draw_rr(draw, [tx0, ty0, tx1, ty1], fill=(10, 14, 22), border=C_SKY, border_w=2, radius=14)
    draw_rr(draw, [tx0, ty0, tx1, ty0 + 44], fill=(22, 29, 44), radius=14)
    draw.rectangle([tx0, ty0 + 28, tx1, ty0 + 44], fill=(22, 29, 44))
    draw.ellipse([tx0 + 18, ty0 + 14, tx0 + 32, ty0 + 28], fill=C_ROSE)
    draw.ellipse([tx0 + 42, ty0 + 14, tx0 + 56, ty0 + 28], fill=C_AMBER)
    draw.ellipse([tx0 + 66, ty0 + 14, tx0 + 80, ty0 + 28], fill=C_EMERALD)
    draw.text(((tx0 + tx1) // 2, ty0 + 22), "Terminal Output (Live Run)", fill=C_MUTED, font=F_TINY, anchor="mm")

    cli_lines = [
        (0.0, "> python generate_schema_excel.py --conn sqlite:///TollOps_Core.db", C_SKY_LT),
        (0.5, "[1/4] Extracting live DB structure...", C_SLATE),
        (1.0, "      -> Discovered 6 tables with 41 total columns.", C_AMBER_LT),
        (1.5, "[2/4] Analyzing semantics (learning descriptions)...", C_SLATE),
        (2.0, "      -> Domain detected: Toll/Transport", C_PURPLE_LT),
        (2.5, "[3/4] Exporting all deliverables in ONE GO:", C_SLATE),
        (3.0, "  1. TollOps_Core_Schema_Reference.xlsx (9.4 KB)", C_EMERALD_LT),
        (3.4, "  2. TollOps_Core_Interactive_ER_Visualizer.html", C_EMERALD_LT),
        (3.8, "  3. TollOps_Core_Schema_Documentation.md", C_EMERALD_LT),
        (4.2, "  4. TollOps_Core_ER_Diagram.mmd", C_EMERALD_LT),
        (4.8, "ALL EXPORTS COMPLETED IN 0.194 SECONDS!", C_EMERALD),
    ]
    for idx, (delay, text, col) in enumerate(cli_lines):
        if t_local >= delay:
            ly = ty0 + 62 + idx * 47
            lines = wrap_lines(draw, text, F_MONO_S, (tx1 - tx0) - 44)
            for li, l in enumerate(lines):
                draw.text((tx0 + 22, ly + li * 22), l, fill=col, font=F_MONO_S)

    # Big timing callout badge inside terminal bottom
    if t_local > 4.8:
        draw_rr(draw, [tx0 + 24, ty1 - 76, tx1 - 24, ty1 - 20], fill=(12, 46, 38), border=C_EMERALD, border_w=2, radius=10)
        draw.text(((tx0 + tx1) // 2, ty1 - 48), "6 Tables  |  41 Columns  |  4 Files  |  0.194s",
                  fill=C_EMERALD_LT, font=F_BODY_B, anchor="mm")

    # Right: Authentic openpyxl Excel Workbook Preview
    ex0, ey0, ex1, ey1 = 820, 225, WIDTH - 90, 915
    draw_rr(draw, [ex0, ey0, ex1, ey1], fill=(248, 250, 252), border=C_TEAL_HDR, border_w=3, radius=14)

    # Excel title chrome
    draw_rr(draw, [ex0, ey0, ex1, ey0 + 48], fill=C_TEAL_HDR, radius=14)
    draw.rectangle([ex0, ey0 + 30, ex1, ey0 + 48], fill=C_TEAL_HDR)
    draw.text((ex0 + 24, ey0 + 24), "TollOps_Core_Schema_Reference.xlsx  —  openpyxl Formatted Output",
              fill=C_WHITE, font=F_SMALL_B, anchor="lm")

    # Toggle view halfway through scene between Sheet 1 (Schema) and Sheet 2 (Table Summary)
    show_summary = t_local >= (dur * 0.62)

    # Grid frame
    gx0, gy0, gx1 = ex0 + 18, ey0 + 64, ex1 - 18
    if not show_summary:
        # Sheet 1: Schema (Columns: Table Name | Column Name | Data Type | Purpose | PK)
        cols_w = [195, 220, 110, 415, 42]
        hdrs = ["Table Name", "Column Name", "Data Type", "Purpose / Description", "PK"]
        cx = gx0
        for h, w in zip(hdrs, cols_w):
            draw.rectangle([cx, gy0, cx + w, gy0 + 40], fill=C_TEAL_HDR, outline=(180, 195, 210))
            draw.text((cx + w // 2, gy0 + 20), h, fill=C_WHITE, font=F_TINY, anchor="mm")
            cx += w

        xls_rows = [
            ("VEHICLES", "VEHICLE_ID", "INTEGER", "Primary key — uniquely identifies each vehicle record.", "PK", True),
            ("", "VRN", "VARCHAR", "Vehicle Registration Number.", "", False),
            ("", "RFID", "VARCHAR", "RFID transponder tag identifier.", "", False),
            ("", "AXLE", "SMALLINT", "Number of vehicle axles.", "", False),
            ("", "IS_BLACKLISTED_FLG", "CHAR", "Boolean flag indicating whether blacklisted applies.", "", False),
            ("", "WALLET_BAL", "DECIMAL", "Prepaid wallet balance amount.", "", False),
            ("", "CRTD_BY", "VARCHAR", "Username or user ID of person who created record.", "", False),
            ("TOLL_TRANSACTIONS", "TXN_ID", "INTEGER", "Primary key — uniquely identifies each toll transaction.", "PK", True),
            ("", "VEHICLE_ID", "INTEGER", "FK referencing Vehicle (VEHICLES.VEHICLE_ID).", "", False),
            ("", "TOLL_AMT", "DECIMAL", "Toll fee amount collected.", "", False),
            ("", "ENTRY_TIME", "DATETIME", "Vehicle entry timestamp.", "", False),
            ("", "ANPR", "VARCHAR", "Automatic Number Plate Recognition result.", "", False),
        ]
        row_h = 42
        for ri, (tname, cname, dtype, purp, pk_txt, is_pk) in enumerate(xls_rows):
            ry = gy0 + 40 + ri * row_h
            bg = C_XLS_PK if is_pk else (C_XLS_STRIPE1 if ri % 2 == 0 else C_XLS_STRIPE2)
            scan_row = int((t_local * 2.5) % len(xls_rows))
            vals = [tname, cname, dtype, purp, "Y" if is_pk else ""]
            cx = gx0
            for ci, (val, w) in enumerate(zip(vals, cols_w)):
                if ci == 0:
                    # Vertically merged table name block without internal horizontal dividers
                    draw.rectangle([cx, ry, cx + w, ry + row_h], fill=(217, 234, 243))
                    draw.line([(cx, ry), (cx, ry + row_h)], fill=(187, 187, 187), width=1)
                    draw.line([(cx + w, ry), (cx + w, ry + row_h)], fill=(187, 187, 187), width=1)
                    if tname:
                        draw.line([(cx, ry), (cx + w, ry)], fill=(187, 187, 187), width=1)
                        draw.text((cx + 8, ry + 11), tname, fill=C_TEAL_HDR, font=F_TINY)
                    if ri == len(xls_rows) - 1:
                        draw.line([(cx, ry + row_h), (cx + w, ry + row_h)], fill=(187, 187, 187), width=1)
                else:
                    draw.rectangle([cx, ry, cx + w, ry + row_h], fill=bg, outline=(187, 187, 187))
                    if ci == 4 and is_pk:
                        draw_check_badge(draw, cx + w // 2, ry + row_h // 2, 10, C_TEAL_HDR, C_WHITE)
                    else:
                        txt_col = C_DARK_TEXT if ci != 2 else (68, 68, 68)
                        draw.text((cx + 8, ry + row_h // 2), val[:46], fill=txt_col, font=F_TINY, anchor="lm")
                cx += w
            if ri == scan_row:
                draw.rectangle([gx0, ry, gx0 + sum(cols_w), ry + row_h], outline=C_EMERALD, width=2)
    else:
        # Sheet 2: Table Summary
        cols_w = [44, 225, 95, 78, 540]
        hdrs = ["#", "Table Name", "Columns", "Has PK", "Purpose"]
        cx = gx0
        for h, w in zip(hdrs, cols_w):
            draw.rectangle([cx, gy0, cx + w, gy0 + 44], fill=C_TEAL_HDR, outline=(180, 195, 210))
            draw.text((cx + w // 2, gy0 + 22), h, fill=C_WHITE, font=F_TINY, anchor="mm")
            cx += w

        sum_rows = [
            ("1", "AUDIT_LOG", "7", "Yes", "Audit trail & change history recording insert/update/delete ops."),
            ("2", "LANE_CONFIG", "5", "Yes", "Application configuration & settings store for toll lanes."),
            ("3", "PLAZA_MASTER", "5", "Yes", "Reference lookup catalog defining standardised plaza codes & types."),
            ("4", "TOLL_TRANSACTIONS", "10", "Yes", "Transactional event table recording individual toll collection events."),
            ("5", "VEHICLES", "10", "Yes", "Core master store maintaining authoritative vehicle profiles."),
            ("6", "VEH_STATUS_TYPE", "4", "Yes", "Reference lookup catalog defining standardised vehicle status codes."),
        ]
        row_h = 74
        for ri, row_vals in enumerate(sum_rows):
            ry = gy0 + 44 + ri * row_h
            bg = C_XLS_STRIPE1 if ri % 2 == 0 else C_XLS_STRIPE2
            cx = gx0
            for ci, (val, w) in enumerate(zip(row_vals, cols_w)):
                draw.rectangle([cx, ry, cx + w, ry + row_h], fill=bg, outline=(187, 187, 187))
                if ci in (0, 2, 3):
                    draw.text((cx + w // 2, ry + row_h // 2), val, fill=C_DARK_TEXT, font=F_SMALL, anchor="mm")
                elif ci == 1:
                    draw.text((cx + 10, ry + row_h // 2), val, fill=C_TEAL_HDR, font=F_TINY, anchor="lm")
                else:
                    lines = wrap_lines(draw, val, F_TINY, w - 20)
                    for li, l in enumerate(lines[:2]):
                        draw.text((cx + 10, ry + 16 + li * 24), l, fill=C_DARK_TEXT, font=F_TINY)
                cx += w

    # Bottom Excel Sheet Tabs
    tab_y0, tab_y1 = ey1 - 48, ey1 - 12
    draw_rr(draw, [ex0 + 20, tab_y0, ex0 + 160, tab_y1],
            fill=C_WHITE if not show_summary else (203, 213, 225),
            border=C_TEAL_HDR if not show_summary else (148, 163, 184), border_w=2, radius=6)
    draw.text((ex0 + 90, (tab_y0 + tab_y1) // 2), "Schema",
              fill=C_TEAL_HDR if not show_summary else (71, 85, 105), font=F_TINY, anchor="mm")

    draw_rr(draw, [ex0 + 172, tab_y0, ex0 + 352, tab_y1],
            fill=C_WHITE if show_summary else (203, 213, 225),
            border=C_TEAL_HDR if show_summary else (148, 163, 184), border_w=2, radius=6)
    draw.text((ex0 + 262, (tab_y0 + tab_y1) // 2), "Table Summary",
              fill=C_TEAL_HDR if show_summary else (71, 85, 105), font=F_TINY, anchor="mm")

    draw.text((ex1 - 24, (tab_y0 + tab_y1) // 2), "Freeze Panes + Color Legend Included",
              fill=(71, 85, 105), font=F_TINY, anchor="rm")


def render_scene_5(draw, t_local, dur):
    """Scene 6: Interactive HTML ER Visualizer (.html) + Mermaid/Markdown (.md/.mmd)"""
    draw_header_bar(draw, 5, len(SCENES), "LIVE RESULT #2 & #3 • HTML ER + MERMAID", C_SKY_LT,
                    "Visual ER App & Ready-to-Push Markdown Docs",
                    "Generated automatically into exports/TollOps_Core_export_<timestamp>/", t_local)

    # Left: Interactive HTML ER Visualizer Replica
    hx0, hy0, hx1, hy1 = 90, 225, 1135, 915
    draw_rr(draw, [hx0, hy0, hx1, hy1], fill=(248, 250, 252), border=C_SKY, border_w=3, radius=14)
    # Browser Top Header
    draw_rr(draw, [hx0 + 16, hy0 + 14, hx1 - 16, hy0 + 104], fill=(255, 255, 255), border=(226, 232, 240), border_w=1, radius=10)
    draw.ellipse([hx0 + 32, hy0 + 28, hx0 + 44, hy0 + 40], fill=C_EMERALD)
    draw.text((hx0 + 54, hy0 + 23), "TollOps_Core - ER Visualizer", fill=C_DARK_TEXT, font=F_BODY_B)
    # Search input mockup
    draw_rr(draw, [hx1 - 285, hy0 + 20, hx1 - 30, hy0 + 50], fill=(241, 245, 249), border=(203, 213, 225), border_w=1, radius=6)
    draw.text((hx1 - 270, hy0 + 35), "Search tables or columns...", fill=(100, 116, 139), font=F_TINY, anchor="lm")

    # Domain Filter Pills
    pills = [("All Tables", True), ("Infra", False), ("Transactions", False), ("Alerts & Logs", False), ("Core", False)]
    px = hx0 + 28
    for ptxt, is_act in pills:
        pw = int(draw.textlength(ptxt, font=F_TINY)) + 24
        draw_rr(draw, [px, hy0 + 62, px + pw, hy0 + 92],
                fill=C_TEAL_HDR if is_act else (241, 245, 249), radius=14)
        draw.text((px + pw // 2, hy0 + 77), ptxt, fill=C_WHITE if is_act else (51, 65, 85), font=F_TINY, anchor="mm")
        px += pw + 10

    # Left sub-grid: 6 Entity Cards
    cards = [
        ("VEHICLES", "Core", "10 cols", "In:1 Out:1"),
        ("TOLL_TRANSACTIONS", "Transactions", "10 cols", "Out:3"),
        ("PLAZA_MASTER", "Infra", "5 cols", "In:2"),
        ("LANE_CONFIG", "Infra", "5 cols", "In:1 Out:1"),
        ("VEH_STATUS_TYPE", "Alerts", "4 cols", "In:1"),
        ("AUDIT_LOG", "Alerts", "7 cols", "Standalone"),
    ]
    sel_idx = 1  # TOLL_TRANSACTIONS highlighted
    for ci, (cname, clus, ccnt, crel) in enumerate(cards):
        col_i = ci % 2
        row_i = ci // 2
        cx0 = hx0 + 22 + col_i * 310
        cy0 = hy0 + 124 + row_i * 175
        cw, ch = 292, 155
        is_sel = (ci == sel_idx)
        draw_rr(draw, [cx0, cy0, cx0 + cw, cy0 + ch],
                fill=(240, 249, 255) if is_sel else (255, 255, 255),
                border=C_TEAL_HDR if is_sel else (203, 213, 225),
                border_w=3 if is_sel else 1, radius=10)
        draw.text((cx0 + 14, cy0 + 14), cname, fill=C_DARK_TEXT, font=F_TINY)
        draw_rr(draw, [cx0 + 14, cy0 + 44, cx0 + 115, cy0 + 68], fill=(219, 234, 254), radius=10)
        draw.text((cx0 + 64, cy0 + 56), clus, fill=(30, 64, 175), font=F_TINY, anchor="mm")
        draw.text((cx0 + 14, cy0 + 92), ccnt, fill=(71, 85, 105), font=F_TINY)
        draw.text((cx0 + 14, cy0 + 118), crel, fill=C_EMERALD if "Out" in crel or "In" in crel else (100, 116, 139), font=F_TINY)

    # Right sub-panel inside browser: Entity Inspector Drawer
    dx0, dy0, dx1, dy1 = hx0 + 650, hy0 + 124, hx1 - 18, hy1 - 18
    draw_rr(draw, [dx0, dy0, dx1, dy1], fill=(255, 255, 255), border=(203, 213, 225), border_w=2, radius=10)
    draw.text((dx0 + 16, dy0 + 16), "ENTITY INSPECTOR", fill=C_TEAL_HDR, font=F_TINY)
    draw.text((dx0 + 16, dy0 + 42), "TOLL_TRANSACTIONS", fill=C_DARK_TEXT, font=F_BODY_B)
    draw_rr(draw, [dx0 + 14, dy0 + 84, dx1 - 14, dy0 + 186], fill=(248, 250, 252), border=(226, 232, 240), border_w=1, radius=8)
    draw.text((dx0 + 24, dy0 + 94), "Foreign Key Connections:", fill=C_DARK_TEXT, font=F_TINY)
    draw.text((dx0 + 24, dy0 + 118), "-> VEHICLES.VEHICLE_ID", fill=(3, 105, 161), font=F_TINY)
    draw.text((dx0 + 24, dy0 + 140), "-> PLAZA_MASTER.PLAZA_ID", fill=(3, 105, 161), font=F_TINY)
    draw.text((dx0 + 24, dy0 + 162), "-> LANE_CONFIG.LANE_ID", fill=(3, 105, 161), font=F_TINY)

    # Inspector Columns
    insp_cols = [
        ("PK", "TXN_ID", "INTEGER", C_XLS_PK),
        ("FK", "VEHICLE_ID", "INTEGER", (224, 242, 254)),
        ("FK", "PLAZA_ID", "INTEGER", (224, 242, 254)),
        ("FK", "LANE_ID", "INTEGER", (224, 242, 254)),
        ("--", "TOLL_AMT", "DECIMAL", (255, 255, 255)),
        ("--", "ANPR", "VARCHAR", (255, 255, 255)),
        ("--", "EXEMPTION_FLG", "CHAR", (255, 255, 255)),
    ]
    for ii, (ktag, cname, dt, kbg) in enumerate(insp_cols):
        iy = dy0 + 206 + ii * 46
        draw.rectangle([dx0 + 14, iy, dx1 - 14, iy + 40], fill=kbg, outline=(226, 232, 240))
        draw.text((dx0 + 24, iy + 20), ktag, fill=C_TEAL_HDR, font=F_TINY, anchor="lm")
        draw.text((dx0 + 68, iy + 20), cname, fill=C_DARK_TEXT, font=F_TINY, anchor="lm")
        draw.text((dx1 - 24, iy + 20), dt, fill=(100, 116, 139), font=F_TINY, anchor="rm")

    # Right: Markdown + Mermaid ER Diagram Showcase
    mx0, my0, mx1, my1 = 1165, 225, WIDTH - 90, 915
    draw_rr(draw, [mx0, my0, mx1, my1], fill=C_PANEL, border=C_PURPLE, border_w=2, radius=14)
    draw_rr(draw, [mx0 + 20, my0 + 20, mx0 + 340, my0 + 56], fill=(168, 85, 247, 40), border=C_PURPLE, border_w=1, radius=8)
    draw.text((mx0 + 180, my0 + 38), "MARKDOWN & MERMAID (.MD / .MMD)", fill=C_PURPLE_LT, font=F_TINY, anchor="mm")

    mmd_code = [
        "erDiagram",
        '  PLAZA_MASTER ||--o{ LANE_CONFIG : "references"',
        '  VEHICLES ||--o{ TOLL_TRANSACTIONS : "references"',
        '  PLAZA_MASTER ||--o{ TOLL_TRANSACTIONS : "references"',
        '  LANE_CONFIG ||--o{ TOLL_TRANSACTIONS : "references"',
        '  VEH_STATUS_TYPE ||--o{ VEHICLES : "references"',
        "",
        "  TOLL_TRANSACTIONS {",
        "    integer TXN_ID PK",
        "    integer VEHICLE_ID FK",
        "    decimal TOLL_AMT",
        "    varchar ANPR",
        "  }",
    ]
    draw_rr(draw, [mx0 + 20, my0 + 72, mx1 - 20, my0 + 382], fill=(10, 14, 24), border=C_BORDER, border_w=1, radius=10)
    for mi, line in enumerate(mmd_code):
        col = C_PURPLE_LT if mi == 0 else (C_EMERALD_LT if "references" in line else C_SLATE)
        draw.text((mx0 + 36, my0 + 86 + mi * 22), line, fill=col, font=F_MONO_S)

    # Bottom-right Mini ER Node Graph visualization of the actual relationships
    draw.text((mx0 + 24, my0 + 402), "Sanitized ER Diagram Graph (GitHub / Notion Ready)", fill=C_AMBER_LT, font=F_SMALL_B)
    nodes = [
        ("VEH_STATUS_TYPE", mx0 + 35, my0 + 452, 190, 44, C_AMBER),
        ("VEHICLES", mx0 + 35, my0 + 542, 190, 46, C_EMERALD),
        ("PLAZA_MASTER", mx0 + 420, my0 + 452, 210, 44, C_SKY),
        ("LANE_CONFIG", mx0 + 420, my0 + 542, 210, 46, C_SKY),
        ("TOLL_TRANSACTIONS", mx0 + 200, my0 + 624, 270, 48, C_PURPLE),
    ]
    # Orthogonal/clean relationship lines
    draw.line([(mx0 + 130, my0 + 496), (mx0 + 130, my0 + 542)], fill=C_AMBER_LT, width=2)      # VEH_STATUS -> VEHICLES
    draw.line([(mx0 + 525, my0 + 496), (mx0 + 525, my0 + 542)], fill=C_SKY_LT, width=2)        # PLAZA -> LANE
    draw.line([(mx0 + 130, my0 + 588), (mx0 + 130, my0 + 648), (mx0 + 200, my0 + 648)], fill=C_EMERALD_LT, width=2)  # VEHICLES -> TXN
    draw.line([(mx0 + 525, my0 + 588), (mx0 + 525, my0 + 648), (mx0 + 470, my0 + 648)], fill=C_SKY_LT, width=2)      # LANE -> TXN
    draw.line([(mx0 + 420, my0 + 474), (mx0 + 335, my0 + 474), (mx0 + 335, my0 + 624)], fill=C_PURPLE_LT, width=2)   # PLAZA -> TXN

    for ntxt, nx, ny, nw, nh, ncol in nodes:
        draw_rr(draw, [nx, ny, nx + nw, ny + nh], fill=C_PANEL_ALT, border=ncol, border_w=2, radius=8)
        draw.text((nx + nw // 2, ny + nh // 2), ntxt, fill=C_WHITE, font=F_TINY, anchor="mm")


def render_scene_6(draw, t_local, dur):
    """Scene 7: Key Engineering Takeaways (What I Learned) & Call to Action"""
    draw_header_bar(draw, 6, len(SCENES), "WHAT I LEARNED & TRY IT OUT", C_AMBER_LT,
                    "Engineering Lessons & Architecture Takeaways",
                    "Every problem solved while building the Universal DB Schema Documentation Suite", t_local)

    lessons = [
        ("Morphological Tokenizing", "Splits camelCase, snake_case & compressed Oracle fields, plus _singularise() fixes.", C_EMERALD),
        ("Multi-Dialect Normalization", "Strips SQL Server [brackets] & COLLATE, Oracle NUMBER, Postgres TIMESTAMPTZ.", C_SKY),
        ("SQLAlchemy + ODBC Reflection", "Dynamic PK/FK graphs via inspect() + pyodbc.drivers() Windows Auth support.", C_INDIGO),
        ("openpyxl Corporate Styling", "Merged table cells, frozen headers, #FFF3CD PK rows, & Table Summary sheet.", C_AMBER),
        ("Zero-Dependency Web & ER", "Self-contained Tailwind ER app + sanitized Mermaid syntax for GitHub wikis.", C_PURPLE),
        ("Zero-Friction First Run", "importlib + pip bootstrap exports all 4 files to a timestamped folder.", C_ROSE),
    ]

    cw, ch = 550, 170
    gap_x, gap_y = 45, 24
    start_x, start_y = 90, 230

    for i, (title, desc, col) in enumerate(lessons):
        if t_local > i * 0.25:
            ci = i % 3
            ri = i // 3
            x0 = start_x + ci * (cw + gap_x)
            y0 = start_y + ri * (ch + gap_y)
            draw_rr(draw, [x0, y0, x0 + cw, y0 + ch], fill=C_PANEL, border=col, border_w=2, radius=14)
            draw_check_badge(draw, x0 + 36, y0 + 40, 14, col)
            draw.text((x0 + 62, y0 + 25), title, fill=C_WHITE, font=F_BODY_B)
            lines = wrap_lines(draw, desc, F_SMALL, cw - 52)
            for li, l in enumerate(lines[:3]):
                draw.text((x0 + 26, y0 + 74 + li * 28), l, fill=C_SLATE, font=F_SMALL)

    # Bottom Call-to-Action Card
    cx0, cy0, cx1, cy1 = 90, 635, WIDTH - 90, 910
    pulse = 1.0 + math.sin(t_local * 4.5) * 0.015
    draw_rr(draw, [cx0, cy0, cx1, cy1], fill=(12, 34, 42), border=C_EMERALD, border_w=3, radius=18)
    draw.text((cx0 + 44, cy0 + 34), "READY FOR ANY DATABASE  •  NO API KEY REQUIRED", fill=C_EMERALD_LT, font=F_TAG)
    draw.text((cx0 + 44, cy0 + 70), "Database Schema Documentation Suite", fill=C_WHITE, font=F_HEAD)

    draw_rr(draw, [cx0 + 44, cy0 + 130, cx0 + 1090, cy0 + 188], fill=(10, 14, 24), border=C_SKY, border_w=1, radius=10)
    draw.text((cx0 + 64, cy0 + 159), "python generate_schema_excel.py   # or double-click run.bat on Windows",
              fill=C_SKY_LT, font=F_MONO_B, anchor="lm")

    # Right CTA pill
    btn_w = int(510 * pulse)
    bx0 = cx1 - btn_w - 44
    by0 = cy0 + 82
    draw_rr(draw, [bx0, by0, bx0 + btn_w, by0 + 106], fill=C_EMERALD, radius=14)
    draw.text((bx0 + btn_w // 2, by0 + 34), "Link in the First Comment!", fill=C_DARK_TEXT, font=F_HEAD, anchor="mm")
    draw.text((bx0 + btn_w // 2, by0 + 76), "Comment your DB stack or DM for details", fill=(6, 40, 30), font=F_SMALL_B, anchor="mm")


RENDERERS = [
    render_scene_0,
    render_scene_1,
    render_scene_2,
    render_scene_3,
    render_scene_4,
    render_scene_5,
    render_scene_6,
]


# ── AUDIO ENGINE (WinRT Speech Synthesis + Ducked Ambient Synth Soundtrack) ────
def synthesize_narration_wavs(tmp_dir: str) -> list:
    """
    Uses Windows WinRT SpeechSynthesizer (Microsoft Mark en-US) to generate clean WAV files
    for each scene, with fallback to System.Speech if needed.
    Returns list of tuples: (wav_path, float_samples_44k)
    """
    ps_script_path = os.path.join(tmp_dir, "_narrate_all.ps1")
    wav_paths = [os.path.join(tmp_dir, f"_scene_narr_{i}.wav") for i in range(len(SCENES))]

    lines = [
        'Add-Type -AssemblyName System.Runtime.WindowsRuntime',
        '[Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType=WindowsRuntime] | Out-Null',
        '[Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType=WindowsRuntime] | Out-Null',
        "$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]",
        'function AwaitOp($op, $resultType) { $t = $asTaskGeneric.MakeGenericMethod($resultType).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; return $t.Result }',
        '$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer',
        "$v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -like '*Mark*' } | Select-Object -First 1",
        'if (-not $v) { $v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Select-Object -First 1 }',
        '$synth.Voice = $v',
        '$synth.Options.SpeakingRate = 1.06',
    ]

    for i, sc in enumerate(SCENES):
        safe_txt = sc["narration"].replace("'", "''")
        lines.append(f"$st = AwaitOp ($synth.SynthesizeTextToStreamAsync('{safe_txt}')) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])")
        lines.append('$sz = [uint32]$st.Size')
        lines.append('$rd = New-Object Windows.Storage.Streams.DataReader($st.GetInputStreamAt(0))')
        lines.append('AwaitOp ($rd.LoadAsync($sz)) ([uint32]) | Out-Null')
        lines.append('$b = New-Object byte[] $sz')
        lines.append('$rd.ReadBytes($b)')
        lines.append(f"[System.IO.File]::WriteAllBytes('{wav_paths[i]}', $b)")
        lines.append(f'Write-Output "Scene {i+1}: $($b.Length) bytes"')

    lines.append('$synth.Dispose()')

    with open(ps_script_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    subprocess.run(
        ["powershell", "-ExecutionPolicy", "Bypass", "-File", ps_script_path],
        check=True
    )

    results = []
    for wpath in wav_paths:
        with wave.open(wpath, "rb") as wf:
            src_sr = wf.getframerate()
            n_frames = wf.getnframes()
            raw = wf.readframes(n_frames)
            pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            if wf.getnchannels() > 1:
                pcm = pcm.reshape(-1, wf.getnchannels()).mean(axis=1)

        # Resample cleanly from src_sr (16kHz) -> SAMPLE_RATE (44.1kHz)
        if src_sr != SAMPLE_RATE:
            new_len = int(len(pcm) * SAMPLE_RATE / src_sr)
            pcm = np.interp(
                np.linspace(0, len(pcm) - 1, new_len, dtype=np.float32),
                np.arange(len(pcm), dtype=np.float32),
                pcm
            ).astype(np.float32)

        # Trim leading/trailing silence > 0.08s
        thresh = 0.008
        active = np.where(np.abs(pcm) > thresh)[0]
        if len(active) > 0:
            i0 = max(0, active[0] - int(0.05 * SAMPLE_RATE))
            i1 = min(len(pcm), active[-1] + int(0.12 * SAMPLE_RATE))
            pcm = pcm[i0:i1]

        # Normalize peak cleanly to ~0.82
        peak = np.max(np.abs(pcm))
        if peak > 0:
            pcm = (pcm / peak) * 0.82
        results.append(pcm)

    try:
        os.remove(ps_script_path)
    except Exception:
        pass
    for wp in wav_paths:
        try:
            os.remove(wp)
        except Exception:
            pass

    return results


def build_mixed_audio(scene_speeches: list, scene_durations: list, scene_starts: list) -> np.ndarray:
    """
    Combines warm ambient electronic background track + ducked voiceover + subtle transition chimes.
    """
    total_sec = sum(scene_durations)
    total_samples = int(round(total_sec * SAMPLE_RATE))
    t = np.linspace(0.0, total_sec, total_samples, endpoint=False, dtype=np.float32)

    # 1. Voiceover track + speech activity envelope for clean music ducking
    voice = np.zeros(total_samples, dtype=np.float32)
    duck_env = np.ones(total_samples, dtype=np.float32) * 0.28  # Base music volume between phrases

    for idx, (sp, st_sec, dur_sec) in enumerate(zip(scene_speeches, scene_starts, scene_durations)):
        # Start voice 0.35s into the scene so visuals settle cleanly
        v_start = int((st_sec + 0.35) * SAMPLE_RATE)
        v_end = min(total_samples, v_start + len(sp))
        copy_len = v_end - v_start
        if copy_len > 0:
            voice[v_start:v_end] += sp[:copy_len]
            # Smooth ramp duck down to 0.095 under narration
            ramp = int(0.25 * SAMPLE_RATE)
            d0 = max(0, v_start - ramp)
            d1 = min(total_samples, v_end + ramp)
            duck_env[v_start:v_end] = 0.095
            if v_start - d0 > 1:
                duck_env[d0:v_start] = np.linspace(0.28, 0.095, v_start - d0)
            if d1 - v_end > 1:
                duck_env[v_end:d1] = np.linspace(0.095, 0.28, d1 - v_end)

    # 2. Warm Ambient Corporate-Tech Music Bed (Fmaj9 - Cmaj7 - Dm7 - Bbmaj7, 100 BPM)
    music = np.zeros(total_samples, dtype=np.float32)
    chord_freqs = [
        (174.61, 220.00, 261.63, 329.63),  # Fmaj7
        (130.81, 164.81, 196.00, 246.94),  # Cmaj7
        (146.83, 174.61, 220.00, 261.63),  # Dm7
        (116.54, 146.83, 174.61, 220.00),  # Bbmaj7
    ]
    bar_sec = 2.4
    n_bars = int(math.ceil(total_sec / bar_sec))
    for b in range(n_bars):
        b0 = int(b * bar_sec * SAMPLE_RATE)
        b1 = min(total_samples, int((b + 1) * bar_sec * SAMPLE_RATE))
        blen = b1 - b0
        if blen <= 0:
            continue
        bt = np.linspace(0, blen / SAMPLE_RATE, blen, endpoint=False, dtype=np.float32)
        env = np.sin(np.pi * bt / (blen / SAMPLE_RATE)) ** 0.55
        freqs = chord_freqs[b % len(chord_freqs)]
        pad = np.zeros(blen, dtype=np.float32)
        for f in freqs:
            pad += np.sin(2 * np.pi * f * bt) * 0.16
            pad += np.sin(2 * np.pi * (f * 0.5) * bt) * 0.08
        music[b0:b1] += pad * env

    # Soft muted pulse beat every 0.6s
    beat_sec = 0.6
    for bi in range(int(total_sec / beat_sec)):
        k0 = int(bi * beat_sec * SAMPLE_RATE)
        kd = int(0.14 * SAMPLE_RATE)
        if k0 + kd < total_samples:
            kt = np.linspace(0, 0.14, kd, endpoint=False, dtype=np.float32)
            pulse = np.sin(2 * np.pi * (95 * np.exp(-kt * 18) + 45) * kt) * np.exp(-kt * 20) * 0.22
            music[k0:k0 + kd] += pulse

    # Gentle scene transition chimes
    for st in scene_starts[1:]:
        c0 = int(max(0, (st - 0.08)) * SAMPLE_RATE)
        cd = int(0.45 * SAMPLE_RATE)
        if c0 + cd < total_samples:
            ct = np.linspace(0, 0.45, cd, endpoint=False, dtype=np.float32)
            chime = (np.sin(2 * np.pi * 659.25 * ct) * 0.10 + np.sin(2 * np.pi * 987.77 * ct) * 0.06) * np.exp(-ct * 8)
            music[c0:c0 + cd] += chime

    # Duck music cleanly underneath narration
    mixed = voice + (music * duck_env)

    # Fade out gently last 0.6s
    fade_n = int(0.6 * SAMPLE_RATE)
    if fade_n < total_samples:
        mixed[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

    max_v = np.max(np.abs(mixed))
    if max_v > 0:
        mixed = (mixed / max_v) * 0.90

    return (mixed * 32767.0).astype(np.int16)


def main():
    parser = argparse.ArgumentParser(description="Generate Full HD LinkedIn Explainer Video")
    parser.add_argument("--preview-only", action="store_true", help="Render 1 sample PNG per scene into scratch instead of full MP4")
    args = parser.parse_args()

    out_dir = os.path.dirname(os.path.abspath(__file__))
    scratch_dir = r"C:\Users\Amar Pratap Singh\.gemini\antigravity\brain\d1e26604-00f3-4bde-b93c-0dbeb134b3a9\scratch"
    os.makedirs(scratch_dir, exist_ok=True)

    print("=" * 74)
    print("  GENERATING FULL HD 1080p LINKEDIN EXPLAINER & RESULTS VIDEO")
    print("=" * 74)

    # 1. Synthesize narration per scene to determine exact synchronized timing
    print("\n[1/4] Synthesizing studio voiceover (WinRT Microsoft Mark)...")
    speeches = synthesize_narration_wavs(scratch_dir)
    scene_durations = []
    for i, sp in enumerate(speeches):
        sp_sec = len(sp) / SAMPLE_RATE
        # 0.35s entry pause + speech + 0.75s exit pause, snapped cleanly to FPS
        raw_d = sp_sec + 1.10
        snapped_frames = max(int(5.5 * FPS), int(math.ceil(raw_d * FPS)))
        dur = snapped_frames / FPS
        scene_durations.append(dur)
        print(f"      Scene {i+1} ({SCENES[i]['title']:28s}): speech={sp_sec:.2f}s -> slot={dur:.2f}s ({snapped_frames} frames)")

    scene_starts = []
    acc = 0.0
    for d in scene_durations:
        scene_starts.append(acc)
        acc += d
    total_sec = acc
    total_frames = sum(int(round(d * FPS)) for d in scene_durations)
    print(f"      -> Total Video Duration: {total_sec:.2f}s ({total_frames} frames @ {FPS}fps)")

    if args.preview_only:
        print("\n[Preview Mode] Exporting midpoint keyframes for visual check...")
        for si, (st, d) in enumerate(zip(scene_starts, scene_durations)):
            img = STATIC_BG.copy()
            draw = ImageDraw.Draw(img, "RGBA")
            RENDERERS[si](draw, d * 0.78, d)
            draw_subtitle_caption(draw, SCENES[si]["captions"], d * 0.5, d)
            out_png = os.path.join(scratch_dir, f"preview_scene_{si + 1}.png")
            img.convert("RGB").save(out_png)
            print(f"      Saved {out_png}")
        return

    # 2. Mix Voiceover + Ambient Music
    print("\n[2/4] Mixing narrated voiceover with ducked ambient soundtrack...")
    wav_path = os.path.join(scratch_dir, "_explainer_audio.wav")
    mixed_pcm = build_mixed_audio(speeches, scene_durations, scene_starts)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(mixed_pcm.tobytes())
    print(f"      -> Mixed WAV written ({len(mixed_pcm)/SAMPLE_RATE:.2f}s)")

    # 3. Render 1080p MP4 via FFmpeg (+faststart for LinkedIn)
    out_mp4 = os.path.join(out_dir, "db_schema_documentation_suite_explainer.mp4")
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"\n[3/4] Encoding {WIDTH}x{HEIGHT} @ {FPS}fps H.264/AAC MP4...")

    ffmpeg_cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        out_mp4,
    ]
    pipe = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    f_idx = 0
    for si, dur in enumerate(scene_durations):
        n_frames = int(round(dur * FPS))
        captions = SCENES[si]["captions"]
        renderer = RENDERERS[si]
        for lf in range(n_frames):
            t_local = lf / FPS
            t_global_norm = f_idx / max(1, total_frames)

            img = STATIC_BG.copy()
            draw = ImageDraw.Draw(img, "RGBA")
            renderer(draw, t_local, dur)
            draw_subtitle_caption(draw, captions, t_local, dur)

            # Bottom timeline progress bar
            bar_w = int(WIDTH * t_global_norm)
            draw.rectangle([(0, HEIGHT - 7), (bar_w, HEIGHT)], fill=C_EMERALD)

            pipe.stdin.write(img.convert("RGB").tobytes())
            f_idx += 1
            if f_idx % 90 == 0 or f_idx == total_frames:
                pct = int((f_idx / total_frames) * 100)
                print(f"      Rendering frame {f_idx}/{total_frames} ({pct}%)", end="\r", flush=True)

    pipe.stdin.close()
    pipe.wait()

    try:
        os.remove(wav_path)
    except Exception:
        pass

    size_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"\n\n[4/4] DONE! Saved: {out_mp4} ({size_mb:.2f} MB, {total_sec:.1f}s)")


if __name__ == "__main__":
    main()
