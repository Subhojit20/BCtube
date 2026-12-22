"""Render a constrained, local vector illustration from visual direction."""
import re
import textwrap

from PIL import Image, ImageDraw, ImageFont
from topic_research import ask_ollama

VECTOR_PROMPT = """Create an original educational illustration as layered vector shapes.
Return JSON {"shapes":[{"type":"ellipse|rect|polygon|line", "box":[x1,y1,x2,y2],
"points":[[x,y],[x,y]],"fill":"#RRGGBB","stroke":"#RRGGBB","width":2}]}.
Coordinates are percentages from 0 to 100 on a 3:2 landscape canvas. Use box for
ellipses and rectangles, points for polygons and lines. Draw 20 to 50 shapes in
back-to-front order. Compose a recognizable depiction of the required subject,
with a background, silhouette, distinctive parts, highlights and shadows.
Use a cohesive palette. Avoid text, logos and lettering. Do not invent technical
details. Keep the main subject away from the edges. Output JSON only."""

SIZE = (1200, 800)
COLOR = re.compile(r"#[0-9a-fA-F]{6}\Z")

def color(value, default=None):
    return value if isinstance(value, str) and COLOR.fullmatch(value) else default

def coord(value, axis):
    return round(max(0, min(100, float(value))) * (SIZE[axis] - 1) / 100)

def render_shapes(shapes):
    if not isinstance(shapes, list) or not 8 <= len(shapes) <= 100:
        raise ValueError("Illustration needs 8 to 100 shapes.")
    image = Image.new("RGB", SIZE, "#14263d")
    draw = ImageDraw.Draw(image)
    for y in range(SIZE[1]):
        t = y / SIZE[1]
        draw.line((0, y, SIZE[0], y), fill=(int(19+12*t), int(36+19*t), int(60+24*t)))
    count = 0
    for shape in shapes:
        if not isinstance(shape, dict):
            continue
        try:
            kind = shape.get("type")
            fill, stroke = color(shape.get("fill")), color(shape.get("stroke"))
            width = max(1, min(15, round(float(shape.get("width", 2)))))
            if kind in ("ellipse", "rect"):
                box = shape["box"]
                x1, y1, x2, y2 = coord(box[0], 0), coord(box[1], 1), coord(box[2], 0), coord(box[3], 1)
                box = (min(x1,x2), min(y1,y2), max(x1,x2), max(y1,y2))
                if not fill and not stroke:
                    continue
                fn = draw.ellipse if kind == "ellipse" else draw.rectangle
                fn(box, fill=fill, outline=stroke, width=width)
            elif kind in ("polygon", "line"):
                points = [(coord(p[0], 0), coord(p[1], 1)) for p in shape["points"][:50]]
                if kind == "polygon" and len(points) >= 3 and (fill or stroke):
                    draw.polygon(points, fill=fill, outline=stroke, width=width)
                elif kind == "line" and len(points) >= 2 and (stroke or fill):
                    draw.line(points, fill=stroke or fill, width=width, joint="curve")
                else:
                    continue
            else:
                continue
            count += 1
        except (KeyError, IndexError, TypeError, ValueError, OverflowError):
            continue
    if count < 8:
        raise ValueError("Too few valid illustration shapes.")
    return image

def create_vector(subject, direction, must_show):
    result = ask_ollama(VECTOR_PROMPT, {"subject": subject, "direction": direction,
                                      "mustShow": must_show}, temperature=.25, predict=1800)
    return render_shapes(result.get("shapes"))

def make_review_card(subject, must_show):
    image = Image.new("RGB", SIZE, "#16283e")
    draw = ImageDraw.Draw(image)
    def font(size):
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        except OSError:
            return ImageFont.load_default()
    draw.rounded_rectangle((42, 42, 1158, 758), radius=32, fill="#203750",
                           outline="#477594", width=3)
    draw.text((80, 78), "STORYBOARD REVIEW", font=font(24), fill="#70e1d1")
    title = textwrap.wrap(str(subject)[:120], width=38)[:3]
    y = 145
    for line in title:
        draw.text((80, y), line, font=font(36), fill="white")
        y += 48
    draw.line((80, y + 20, 1120, y + 20), fill="#477594", width=2)
    y += 45
    for item in list(must_show)[:4]:
        for line in textwrap.wrap(str(item)[:95], width=65)[:2]:
            draw.text((100, y), line, font=font(25), fill="#c1d9e9")
            y += 34
        y += 10
    draw.text((80, 700), "Replace with a reviewed illustration before publishing.",
              font=font(22), fill="#f4ca79")
    return image
