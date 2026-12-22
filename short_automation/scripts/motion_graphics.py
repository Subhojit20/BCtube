import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoClip

WIDTH = 540
HEIGHT = 960

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

TITLE_FONT = ImageFont.truetype(FONT_PATH, 32)
CARD_FONT = ImageFont.truetype(FONT_PATH, 26)
SMALL_FONT = ImageFont.truetype(FONT_PATH, 18)
CAPTION_FONT = ImageFont.truetype(FONT_PATH, 34)


def create_motion_scene(text, topic, duration, index):

    background = Image.new("RGB", (WIDTH, HEIGHT))
    bg_draw = ImageDraw.Draw(background)

    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = (
            int(12 + 12 * ratio),
            int(20 + 15 * ratio),
            int(40 + 25 * ratio)
        )
        bg_draw.line((0, y, WIDTH, y), fill=color)

    words = text.split()
    caption_groups = [
        " ".join(words[i:i + 4])
        for i in range(0, len(words), 4)
    ] or [""]

    def make_frame(t):

        progress = min(1, t / max(duration, 0.01))
        image = background.copy()
        draw = ImageDraw.Draw(image)

        # Animated heading
        offset = int(8 * math.sin(t * 2))

        draw.text(
            (WIDTH / 2, 85 + offset),
            "EXPLAINED",
            font=TITLE_FONT,
            fill="#55CFFF",
            anchor="mm"
        )

        # Azure architecture example
        azure = "azure" in topic.lower()

        if azure:
            cards = [
                ("Data Factory", "Orchestrate"),
                ("Databricks", "Transform"),
                ("Synapse", "Analyze")
            ]

            positions = [260, 405, 550]

            for i, (name, role) in enumerate(cards):

                y = positions[i]

                draw.rounded_rectangle(
                    (65, y, 475, y + 90),
                    radius=20,
                    fill="#203451",
                    outline="#43B9FF",
                    width=3
                )

                draw.text(
                    (270, y + 30),
                    name,
                    font=CARD_FONT,
                    fill="white",
                    anchor="mm"
                )

                draw.text(
                    (270, y + 64),
                    role,
                    font=SMALL_FONT,
                    fill="#75D8FF",
                    anchor="mm"
                )

            # Moving data particles
            for start_y, end_y in [(350, 405), (495, 550)]:

                draw.line(
                    (270, start_y, 270, end_y),
                    fill="#348AC0",
                    width=4
                )

                particle_y = start_y + (
                    (t * 0.8) % 1
                ) * (end_y - start_y)

                draw.ellipse(
                    (
                        261,
                        particle_y - 9,
                        279,
                        particle_y + 9
                    ),
                    fill="#68F7DD"
                )

        else:
            # Animated graphic for other topics
            for i in range(5):

                height = 65 + 40 * math.sin(t * 3 + i)
                x = 85 + i * 78

                draw.rounded_rectangle(
                    (x, 420 - height, x + 38, 420 + height),
                    radius=15,
                    fill="#36B9FF"
                )

        # Short animated captions
        group_index = min(
            len(caption_groups) - 1,
            int(progress * len(caption_groups))
        )

        caption = caption_groups[group_index]

        draw.rounded_rectangle(
            (20, 700, 520, 825),
            radius=18,
            fill="#101D31"
        )

        draw.text(
            (270, 762),
            caption,
            font=CAPTION_FONT,
            fill="#FFFFFF",
            anchor="mm"
        )

        # Video progress bar
        draw.rectangle(
            (30, 880, 510, 888),
            fill="#31435B"
        )

        draw.rectangle(
            (30, 880, 30 + 480 * progress, 888),
            fill="#43B9FF"
        )

        return np.asarray(image)

    return VideoClip(
        frame_function=make_frame,
        duration=duration
    ).resized((1080, 1920))