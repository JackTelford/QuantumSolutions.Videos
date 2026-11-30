"""The Quantum Core Solutions look of every video: colors, fonts, the AVA logo, backgrounds, title cards, the frame
around recordings, and the building blocks of slides (headings, bullet cards, code panels).

Don't change these values for a single video: every Quantum Core Solutions video shares them. See references/specs.md.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pygments import lex
from pygments.lexers import BashLexer, CSharpLexer, HtmlLexer, JsonLexer, JavascriptLexer, PowerShellLexer, XmlLexer
from pygments.token import Comment, Keyword, Name, Number, Operator, Punctuation, String

# The repository's branding assets: <repo>/branding.
REPO = Path(os.environ.get("QCS_VIDEOS_REPO") or Path(__file__).resolve().parents[4])
BRANDING = REPO / "branding"
FONTS = BRANDING / "fonts"
LOGO = BRANDING / "AVA-Logo.png"   # the full AVA logo (orb, "AVA", "QUANTUM INTELLIGENCE"), transparent
ICON = BRANDING / "AVA-Icon.png"   # the AVA icon: the bold orb, legible at small sizes, transparent

# The output frame.
W, H = 1920, 1080
FPS = 30

# The Quantum Core Solutions brand colors, sampled from the AVA logo set (branding/).
CYAN = (0, 212, 255)          # #00D4FF, AVA cyan: accents, frame, pills, highlights, click ripples
ORANGE = (255, 142, 0)        # #FF8E00, AVA orange: the second accent (the core of the orb)
TEAL = (1, 125, 157)          # #017D9D, deep teal: the background glows
NAVY = (8, 14, 26)            # #080E1A, the deep navy behind the logo
WHITE = (255, 255, 255)

# The accent, and the color of text on it (dark text: white on bright cyan is hard to read).
ACCENT = CYAN
ON_ACCENT = NAVY
ACCENT_2 = ORANGE

# The dark theme of the videos, derived from the brand colors.
BACKGROUND = (10, 15, 26)
PANEL = (19, 27, 42)
PANEL_DIM = (14, 20, 32)
BORDER = (36, 50, 72)
CODE_BACKGROUND = (8, 12, 21)
TEXT = (234, 240, 248)
MUTED = (152, 168, 190)
DIM = (96, 110, 132)

# Where a recording sits in the frame: 1728 x 972 (90%), centered, under the header.
VIDEO_W, VIDEO_H = 1728, 972
VIDEO_X, VIDEO_Y = (W - VIDEO_W) // 2, H - VIDEO_H - 14
MARGIN = 96


def font(size, weight="Regular"):
    """Open Sans, from the branding assets: Light, Regular, SemiBold, Bold or ExtraBold."""
    return ImageFont.truetype(str(FONTS / f"OpenSans-{weight}.ttf"), size)


def mono(size):
    """The code font: Consolas, or the closest monospace font available."""
    for name in ("consola.ttf", "Menlo.ttc", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise SystemExit("No monospace font found: install Consolas, Menlo or DejaVu Sans Mono.")


_logos = {}


def logo(height, symbol_only=False):
    """A brand mark, sized by its height, for a dark background. Both files are transparent PNGs drawn for dark
    backgrounds, so they are used as they are, cropped to what they draw. symbol_only: the AVA icon, the bold orb
    that stays legible at small sizes; otherwise the full AVA logo."""
    key = (height, symbol_only)
    if key not in _logos:
        image = Image.open(ICON if symbol_only else LOGO).convert("RGBA")
        image = image.crop(image.getchannel("A").getbbox())
        image = image.resize((int(image.width * height / image.height), height), Image.LANCZOS)
        _logos[key] = image
    return _logos[key]


# The name next to the icon in the header.
BRAND_NAME = "Quantum Core Solutions"
BRAND_URL = "quantumcoresolutions.net"


def background():
    """The deep navy background, with a soft teal glow in the top right corner and a faint orange one in the bottom
    left, the two colors of the AVA orb."""
    image = Image.new("RGB", (W, H), BACKGROUND)
    glow = Image.new("RGB", (W, H), BACKGROUND)
    draw = ImageDraw.Draw(glow)
    draw.ellipse((W - 760, -560, W + 560, 520), fill=(0, 70, 104))
    draw.ellipse((-600, H - 380, 520, H + 620), fill=(70, 40, 12))
    return Image.blend(image, glow.filter(ImageFilter.GaussianBlur(180)), 0.95)


def header(image, chapter_title, label=None):
    """The header of recordings and slides: the AVA icon and the company name, the chapter's title, and a cyan pill
    such as "Chapter 3"."""
    draw = ImageDraw.Draw(image)
    mark = logo(58, symbol_only=True)
    image.paste(mark, (MARGIN, 47 - mark.height // 2), mark)
    x = MARGIN + mark.width + 16
    draw.text((x, 47), BRAND_NAME, font=font(26, "Bold"), fill=TEXT, anchor="lm")
    x += int(draw.textlength(BRAND_NAME, font=font(26, "Bold"))) + 24
    draw.line((x, 28, x, 66), fill=DIM, width=2)
    draw.text((x + 24, 47), chapter_title, font=font(34, "SemiBold"), fill=TEXT, anchor="lm")
    if label:
        text = label.upper()
        label_font = font(22, "Bold")
        box = draw.textbbox((0, 0), text, font=label_font)
        width = box[2] - box[0] + 40
        right = W - MARGIN
        draw.rounded_rectangle((right - width, 27, right, 67), radius=20, fill=ACCENT)
        draw.text((right - width / 2, 47), text, font=label_font, fill=ON_ACCENT, anchor="mm")


def video_box(size=None):
    """Where a recording goes: the full recording area, or, for a recording of another shape (size: its width and
    height), the largest box of that shape centered in it."""
    if not size:
        return VIDEO_X, VIDEO_Y, VIDEO_W, VIDEO_H
    scale = min(VIDEO_W / size[0], VIDEO_H / size[1])
    width, height = int(size[0] * scale) // 2 * 2, int(size[1] * scale) // 2 * 2
    return VIDEO_X + (VIDEO_W - width) // 2, VIDEO_Y + (VIDEO_H - height) // 2, width, height


def frame(chapter_title, label=None, size=None):
    """The frame a recording is laid over: the header, and a shadowed cyan border around the recording. size: the
    recording's width and height, when it isn't 16:9 (see video_box)."""
    x, y, width, height = video_box(size)
    image = background()
    header(image, chapter_title, label)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x - 4, y - 2, x + width + 4, y + height + 8), radius=10, fill=(0, 0, 0, 170))
    image = Image.alpha_composite(image.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(10))).convert("RGB")
    ImageDraw.Draw(image).rounded_rectangle((x - 3, y - 3, x + width + 2, y + height + 2), radius=8, outline=ACCENT, width=3)
    return image


def card(title, subtitle, label=None, big=False):
    """A title card. big: the opening and closing cards, with the full AVA logo. Otherwise a chapter card, with the
    AVA icon and a label such as "Chapter 3"."""
    image = background()
    draw = ImageDraw.Draw(image)
    if big:
        mark, title_font, gap = logo(520), font(72, "Bold"), 60
    else:
        mark, title_font, gap = logo(180, symbol_only=True), font(76, "Bold"), 60
    height = mark.height + gap + (64 if label else 0) + 96 + 56 + 50
    top = (H - height) // 2
    image.paste(mark, ((W - mark.width) // 2, top), mark)
    y = top + mark.height + gap
    if label:
        draw.text((W // 2, y), label.upper(), font=font(30, "Bold"), fill=ACCENT, anchor="mm")
        y += 64
    # A long title would run off both edges of the frame: shrink it until it fits with a margin.
    size = title_font.size
    while draw.textlength(title, font=title_font) > W - 160 and size > 40:
        size -= 2
        title_font = font(size, "Bold")
    draw.text((W // 2, y), title, font=title_font, fill=TEXT, anchor="mm")
    y += 72
    draw.rounded_rectangle((W // 2 - 60, y, W // 2 + 60, y + 6), radius=3, fill=ACCENT)
    y += 56
    draw.text((W // 2, y), subtitle, font=font(38), fill=MUTED, anchor="mm")
    return image


# Slides.

def slide_base(chapter_title, label, heading):
    """A slide: the header, and a heading underlined in cyan. Content starts at y = 240."""
    image = background()
    header(image, chapter_title, label)
    draw = ImageDraw.Draw(image)
    draw.text((MARGIN, 150), heading, font=font(52, "Bold"), fill=TEXT, anchor="lm")
    draw.rounded_rectangle((MARGIN, 192, MARGIN + 100, 198), radius=3, fill=ACCENT)
    return image


def bullets(image, items, top=250, active=None):
    """Up to four cards of (icon, title, text). icon is a short text, such as "1", or "check" for a check mark.
    active is the set of indexes shown bright, the others are dimmed; None shows them all bright."""
    draw = ImageDraw.Draw(image)
    y = top
    for index, (icon, title, text) in enumerate(items):
        on = active is None or index in active
        x = MARGIN
        draw.rounded_rectangle((x, y, W - MARGIN, y + 150), radius=16, fill=PANEL if on else PANEL_DIM,
                               outline=ACCENT if on else BORDER, width=2)
        draw.ellipse((x + 34, y + 39, x + 106, y + 111), fill=ACCENT if on else BORDER)
        color = ON_ACCENT if on else MUTED
        if icon == "check":
            draw.line([(x + 52, y + 76), (x + 65, y + 90), (x + 89, y + 60)], fill=color, width=7, joint="curve")
        else:
            draw.text((x + 70, y + 75), icon, font=font(40, "Bold"), fill=color, anchor="mm")
        draw.text((x + 140, y + 50), title, font=font(36, "Bold"), fill=TEXT if on else DIM, anchor="lm")
        draw.text((x + 140, y + 102), text, font=font(28), fill=MUTED if on else DIM, anchor="lm")
        y += 176


def note_cards(image, notes, box):
    """Cards of (title, text) stacked in box = (x0, y0, x1, y1), next to a code panel."""
    draw = ImageDraw.Draw(image)
    x0, y, x1, _ = box
    for title, text in notes:
        draw.rounded_rectangle((x0, y, x1, y + 180), radius=16, fill=PANEL, outline=ACCENT, width=2)
        draw.text((x0 + 40, y + 64), title, font=font(34, "Bold"), fill=TEXT, anchor="lm")
        draw.text((x0 + 40, y + 118), text, font=font(30), fill=MUTED, anchor="lm")
        y += 220


# The syntax colors of code panels (the Visual Studio Code dark theme).
TOKEN_COLORS = [
    (Comment, (106, 153, 85)),
    (Keyword, (86, 156, 214)),
    (Name.Tag, (86, 156, 214)),
    (Name.Attribute, (156, 220, 254)),
    (Name.Class, (78, 201, 176)),
    (Name.Function, (220, 220, 170)),
    (String, (206, 145, 120)),
    (Number, (181, 206, 168)),
    (Name.Builtin, (86, 156, 214)),
    (Operator, (212, 212, 212)),
    (Punctuation, (212, 212, 212)),
]
TYPE_COLOR = (78, 201, 176)
LEXERS = {"csharp": CSharpLexer, "json": JsonLexer, "html": HtmlLexer, "cshtml": HtmlLexer, "bash": BashLexer,
          "powershell": PowerShellLexer, "javascript": JavascriptLexer, "xml": XmlLexer}


def draw_code(image, box, title, language, code, types=(), highlight=None, size=25):
    """A code panel with a window bar and a file name. types: names colored as types, since the lexers can't tell.
    highlight: the 1-based lines shown bright, the others dimmed; None shows every line bright.
    Keep code at size 22 or more, and at most about 20 lines per panel."""
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(box, radius=14, fill=CODE_BACKGROUND, outline=BORDER, width=2)
    draw.rounded_rectangle((x0, y0, x1, y0 + 52), radius=14, fill=PANEL)
    draw.rectangle((x0, y0 + 30, x1, y0 + 52), fill=PANEL)
    for index, color in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]):
        draw.ellipse((x0 + 22 + index * 26, y0 + 19, x0 + 36 + index * 26, y0 + 33), fill=color)
    draw.text((x0 + 112, y0 + 26), title, font=font(21, "SemiBold"), fill=MUTED, anchor="lm")

    code_font = mono(size)
    line_height = int(size * 1.42)
    x, y = x0 + 30, y0 + 74
    line = 1
    for token, value in lex(code.strip("\n"), LEXERS[language]()):
        for part_index, part in enumerate(value.split("\n")):
            if part_index:
                line += 1
                x, y = x0 + 30, y + line_height
            if not part:
                continue
            color = TYPE_COLOR if token in Name and part in types else next(
                (c for kind, c in TOKEN_COLORS if token in kind), (220, 220, 220))
            if highlight is not None and line not in highlight:
                color = tuple(int(c * 0.38 + BACKGROUND[i] * 0.62) for i, c in enumerate(color))
            draw.text((x, y), part, font=code_font, fill=color)
            x += draw.textlength(part, font=code_font)
