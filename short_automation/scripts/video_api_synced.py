import math
import re
import tempfile
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import requests
from flask import jsonify, request
from moviepy import AudioFileClip, CompositeAudioClip, concatenate_videoclips
from PIL import Image

from ai_generator import generate_image_pollinations
from create_video import create_image_scene, FPS, WIDTH, HEIGHT
from video_api import app


def sections_from(data):
    parts = [data.get("hook", "")]
    content = data.get("content", "")
    parts.extend(content if isinstance(content, list) else content.splitlines())
    parts.append(data.get("cta", ""))
    sections = []
    for part in parts:
        text = re.sub(r"^\s*[-*•\d.)]+\s*", "", str(part)).replace("*", "").strip()
        text = re.sub(r"#\w+", "", text).strip()
        words = text.split()
        for start in range(0, len(words), 24):
            sections.append(" ".join(words[start:start + 24]))
    return sections


@app.route("/generate-synced", methods=["POST"])
def generate_synced():
    data = request.get_json(silent=True) or {}
    sections = sections_from(data)
    topic = str(data.get("topic", "")).strip()
    if not topic or not sections:
        return jsonify({"error": "A topic and script are required"}), 400
    output = Path("/videos") / (
        "short_" + datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid4().hex[:6] + ".mp4"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    scenes, audio_clips = [], []
    try:
        with tempfile.TemporaryDirectory() as temp:
            try:
                for index, text in enumerate(sections):
                    audio_path = Path(temp) / f"speech_{index}.wav"
                    speech = requests.get(
                        "http://tts:5500/api/tts",
                        params={"voice": "espeak:en", "text": text},
                        timeout=120,
                    )
                    speech.raise_for_status()
                    audio_path.write_bytes(speech.content)
                    audio = AudioFileClip(str(audio_path))
                    audio_clips.append(audio)
                    duration = math.ceil(audio.duration * FPS) / FPS
                    image_path = str(Path(temp) / f"scene_{index}.jpg")
                    image = None
                    if data.get("useAiImages", True):
                        prompt = f"{topic}, {text}, vertical 9:16, professional illustration"
                        image = generate_image_pollinations(prompt, output_path=image_path, index=index)
                    if not image:
                        colors = [(15, 25, 45), (30, 20, 45), (15, 40, 40)]
                        Image.new("RGB", (WIDTH, HEIGHT), colors[index % len(colors)]).save(image_path)
                    scene = create_image_scene(image_path, text, duration=duration, zoom=True)
                    scene = scene.with_audio(CompositeAudioClip([audio]).with_duration(duration))
                    scenes.append(scene)
                video = concatenate_videoclips(scenes, method="compose")
                try:
                    video.write_videofile(
                        str(output), fps=FPS, codec="libx264", audio_codec="aac",
                        threads=4, preset="medium", logger=None,
                    )
                finally:
                    video.close()
            finally:
                for scene in scenes:
                    scene.close()
                for audio in audio_clips:
                    audio.close()
        return jsonify({"success": True, "videoPath": str(output)})
    except Exception as error:
        return jsonify({"success": False, "error": str(error)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
