"""
Promo Ad Short Video Generator
==============================
Generates a broadcast-quality 18-second 720p motion-graphics promotional video
showcasing the Database Schema Documentation Suite.

Includes:
- Professional cyber/corporate UI styling (gradients, glowing cards, animated terminal, particle sparks)
- Synchronized electronic tech soundtrack (bass, synth pads, hi-hats, scene transition swooshes)
- Rendered to MP4 (H.264 / AAC) with universal compatibility.
"""

import os
import sys
import math
import struct
import wave
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

WIDTH = 1280
HEIGHT = 720
FPS = 30
DURATION_SEC = 18
TOTAL_FRAMES = DURATION_SEC * FPS

# Font paths
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_MONO = r"C:\Windows\Fonts\consolab.ttf"

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

font_title = get_font(FONT_BOLD, 46)
font_subtitle = get_font(FONT_REG, 24)
font_heading = get_font(FONT_BOLD, 34)
font_body = get_font(FONT_REG, 20)
font_body_bold = get_font(FONT_BOLD, 22)
font_mono = get_font(FONT_MONO, 21)
font_mono_small = get_font(FONT_MONO, 17)
font_tag = get_font(FONT_BOLD, 16)
font_badge = get_font(FONT_BOLD, 28)

def ease_in_out(t):
    return t * t * (3 - 2 * t)

def draw_gradient_background(draw, t_norm):
    # Deep navy to midnight tech gradient
    c1 = (10, 15, 29)
    c2 = (17, 27, 51)
    for y in range(0, HEIGHT, 4):
        ratio = y / HEIGHT
        r = int(c1[0] * (1 - ratio) + c2[0] * ratio)
        g = int(c1[1] * (1 - ratio) + c2[1] * ratio)
        b = int(c1[2] * (1 - ratio) + c2[2] * ratio)
        draw.rectangle([(0, y), (WIDTH, y + 4)], fill=(r, g, b))

    # Ambient moving glow orb in corner
    cx = int(WIDTH * 0.75 + math.sin(t_norm * math.pi * 2) * 80)
    cy = int(HEIGHT * 0.25 + math.cos(t_norm * math.pi * 2) * 60)
    for rad in range(260, 40, -30):
        alpha = int((1 - rad / 260) * 18)
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(30, 80, 180, alpha))

    # Subtle tech grid
    grid_spacing = 48
    offset_x = int((t_norm * 40) % grid_spacing)
    for x in range(offset_x, WIDTH, grid_spacing):
        draw.line([(x, 0), (x, HEIGHT)], fill=(255, 255, 255, 7), width=1)
    for y in range(0, HEIGHT, grid_spacing):
        draw.line([(0, y), (WIDTH, y)], fill=(255, 255, 255, 7), width=1)


def draw_rounded_rect(draw, bbox, fill, border=None, border_width=1, radius=12):
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=border, width=border_width)


def render_scene_1(img, draw, t_local, t_norm):
    """
    Scene 1 (0.0s - 3.5s): The Problem
    'Undocumented Databases? Missing Schemas?'
    """
    fade_in = min(1.0, t_local / 0.5)
    slide_y = int((1.0 - ease_in_out(fade_in)) * 40)

    # Top Tag
    draw_rounded_rect(draw, [WIDTH//2 - 130, 70 + slide_y, WIDTH//2 + 130, 105 + slide_y], 
                      fill=(220, 38, 38, 40), border=(239, 68, 68), radius=8)
    draw.text((WIDTH//2, 87 + slide_y), "TIRED OF MANUAL DB AUDITS?", fill=(252, 165, 165), font=font_tag, anchor="mm")

    # Main Heading
    draw.text((WIDTH//2, 155 + slide_y), "Undocumented Databases?", fill=(255, 255, 255), font=font_title, anchor="mm")
    draw.text((WIDTH//2, 210 + slide_y), "Zero Schemas? No ER Diagrams?", fill=(147, 197, 253), font=font_heading, anchor="mm")

    # Databases Floating Cards
    dbs = [
        ("Oracle DB", "1521", (234, 88, 12)),
        ("SQL Server", "1433", (14, 165, 233)),
        ("PostgreSQL", "5432", (59, 130, 246)),
        ("MySQL", "3306", (245, 158, 11)),
        ("MongoDB", "27017", (34, 197, 94)),
    ]

    card_w, card_h = 210, 150
    spacing = 24
    total_w = len(dbs) * card_w + (len(dbs) - 1) * spacing
    start_x = (WIDTH - total_w) // 2

    for i, (name, port, color) in enumerate(dbs):
        card_delay = 0.4 + i * 0.15
        if t_local > card_delay:
            c_fade = min(1.0, (t_local - card_delay) / 0.4)
            c_y = int(280 + (1.0 - ease_in_out(c_fade)) * 50) + int(math.sin(t_local * 3 + i) * 6)
            x0 = start_x + i * (card_w + spacing)
            y0 = c_y
            x1 = x0 + card_w
            y1 = y0 + card_h

            # Glow outline
            draw_rounded_rect(draw, [x0, y0, x1, y1], fill=(20, 30, 55), border=color, border_width=2, radius=14)
            # Port tag
            draw_rounded_rect(draw, [x1 - 65, y0 + 12, x1 - 12, y0 + 34], fill=(color[0], color[1], color[2], 50), radius=6)
            draw.text((x1 - 38, y0 + 23), f":{port}", fill=(255, 255, 255), font=font_mono_small, anchor="mm")
            # Icon symbol
            draw.text((x0 + 24, y0 + 35), "◈", fill=color, font=font_heading, anchor="mm")
            # Name
            draw.text((x0 + card_w//2, y0 + 75), name, fill=(255, 255, 255), font=font_body_bold, anchor="mm")
            # Subtitle
            draw.text((x0 + card_w//2, y0 + 115), "Missing Docs ⚠", fill=(248, 113, 113), font=font_tag, anchor="mm")

    # Bottom Banner
    if t_local > 1.8:
        b_fade = min(1.0, (t_local - 1.8) / 0.4)
        draw_rounded_rect(draw, [WIDTH//2 - 320, 520, WIDTH//2 + 320, 580], fill=(30, 41, 59), border=(71, 85, 105), radius=10)
        draw.text((WIDTH//2, 550), "Don't spend weeks writing database dictionaries by hand.", fill=(226, 232, 240), font=font_body, anchor="mm")


def render_scene_2(img, draw, t_local, t_norm):
    """
    Scene 2 (3.5s - 7.5s): Zero Setup & Instant Execution
    Shows the terminal & run.bat executing with live checkmarks.
    """
    fade_in = min(1.0, t_local / 0.5)
    slide_y = int((1.0 - ease_in_out(fade_in)) * 30)

    # Header
    draw_rounded_rect(draw, [WIDTH//2 - 140, 50 + slide_y, WIDTH//2 + 140, 85 + slide_y], 
                      fill=(16, 185, 129, 35), border=(52, 211, 153), radius=8)
    draw.text((WIDTH//2, 67 + slide_y), "ZERO-EFFORT AUTOMATION", fill=(110, 231, 183), font=font_tag, anchor="mm")

    draw.text((WIDTH//2, 125 + slide_y), "Just 1 Single Command", fill=(255, 255, 255), font=font_title, anchor="mm")
    draw.text((WIDTH//2, 175 + slide_y), "Or simply double-click run.bat — zero Python setup required!", fill=(203, 213, 225), font=font_body, anchor="mm")

    # Terminal Mockup Window
    term_w, term_h = 860, 360
    term_x = (WIDTH - term_w) // 2
    term_y = 220

    # Terminal shadow & border
    draw_rounded_rect(draw, [term_x, term_y, term_x + term_w, term_y + term_h], fill=(13, 17, 23), border=(56, 189, 248), border_width=2, radius=12)
    # Header bar
    draw_rounded_rect(draw, [term_x, term_y, term_x + term_w, term_y + 40], fill=(22, 27, 34), radius=12)
    draw.rectangle([term_x, term_y + 25, term_x + term_w, term_y + 40], fill=(22, 27, 34)) # square bottom of header
    draw.line([(term_x, term_y + 40), (term_x + term_w, term_y + 40)], fill=(48, 54, 61), width=1)

    # Mac/Win Traffic lights
    draw.ellipse([term_x + 16, term_y + 14, term_x + 28, term_y + 26], fill=(239, 68, 68))
    draw.ellipse([term_x + 36, term_y + 14, term_x + 48, term_y + 26], fill=(245, 158, 11))
    draw.ellipse([term_x + 56, term_y + 14, term_x + 68, term_y + 26], fill=(34, 197, 94))
    draw.text((term_x + term_w // 2, term_y + 20), "PowerShell / Command Prompt", fill=(148, 163, 184), font=font_tag, anchor="mm")

    # Command line typing
    full_cmd = "python generate_schema_excel.py"
    chars_to_show = int(min(len(full_cmd), max(0, (t_local - 0.4) * 22)))
    typed_cmd = full_cmd[:chars_to_show]
    cursor = "_" if (int(t_local * 4) % 2 == 0) else " "

    draw.text((term_x + 24, term_y + 65), f"C:\\workspace> {typed_cmd}{cursor if chars_to_show < len(full_cmd) else ''}", fill=(56, 189, 248), font=font_mono)

    # Step Checkmarks
    steps = [
        (1.2, "✓  Auto-Detecting missing packages & installing drivers... [OK]", (74, 222, 128)),
        (1.8, "✓  Connecting to instance: .\\SQLEXPRESS (Windows Auth)", (56, 189, 248)),
        (2.4, "✓  Universal Introspection: Extracted 34 Tables & Relations", (250, 204, 21)),
        (3.0, "✓  Inbuilt Semantic Engine: Deducing Table & Column Meanings", (192, 132, 252)),
        (3.5, "✓  All 4 deliverables exported into timestamped folder in 8.2s!", (52, 211, 153)),
    ]

    for delay, msg, color in steps:
        if t_local > delay:
            step_y = term_y + 115 + (steps.index((delay, msg, color))) * 42
            draw.text((term_x + 28, step_y), msg, fill=color, font=font_mono_small)

    # Windows Auth Highlight badge
    if t_local > 2.0:
        draw_rounded_rect(draw, [term_x + term_w - 240, term_y + 55, term_x + term_w - 20, term_y + 92], 
                          fill=(37, 99, 235, 60), border=(96, 165, 250), radius=8)
        draw.text((term_x + term_w - 130, term_y + 73), "Windows Auth Supported", fill=(191, 219, 254), font=font_tag, anchor="mm")


def render_scene_3(img, draw, t_local, t_norm):
    """
    Scene 3 (7.5s - 11.5s): AI & Semantic Intelligence
    Shows column names being transformed into intelligent descriptions.
    """
    fade_in = min(1.0, t_local / 0.5)
    slide_y = int((1.0 - ease_in_out(fade_in)) * 30)

    # Header
    draw_rounded_rect(draw, [WIDTH//2 - 160, 45 + slide_y, WIDTH//2 + 160, 80 + slide_y], 
                      fill=(147, 51, 234, 40), border=(168, 85, 247), radius=8)
    draw.text((WIDTH//2, 62 + slide_y), "BUILT-IN SEMANTIC LEARNER", fill=(216, 180, 254), font=font_tag, anchor="mm")

    draw.text((WIDTH//2, 120 + slide_y), "Zero Descriptions in DB? No Problem.", fill=(255, 255, 255), font=font_title, anchor="mm")
    draw.text((WIDTH//2, 168 + slide_y), "Auto-infers field purposes, acronyms, and constraints without hardcoding!", fill=(203, 213, 225), font=font_body, anchor="mm")

    # Table Mapping Demo Card
    card_w, card_h = 920, 400
    card_x = (WIDTH - card_w) // 2
    card_y = 210

    draw_rounded_rect(draw, [card_x, card_y, card_x + card_w, card_y + card_h], fill=(15, 23, 42), border=(99, 102, 241), border_width=2, radius=14)

    # Column Headers
    draw.line([(card_x, card_y + 55), (card_x + card_w, card_y + 55)], fill=(51, 65, 85), width=2)
    draw.text((card_x + 40, card_y + 28), "RAW COLUMN NAME", fill=(148, 163, 184), font=font_body_bold)
    draw.text((card_x + 310, card_y + 28), "TYPE", fill=(148, 163, 184), font=font_body_bold)
    draw.text((card_x + 470, card_y + 28), "AUTO-GENERATED BUSINESS MEANING", fill=(167, 139, 250), font=font_body_bold)

    rows = [
        ("CUST_TXN_ID", "VARCHAR(36)", "Unique transaction identifier (PK)", (244, 63, 94)),
        ("TOT_BILL_AMT", "DECIMAL(12,2)", "Gross transaction billing amount", (245, 158, 11)),
        ("AUTH_STATUS_CD", "CHAR(2)", "Payment authorization lifecycle status code", (59, 130, 246)),
        ("CRTD_TS_UTC", "DATETIME", "Record creation timestamp in UTC format", (16, 185, 129)),
        ("MERC_REF_FK", "INT", "Foreign key reference to MERCHANT table", (168, 85, 247)),
    ]

    for i, (col, ctype, desc, badge_color) in enumerate(rows):
        row_delay = 0.3 + i * 0.4
        row_y = card_y + 75 + i * 62
        draw.line([(card_x, row_y + 48), (card_x + card_w, row_y + 48)], fill=(30, 41, 59), width=1)

        # Raw column
        draw_rounded_rect(draw, [card_x + 35, row_y + 5, card_x + 280, row_y + 40], fill=(30, 41, 59), radius=6)
        draw.text((card_x + 50, row_y + 22), col, fill=(241, 245, 249), font=font_mono_small)

        # Type
        draw.text((card_x + 310, row_y + 22), ctype, fill=(100, 116, 139), font=font_mono_small)

        # Morph / Inference Animation
        if t_local > row_delay:
            reveal = min(1.0, (t_local - row_delay) / 0.35)
            # Arrow icon
            draw.text((card_x + 440, row_y + 22), "➔", fill=(129, 140, 248), font=font_body_bold)
            # Text with glow background
            draw_rounded_rect(draw, [card_x + 465, row_y + 4, card_x + card_w - 30, row_y + 40], 
                              fill=(badge_color[0], badge_color[1], badge_color[2], int(35 * reveal)), 
                              border=(badge_color[0], badge_color[1], badge_color[2]), border_width=1, radius=6)
            draw.text((card_x + 480, row_y + 22), desc, fill=(255, 255, 255), font=font_body_bold)


def render_scene_4(img, draw, t_local, t_norm):
    """
    Scene 4 (11.5s - 15.0s): 4 Deliverables in One Go!
    """
    fade_in = min(1.0, t_local / 0.5)
    slide_y = int((1.0 - ease_in_out(fade_in)) * 30)

    # Top Tag
    draw_rounded_rect(draw, [WIDTH//2 - 180, 40 + slide_y, WIDTH//2 + 180, 75 + slide_y], 
                      fill=(59, 130, 246, 40), border=(96, 165, 250), radius=8)
    draw.text((WIDTH//2, 57 + slide_y), "COMPLETE DOCUMENTATION SUITE", fill=(191, 219, 254), font=font_tag, anchor="mm")

    draw.text((WIDTH//2, 115 + slide_y), "4 Full Deliverables • Generated in 1 Go", fill=(255, 255, 255), font=font_title, anchor="mm")
    draw.text((WIDTH//2, 162 + slide_y), "Saved into a timestamped directory ready to share with your team", fill=(203, 213, 225), font=font_body, anchor="mm")

    # 4 Output Cards
    cards = [
        ("1. EXCEL WORKBOOK", ".xlsx", "Corporate styled sheets with formatted colors, filters & metadata", (34, 197, 94), "📊"),
        ("2. INTERACTIVE ER APP", ".html", "Standalone browser web app with table search & entity drawers", (14, 165, 233), "🌐"),
        ("3. ARCHITECTURE DOCS", ".md", "Complete Markdown wiki with Mermaid ER diagrams & FK matrix", (168, 85, 247), "📑"),
        ("4. STANDALONE MERMAID", ".mmd", "Ready for GitHub wikis, Notion, and Mermaid Live Editor", (245, 158, 11), "📐"),
    ]

    card_w, card_h = 270, 360
    spacing = 20
    total_w = 4 * card_w + 3 * spacing
    start_x = (WIDTH - total_w) // 2

    for i, (title, ext, desc, color, icon) in enumerate(cards):
        c_delay = 0.2 + i * 0.18
        if t_local > c_delay:
            c_fade = min(1.0, (t_local - c_delay) / 0.35)
            y_offset = int((1.0 - ease_in_out(c_fade)) * 40)
            x0 = start_x + i * (card_w + spacing)
            y0 = 210 + y_offset
            x1 = x0 + card_w
            y1 = y0 + card_h

            # Card Background
            draw_rounded_rect(draw, [x0, y0, x1, y1], fill=(17, 24, 39), border=color, border_width=2, radius=14)
            # Top Icon Banner
            draw_rounded_rect(draw, [x0 + 15, y0 + 18, x0 + 75, y0 + 78], fill=(color[0], color[1], color[2], 40), radius=10)
            draw.text((x0 + 45, y0 + 48), icon, fill=color, font=font_title, anchor="mm")

            # Ext Badge
            draw_rounded_rect(draw, [x1 - 85, y0 + 20, x1 - 18, y0 + 52], fill=color, radius=6)
            draw.text((x1 - 51, y0 + 36), ext, fill=(255, 255, 255), font=font_mono_small, anchor="mm")

            # Title
            draw.text((x0 + 20, y0 + 115), title, fill=(255, 255, 255), font=font_body_bold)
            # Separator
            draw.line([(x0 + 20, y0 + 150), (x1 - 20, y0 + 150)], fill=(55, 65, 81), width=1)
            # Description (wrapped)
            words = desc.split()
            lines = []
            curr = []
            for w in words:
                if len(" ".join(curr + [w])) > 20:
                    lines.append(" ".join(curr))
                    curr = [w]
                else:
                    curr.append(w)
            if curr:
                lines.append(" ".join(curr))

            for li, line in enumerate(lines):
                draw.text((x0 + 20, y0 + 175 + li * 26), line, fill=(209, 213, 219), font=font_body)

            # Ready Status
            draw_rounded_rect(draw, [x0 + 20, y1 - 55, x1 - 20, y1 - 20], fill=(30, 41, 59), border=(75, 85, 99), radius=6)
            draw.text((x0 + card_w//2, y1 - 37), "✓ EXPORT READY", fill=(52, 211, 153), font=font_tag, anchor="mm")


def render_scene_5(img, draw, t_local, t_norm):
    """
    Scene 5 (15.0s - 18.0s): Outro & Call to Action
    """
    fade_in = min(1.0, t_local / 0.5)
    slide_y = int((1.0 - ease_in_out(fade_in)) * 30)

    # Hero Center Card
    box_w, box_h = 880, 480
    box_x = (WIDTH - box_w) // 2
    box_y = (HEIGHT - box_h) // 2

    # Glowing outer border
    draw_rounded_rect(draw, [box_x - 4, box_y - 4, box_x + box_w + 4, box_y + box_h + 4], fill=(16, 185, 129, 30), radius=22)
    draw_rounded_rect(draw, [box_x, box_y, box_x + box_w, box_y + box_h], fill=(15, 23, 42), border=(52, 211, 153), border_width=3, radius=20)

    # Logo / Icon
    draw_rounded_rect(draw, [WIDTH//2 - 40, box_y + 40, WIDTH//2 + 40, box_y + 120], fill=(52, 211, 153, 50), radius=16)
    draw.text((WIDTH//2, box_y + 80), "⚡", fill=(52, 211, 153), font=font_title, anchor="mm")

    # Title
    draw.text((WIDTH//2, box_y + 155), "Database Schema Documentation Suite", fill=(255, 255, 255), font=font_title, anchor="mm")
    draw.text((WIDTH//2, box_y + 205), "Universal • Zero Setup • Instant Corporate Deliverables", fill=(148, 163, 184), font=font_subtitle, anchor="mm")

    # Features Pill Tags
    features = ["Oracle", "SQL Server", "PostgreSQL", "MySQL", "MongoDB", "Windows Auth", "Mermaid ER"]
    tag_w = 98
    t_start_x = (WIDTH - (len(features) * tag_w + (len(features)-1)*10)) // 2
    for i, f in enumerate(features):
        tx = t_start_x + i * (tag_w + 10)
        draw_rounded_rect(draw, [tx, box_y + 250, tx + tag_w, box_y + 285], fill=(30, 41, 59), border=(71, 85, 105), radius=6)
        draw.text((tx + tag_w//2, box_y + 267), f, fill=(226, 232, 240), font=font_tag, anchor="mm")

    # Call to Action Button
    pulse = 1.0 + math.sin(t_local * 6) * 0.03
    btn_w, btn_h = int(460 * pulse), int(64 * pulse)
    btn_x = (WIDTH - btn_w) // 2
    btn_y = box_y + 325

    draw_rounded_rect(draw, [btn_x, btn_y, btn_x + btn_w, btn_y + btn_h], fill=(16, 185, 129), radius=12)
    draw.text((WIDTH//2, btn_y + btn_h//2), "▶ Double-Click run.bat to Start!", fill=(10, 15, 29), font=font_heading, anchor="mm")

    draw.text((WIDTH//2, box_y + 430), "Works offline on Windows, Linux, and macOS • 100% Open Python Code", fill=(148, 163, 184), font=font_body, anchor="mm")


def render_frame(frame_idx):
    t_sec = frame_idx / FPS
    t_norm = frame_idx / TOTAL_FRAMES

    # Base image
    img = Image.new("RGBA", (WIDTH, HEIGHT), (10, 15, 29, 255))
    draw = ImageDraw.Draw(img)

    # Background
    draw_gradient_background(draw, t_norm)

    # Scene routing
    if t_sec < 3.5:
        render_scene_1(img, draw, t_sec, t_norm)
    elif t_sec < 7.5:
        render_scene_2(img, draw, t_sec - 3.5, t_norm)
    elif t_sec < 11.5:
        render_scene_3(img, draw, t_sec - 7.5, t_norm)
    elif t_sec < 15.0:
        render_scene_4(img, draw, t_sec - 11.5, t_norm)
    else:
        render_scene_5(img, draw, t_sec - 15.0, t_norm)

    # Bottom progress bar
    bar_w = int(WIDTH * t_norm)
    draw.rectangle([(0, HEIGHT - 5), (bar_w, HEIGHT)], fill=(52, 211, 153))

    return np.array(img.convert("RGB"))


def generate_audio(duration_sec, sample_rate=44100):
    """
    Synthesizes an upbeat, punchy tech promo soundtrack using pure numpy.
    - 120 BPM upbeat rhythm (kick, clap, synth bass, arpeggio melody)
    - Transition swooshes between scenes
    """
    total_samples = int(duration_sec * sample_rate)
    t = np.linspace(0, duration_sec, total_samples, endpoint=False)
    audio = np.zeros(total_samples, dtype=np.float32)

    bpm = 120.0
    beat_dur = 60.0 / bpm  # 0.5 sec per beat

    # 1. Kick Drum (on every beat: 0, 1, 2, 3...)
    for beat in range(int(duration_sec / beat_dur)):
        b_time = beat * beat_dur
        b_idx = int(b_time * sample_rate)
        k_dur = 0.22
        k_samples = int(k_dur * sample_rate)
        if b_idx + k_samples < total_samples:
            kt = np.linspace(0, k_dur, k_samples, endpoint=False)
            freq = 140 * np.exp(-kt * 22) + 42
            env = np.exp(-kt * 16)
            kick = np.sin(2 * np.pi * freq * kt) * env * 0.45
            audio[b_idx:b_idx + k_samples] += kick

    # 2. Clap / Snare (on beats 1, 3, 5, 7...)
    for beat in range(1, int(duration_sec / beat_dur), 2):
        b_time = beat * beat_dur
        b_idx = int(b_time * sample_rate)
        c_dur = 0.15
        c_samples = int(c_dur * sample_rate)
        if b_idx + c_samples < total_samples:
            ct = np.linspace(0, c_dur, c_samples, endpoint=False)
            noise = (np.random.rand(c_samples) * 2 - 1)
            env = np.exp(-ct * 28)
            clap = noise * env * 0.22
            audio[b_idx:b_idx + c_samples] += clap

    # 3. Hi-Hats (every 1/8 note)
    for eighth in range(int(duration_sec / (beat_dur / 2))):
        h_time = eighth * (beat_dur / 2)
        h_idx = int(h_time * sample_rate)
        h_dur = 0.05
        h_samples = int(h_dur * sample_rate)
        if h_idx + h_samples < total_samples:
            ht = np.linspace(0, h_dur, h_samples, endpoint=False)
            noise = (np.random.rand(h_samples) * 2 - 1)
            env = np.exp(-ht * 70)
            hihat = noise * env * 0.08
            audio[h_idx:h_idx + h_samples] += hihat

    # 4. Bass Line & Chords (F minor, Ab, Eb, Bb)
    chords = [174.61, 207.65, 155.56, 233.08]  # F3, G#3, D#3, A#3
    for bar in range(int(duration_sec / (beat_dur * 4)) + 1):
        for chord_idx, base_freq in enumerate(chords):
            c_time = (bar * 4 + chord_idx) * beat_dur
            c_idx = int(c_time * sample_rate)
            c_samples = int(beat_dur * sample_rate)
            if c_idx + c_samples < total_samples:
                ct = np.linspace(0, beat_dur, c_samples, endpoint=False)
                # Sub bass
                bass = np.sin(2 * np.pi * (base_freq / 2) * ct) * 0.28
                # Lead pluck
                pluck = np.sin(2 * np.pi * base_freq * ct) * np.exp(-ct * 6) * 0.15
                audio[c_idx:c_idx + c_samples] += bass + pluck

    # 5. Scene Transition Swooshes at 3.5s, 7.5s, 11.5s, 15.0s
    transitions = [3.5, 7.5, 11.5, 15.0]
    for tr in transitions:
        tr_idx = int((tr - 0.4) * sample_rate)
        s_dur = 0.6
        s_samples = int(s_dur * sample_rate)
        if tr_idx >= 0 and tr_idx + s_samples < total_samples:
            st = np.linspace(0, s_dur, s_samples, endpoint=False)
            sweep_freq = 200 + 1600 * (st / s_dur)**2
            sweep = np.sin(2 * np.pi * sweep_freq * st) * np.sin(np.pi * (st / s_dur)) * 0.18
            audio[tr_idx:tr_idx + s_samples] += sweep

    # Normalize to prevent clipping
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = (audio / max_val) * 0.90

    # Convert to 16-bit PCM WAV
    int16_audio = (audio * 32767).astype(np.int16)
    return int16_audio


def main():
    print("=" * 70)
    print("  GENERATING PROMOTIONAL AD SHORT VIDEO (.MP4)")
    print("=" * 70)

    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_mp4 = os.path.join(out_dir, "db_schema_documentation_suite_ad.mp4")
    wav_path = os.path.join(out_dir, "_temp_audio.wav")

    # 1. Generate Audio Track
    print("\n[1/3] Synthesizing synchronized tech soundtrack (numpy PCM)...")
    audio_pcm = generate_audio(DURATION_SEC, sample_rate=44100)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(audio_pcm.tobytes())
    print(f"      ✓ Audio track ready ({DURATION_SEC}s, 44.1kHz).")

    # 2. Setup FFmpeg Pipeline
    print(f"\n[2/3] Initializing video rendering pipeline ({WIDTH}x{HEIGHT} @ {FPS}fps)...")
    ffmpeg_cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",  # pipe video frames
        "-i", wav_path,  # audio file
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        out_mp4
    ]

    pipe = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    # 3. Render Frames
    print(f"\n[3/3] Rendering {TOTAL_FRAMES} high-definition frames:")
    for f in range(TOTAL_FRAMES):
        frame_rgb = render_frame(f)
        pipe.stdin.write(frame_rgb.tobytes())

        if (f + 1) % 45 == 0 or f == TOTAL_FRAMES - 1:
            pct = int(((f + 1) / TOTAL_FRAMES) * 100)
            sec = (f + 1) / FPS
            print(f"      Frame {f+1}/{TOTAL_FRAMES} ({sec:.1f}s) -> {pct}%", end="\r", flush=True)

    pipe.stdin.close()
    pipe.wait()

    # Cleanup temp wav
    if os.path.exists(wav_path):
        try:
            os.remove(wav_path)
        except Exception:
            pass

    size_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"\n\n=======================================================================")
    print(f"  ✓ VIDEO AD GENERATED SUCCESSFULLY!")
    print(f"  File  : {out_mp4}")
    print(f"  Size  : {size_mb:.2f} MB")
    print(f"  Format: 1280x720 (720p HD), H.264 / AAC Audio, 18 Seconds")
    print(f"=======================================================================\n")


if __name__ == "__main__":
    main()
