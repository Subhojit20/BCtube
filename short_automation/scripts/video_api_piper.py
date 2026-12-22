import math
import os
import re
import subprocess
import tempfile
import threading
import wave

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import jsonify, request
from piper_tts import PiperVoice
from moviepy import concatenate_videoclips

from motion_graphics import create_motion_scene
from create_video import FPS
from video_api import app


voice = None
voice_lock = threading.Lock()


def sections_from(data):
    content = data.get("content") or ""

    parts = [data.get("hook", "")]

    parts.extend(
        content if isinstance(content, list)
        else content.splitlines()
    )

    parts.append(data.get("cta", ""))

    sections = []

    for part in parts:
        text = re.sub(
            r"^\s*[-*•\d.)]+\s*",
            "",
            str(part)
        ).replace("*", "").strip()

        text = re.sub(r"#\w+", "", text).strip()

        words = text.split()

        for start in range(0, len(words), 24):
            sections.append(
                " ".join(words[start:start + 24])
            )

    return sections


def _synthesize_elevenlabs(text, path):
    """ElevenLabs Flash TTS as 44.1kHz mono WAV. Raises on any failure."""
    import requests
    from autotube_llm import check_budget, record_cost
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    if not key or not voice_id:
        raise RuntimeError("ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID not set")
    # Flash/Turbo list price ~$40 per 1M characters; override in .env.
    price = float(os.environ.get("AUTOTUBE_TTS_PRICE_PER_1M_CHARS", "40"))
    usd = len(text) * price / 1_000_000
    from autotube_llm import _usd_inr
    check_budget(usd * _usd_inr())
    r = requests.post(
        "https://api.elevenlabs.io/v1/text-to-speech/" + voice_id,
        params={"output_format": "pcm_44100"},
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        json={"text": text,
              "model_id": os.environ.get("ELEVENLABS_MODEL_ID",
                                         "eleven_flash_v2_5")},
        timeout=120)
    r.raise_for_status()
    record_cost("tts", usd, {"provider": "elevenlabs", "chars": len(text)})
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(44100)
        wav.writeframes(r.content)


def synthesize(text, path):
    """AUTOTUBE_TTS_PROVIDER=piper (default, local) or elevenlabs.

    ElevenLabs failures fall back to Piper so a render never dies on TTS;
    budget refusals raise so overspend stops the run visibly.
    """
    global voice
    provider = os.environ.get("AUTOTUBE_TTS_PROVIDER", "piper").strip().lower()
    if provider == "elevenlabs":
        try:
            _synthesize_elevenlabs(text, path)
            return
        except RuntimeError:
            raise
        except Exception:
            pass  # fall through to local Piper
    with voice_lock:
        if voice is None:
            voice = PiperVoice.load(
                "/voices/en_US-ljspeech-medium.onnx"
            )
        with wave.open(str(path), "wb") as wav:
            voice.synthesize_wav(text, wav)


def append_scene_audio(
    source,
    destination,
    frame_counts,
    first
):
    with wave.open(str(source), "rb") as wav:
        channels = wav.getnchannels()
        width = wav.getsampwidth()
        rate = wav.getframerate()

        if first:
            destination.setnchannels(channels)
            destination.setsampwidth(width)
            destination.setframerate(rate)

        elif (channels, width, rate) != (
            destination.getnchannels(),
            destination.getsampwidth(),
            destination.getframerate()
        ):
            raise ValueError(
                "Speech clips have inconsistent audio formats"
            )

        count = wav.getnframes()

        frames = math.ceil(count * FPS / rate)

        padded_count = round(frames * rate / FPS)

        destination.writeframes(wav.readframes(count))

        destination.writeframes(
            b"\x00" * (
                (padded_count - count) * channels * width
            )
        )

        frame_counts.append(frames)

        return frames / FPS


@app.route("/generate-synced", methods=["POST"])
def generate_synced():
    data = request.get_json(silent=True) or {}

    topic = str(data.get("topic", "")).strip()
    sections = sections_from(data)

    if not topic or not sections:
        return jsonify({
            "error": "A topic and script are required"
        }), 400

    output = Path("/videos") / (
        "short_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + "_"
        + uuid4().hex[:6]
        + ".mp4"
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    scenes = []
    frame_counts = []

    try:
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)

            narration = temp / "narration.wav"
            silent = temp / "silent.mp4"

            try:
                with wave.open(
                    str(narration), "wb"
                ) as track:

                    for index, text in enumerate(sections):

                        speech = temp / f"speech_{index}.wav"

                        synthesize(text, speech)

                        duration = append_scene_audio(
                            speech,
                            track,
                            frame_counts,
                            index == 0
                        )

                        # Animated scene
                        scene = create_motion_scene(
                            text=text,
                            topic=topic,
                            duration=duration,
                            index=index
                        )

                        scenes.append(scene)

                # Combine animated scenes
                video = concatenate_videoclips(
                    scenes,
                    method="compose"
                )

                try:
                    video.write_videofile(
                        str(silent),
                        fps=FPS,
                        codec="libx264",
                        audio=False,
                        threads=4,
                        preset="medium",
                        logger=None
                    )

                finally:
                    video.close()

                # Add continuous narration
                subprocess.run(
                    [
                        "ffmpeg",
                        "-hide_banner",
                        "-loglevel", "error",
                        "-y",

                        "-i", str(silent),
                        "-i", str(narration),

                        "-map", "0:v:0",
                        "-map", "1:a:0",

                        "-c:v", "copy",
                        "-c:a", "aac",
                        "-b:a", "192k",

                        "-t", str(sum(frame_counts) / FPS),

                        "-movflags", "+faststart",

                        str(output)
                    ],
                    check=True,
                    capture_output=True,
                    text=True
                )

            finally:
                for scene in scenes:
                    scene.close()

        return jsonify({
            "success": True,
            "videoPath": str(output)
        })

    except Exception as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=False
    )