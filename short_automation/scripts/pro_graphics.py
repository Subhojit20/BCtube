import math
import re
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import CompositeVideoClip, VideoClip, VideoFileClip, vfx

W, H, FPS = 540, 960, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


@lru_cache(maxsize=40)
def font(size, mono=False):
    return ImageFont.truetype(MONO if mono else FONT, size)


TOOLS = [
    ("Azure Data Factory", "Orchestrate", r"\b(data factory|adf)\b"),
    ("Databricks", "Transform", r"\bdatabricks\b"),
    ("Synapse", "Analyze", r"\bsynapse\b"),
    ("Event Hubs", "Ingest events", r"\bevent hubs\b"),
    ("Data Lake", "Store data", r"\b(data lake|adls)\b"),
    ("Apache Spark", "Process", r"\b(spark|pyspark)\b"),
]


def scene_spec(text, topic, full_text, index, frames, words):
    combined = (topic + " " + full_text).lower()
    matches = []
    for label, role, pattern in TOOLS:
        match = re.search(pattern, combined, re.I)
        if match:
            matches.append((match.start(), label, role, pattern))
    matches.sort()
    cards = [{"label": item[1], "role": item[2]} for item in matches[:4]]
    active = next((i for i, item in enumerate(matches[:4])
                   if re.search(item[3], text, re.I)), -1)
    code = ""
    if re.search(r"\b(databricks|pyspark|spark)\b", text, re.I):
        code = 'df = spark.read.parquet("/orders")\ndf.groupBy("region").count().show()'
    kind = "code" if code else ("flow" if cards else "idea")
    return {"text": text, "topic": topic, "index": index, "frames": frames,
            "words": words, "kind": kind, "cards": cards, "active": active,
            "code": code}


def caption_at(spec, seconds):
    words = spec.get("words") or []
    if words:
        current = max((i for i, w in enumerate(words) if w["start"] <= seconds), default=0)
        start = (current // 4) * 4
        return [w["word"].strip() for w in words[start:start + 4]], current - start
    tokens = spec["text"].split()
    if not tokens:
        return [], 0
    progress = min(0.999, seconds / max(spec["frames"] / FPS, 0.01))
    current = min(len(tokens) - 1, int(progress * len(tokens)))
    start = (current // 4) * 4
    return tokens[start:start + 4], current - start


def create_pro_scene(spec, demo_path=None):
    duration = spec["frames"] / FPS
    background = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(background)
    for y in range(H):
        ratio = y / H
        draw.line((0, y, W, y), fill=(int(10 + 13 * ratio),
                   int(18 + 18 * ratio), int(35 + 25 * ratio)))

    def frame(t):
        image = background.copy()
        d = ImageDraw.Draw(image)
        p = min(1, t / max(duration, 0.01))
        d.text((32, 45), "FIELD NOTES", font=font(20), fill="#66D9FF")
        d.text((508, 45), f"{spec['index'] + 1:02}", font=font(20),
               fill="#87A7C4", anchor="ra")
        d.line((32, 90, 508, 90), fill="#28435D", width=2)
        kind = spec["kind"]
        if demo_path:
            d.text((270, 145), "SCREEN DEMO", font=font(24), fill="#66D9FF", anchor="mm")
            d.rounded_rectangle((27, 190, 513, 650), 18, fill="#172A40", outline="#386687", width=2)
        elif kind == "code":
            d.text((270, 145), "CODE EXAMPLE", font=font(24), fill="#66D9FF", anchor="mm")
            d.rounded_rectangle((25, 190, 515, 650), 18, fill="#101F32", outline="#386687", width=2)
            for x, color in [(49, "#FF766D"), (70, "#F8C65D"), (91, "#50D7AB")]:
                d.ellipse((x, 210, x + 10, 220), fill=color)
            lines = spec["code"].splitlines()
            available = int(sum(map(len, lines)) * min(1, p * 1.8))
            y = 285
            for line in lines:
                shown = line[:max(0, available)]
                size = 18
                while size > 10 and d.textlength(shown, font=font(size, True)) > 450:
                    size -= 1
                d.text((43, y), shown, font=font(size, True), fill="#8BE9C4")
                available -= len(line)
                y += 45
        elif kind == "flow":
            cards = spec["cards"]
            d.text((270, 145), "TOOL MAP", font=font(24), fill="#66D9FF", anchor="mm")
            gap = min(116, 440 / max(1, len(cards)))
            for i, card in enumerate(cards):
                y = 192 + i * gap
                active = i == spec["active"]
                shift = int(5 * math.sin(t * 2 + i))
                d.rounded_rectangle((48, y + shift, 492, y + 76 + shift), 16,
                                    fill="#214466" if active else "#172B42",
                                    outline="#65E5CD" if active else "#39759D", width=3)
                label = card["label"]
                size = 24
                while size > 14 and d.textlength(label, font=font(size)) > 400:
                    size -= 1
                d.text((270, y + 25 + shift), label, font=font(size), fill="white", anchor="mm")
                d.text((270, y + 55 + shift), card["role"], font=font(16),
                       fill="#8DDFFF", anchor="mm")
                if i < len(cards) - 1:
                    a, b = y + 80, y + gap - 3
                    d.line((270, a, 270, b), fill="#39759D", width=3)
                    dot = a + ((t * 0.8) % 1) * (b - a)
                    d.ellipse((264, dot - 6, 276, dot + 6), fill="#65E5CD")
        else:
            d.text((270, 145), "KEY IDEA", font=font(24), fill="#66D9FF", anchor="mm")
            for i in range(7):
                x = 70 + i * 57
                h = 55 + 35 * math.sin(t * 2 + i * 0.7)
                d.rounded_rectangle((x, 420 - h, x + 28, 420 + h), 12, fill="#39B9E8")

        tokens, active_word = caption_at(spec, t)
        d.rounded_rectangle((20, 700, 520, 835), 18, fill="#101E31", outline="#29435D", width=2)
        sizes = font(27)
        line_width = sum(d.textlength(w + " ", font=sizes) for w in tokens)
        while line_width > 470 and sizes.size > 15:
            sizes = font(sizes.size - 1)
            line_width = sum(d.textlength(w + " ", font=sizes) for w in tokens)
        x = max(30, (W - line_width) / 2)
        for i, word in enumerate(tokens):
            d.text((x, 752), word, font=sizes, fill="#65E5CD" if i == active_word else "white")
            x += d.textlength(word + " ", font=sizes)
        d.rectangle((30, 880, 510, 886), fill="#29435D")
        d.rectangle((30, 880, 30 + 480 * p, 886), fill="#65E5CD")
        fade = min(1.0, t / 0.15, max(0.0, duration - t) / 0.15)
        image = Image.blend(background, image, 0.84 + 0.16 * max(0.0, fade))
        return np.asarray(image)

    base = VideoClip(frame_function=frame, duration=duration)
    source = None
    if demo_path:
        source = VideoFileClip(str(demo_path), audio=False)
        scale = min(480 / source.w, 440 / source.h)
        demo = source.resized(scale).with_effects([vfx.Loop(duration=duration)])
        demo = demo.with_position(("center", 200 + (440 - demo.h) / 2))
        base = CompositeVideoClip([base, demo], size=(W, H)).with_duration(duration)
    return base.resized((1080, 1920)), source
