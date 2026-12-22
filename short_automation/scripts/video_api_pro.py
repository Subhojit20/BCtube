import os
import subprocess
import tempfile
import threading
from functools import lru_cache
from pathlib import Path
from uuid import uuid4
import wave
from datetime import datetime

import requests
from flask import jsonify, request
from moviepy import concatenate_videoclips

from video_api_piper import app, sections_from, synthesize, append_scene_audio
from pro_graphics import create_pro_scene, scene_spec, FPS

model_lock = threading.Lock()


@lru_cache(maxsize=1)
def get_whisper():
    from faster_whisper import WhisperModel
    return WhisperModel("/models/whisper/base.en", device="cpu", compute_type="int8")


def word_times(path, warnings):
    try:
        with model_lock:
            segments, _ = get_whisper().transcribe(
                str(path), language="en", word_timestamps=True, beam_size=1)
            return [{"word": w.word, "start": w.start, "end": w.end}
                    for segment in segments for w in (segment.words or [])]
    except Exception as exc:
        message = "Word timing unavailable; using estimated captions: " + str(exc)
        if message not in warnings:
            warnings.append(message)
        return []


def write_moviepy(specs, target, demo_file=None, demo_scene=1):
    scenes, sources = [], []
    try:
        for i, spec in enumerate(specs):
            clip, source = create_pro_scene(
                spec, demo_file if demo_file and i == demo_scene else None)
            scenes.append(clip)
            if source:
                sources.append(source)
        video = concatenate_videoclips(scenes, method="compose")
        try:
            video.write_videofile(str(target), fps=FPS, codec="libx264",
                                  audio=False, threads=4, preset="medium", logger=None)
        finally:
            video.close()
    finally:
        for clip in scenes + sources:
            clip.close()


def mux(silent, narration, output, duration, use_music):
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(silent), "-i", str(narration)]
    music = Path("/videos/background.mp3")
    if use_music and music.is_file():
        fade = min(1.0, duration / 2)
        args += ["-stream_loop", "-1", "-i", str(music), "-filter_complex",
                 f"[1:a]volume=0.9[voice];[2:a]volume=0.07,afade=t=in:d={fade},"
                 f"afade=t=out:st={duration-fade}:d={fade}[bg];"
                 "[voice][bg]amix=inputs=2:duration=first:normalize=0[a]",
                 "-map", "0:v:0", "-map", "[a]"]
    else:
        args += ["-map", "0:v:0", "-map", "1:a:0"]
    args += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-t", str(duration), "-movflags", "+faststart", str(output)]
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError("FFmpeg could not combine the tracks: " + result.stderr[-1200:])


def generate_pro():
    data = request.get_json(silent=True) or {}
    topic = str(data.get("topic") or "").strip()
    sections = sections_from(data)
    if not topic or not sections:
        return jsonify({"success": False, "error": "A topic and script are required"}), 400
    requested = data.get("renderer") or os.environ.get("AUTOTUBE_RENDERER", "moviepy")
    if requested not in ("moviepy", "remotion"):
        return jsonify({"success": False, "error": "Unknown renderer"}), 400
    output = Path("/videos") / (
        "short_" + datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid4().hex[:6] + ".mp4")
    output.parent.mkdir(parents=True, exist_ok=True)
    remotion_file = Path("/videos") / (".autotube_" + uuid4().hex + ".mp4")
    warnings = []
    demo_file = None
    if data.get("demoFile"):
        name = Path(str(data["demoFile"]).replace("\\", "/")).name
        candidate = Path("/assets/demos") / name
        if candidate.is_file():
            demo_file = candidate
        else:
            warnings.append("Requested screen recording was not found in assets/demos.")
    try:
        demo_scene = int(data.get("demoScene", 1))
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            narration, silent = temp / "narration.wav", temp / "silent.mp4"
            specs, counts = [], []
            with wave.open(str(narration), "wb") as track:
                for index, text in enumerate(sections):
                    speech = temp / f"speech_{index}.wav"
                    synthesize(text, speech)
                    append_scene_audio(speech, track, counts, index == 0)
                    words = word_times(speech, warnings)
                    specs.append(scene_spec(text, topic, " ".join(sections), index, counts[-1], words))
            actual = requested
            if demo_file and 0 <= demo_scene < len(specs):
                actual = "moviepy"
                if requested == "remotion":
                    warnings.append("Screen recordings use the MoviePy renderer.")
            elif demo_file:
                warnings.append("demoScene is outside the scene range; recording was skipped.")
                demo_file = None
            if actual == "remotion":
                try:
                    response = requests.post("http://remotion:3000/render", json={
                        "scenes": specs, "outputFile": remotion_file.name}, timeout=1800)
                    response.raise_for_status()
                    silent = remotion_file
                except Exception as exc:
                    warnings.append("Remotion unavailable; used MoviePy: " + str(exc))
                    actual = "moviepy"
            if actual == "moviepy":
                write_moviepy(specs, silent, demo_file, demo_scene)
            mux(silent, narration, output, sum(counts) / FPS, data.get("music", True))
        return jsonify({"success": True, "videoPath": str(output),
                        "renderer": actual, "warnings": warnings})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc), "warnings": warnings}), 500
    finally:
        remotion_file.unlink(missing_ok=True)


app.view_functions["generate_synced"] = generate_pro

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False, threaded=True)
