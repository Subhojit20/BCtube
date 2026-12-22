"""Storyboard renderer for AutoTube. Existing Pro requests remain supported."""
import base64
import io
import json
import re
import tempfile
import wave
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import requests
from flask import jsonify, request

from video_api_pro import app, generate_pro, mux, word_times, FPS
from video_api_piper import synthesize, append_scene_audio
from video_review import review_video, register_review
from topic_research import register_research
from reference_story import register_reference_story
from scene_builder import register_scene_builder

KINDS = {"timeline", "comparison", "creature", "anatomy", "process", "reveal"}
MIN_LABELS = {"timeline": 2, "comparison": 2, "creature": 0,
              "anatomy": 1, "process": 2, "reveal": 0}
MAX_LABELS = {"timeline": 4, "comparison": 2, "creature": 2,
              "anatomy": 3, "process": 4, "reveal": 3}

def prepare_scenes(raw, topic, category, visual_style="cinematic"):
    if not isinstance(raw, list) or not 3 <= len(raw) <= 10:
        raise ValueError("Provide 3 to 10 storyboard scenes.")
    prepared = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError("Each scene must be an object.")
        narration = str(item.get("narration") or "").strip()
        headline = str(item.get("headline") or "").strip()
        visual = str(item.get("visual") or "reveal").removeprefix("story_")
        labels = item.get("labels") or []
        if not narration or len(narration.split()) > 45 or not headline:
            raise ValueError(f"Scene {index+1} needs a headline and 1–45 narration words.")
        if visual not in KINDS or not isinstance(labels, list):
            raise ValueError(f"Scene {index+1} has an invalid visual or labels.")
        labels = [str(x).strip()[:28] for x in labels if str(x).strip()]
        if len(labels) < MIN_LABELS[visual]:
            raise ValueError(f"Scene {index+1} needs more labels for {visual}.")
        prepared.append({"index": index, "topic": topic[:100], "category": category[:24],
                         "text": narration, "headline": headline[:52],
                         "kind": "story_" + visual, "labels": labels[:MAX_LABELS[visual]],
                         "visualStyle": visual_style if visual_style in ("diagram", "cinematic", "stickman") else "cinematic",
                         "action": item.get("action") if item.get("action") in ("walk", "point", "explain", "think", "surprise", "shrug", "rest") else "",
                         "setting": item.get("setting") if item.get("setting") in ("archive", "city", "lab", "ocean", "clinic", "abstract") else "abstract",
                         "shot": item.get("shot") if item.get("shot") in ("wide", "close", "detail") else "wide",
                         "prop": item.get("prop") if item.get("prop") in ("airplane", "book", "brain", "fish", "jellyfish", "octopus", "heart", "chart", "clock", "building", "network", "object") else "object",
                         "creatureType": item.get("creatureType") if item.get("creatureType") in ("fish", "octopus", "jellyfish") else "fish"})
        asset = item.get("sceneAsset")
        visual_plan = item.get("visualPlan")
        if asset or visual_plan:
            if (not isinstance(asset, str) or not re.fullmatch(r"[a-f0-9]{32}/scene_[0-9]{1,2}\.jpg", asset)
                    or not isinstance(visual_plan, dict)):
                raise ValueError("Invalid scene plan asset.")
            prepared[-1].update({"sceneAsset": asset, "visualPlan": visual_plan})
    return prepared


def load_images(value):
    from PIL import Image, ImageOps
    if not value:
        return []
    names = [x.strip() for x in str(value).split(",") if x.strip()]
    if len(names) > 3:
        raise ValueError("Use up to three image files.")
    images = []
    for name in names:
        if "/" in name or "\\" in name or Path(name).suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            raise ValueError("Image files must be simple JPG, PNG or WebP filenames.")
        source = Path("/assets/story") / name
        if not source.is_file():
            raise ValueError("Image not found in assets/story: " + name)
        with Image.open(source) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((900, 900))
            buffer = io.BytesIO()
            image.save(buffer, format="JPEG", quality=70, optimize=True)
        if buffer.tell() > 350_000:
            raise ValueError("Image is too large after conversion: " + name)
        images.append("data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii"))
    return images
def run_review(output, metadata, scenes=None, enabled=True):
    if not enabled:
        return None
    try:
        report, review_path = review_video(output, metadata, scenes)
        return {"status": report["status"], "score": report["score"], "scale": 100,
                "reportPath": str(review_path),
                "suggestedHook": report.get("editorial", {}).get("suggested_hook"),
                "improvements": report.get("editorial", {}).get("improvements", [])}
    except Exception as exc:
        return {"status": "failed", "score": None, "error": str(exc)}

def generate_story():
    data = request.get_json(silent=True) or {}
    if "scenes" not in data:
        response = app.make_response(generate_pro())
        payload = response.get_json(silent=True) or {}
        if payload.get("success") and payload.get("videoPath"):
            payload["review"] = run_review(Path(payload["videoPath"]), {"topic": data.get("topic", "")},
                                           enabled=data.get("review", True))
            return jsonify(payload)
        return response
    topic = str(data.get("topic") or "").strip()
    category = str(data.get("category") or "Story").strip()
    if not topic:
        return jsonify({"success": False, "error": "A topic is required."}), 400
    try:
        scenes = prepare_scenes(data["scenes"], topic, category, data.get("visualStyle", "cinematic"))
        images = load_images(data.get("imageFiles"))
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    folder = Path("/videos")
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / ("story_" + datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid4().hex[:6] + ".mp4")
    silent = folder / (".autotube_" + uuid4().hex + ".mp4")
    warnings = []
    try:
        with tempfile.TemporaryDirectory() as tmp:
            temp = Path(tmp)
            narration = temp / "narration.wav"
            counts = []
            with wave.open(str(narration), "wb") as track:
                for scene in scenes:
                    speech = temp / ("speech_" + str(scene["index"]) + ".wav")
                    synthesize(scene["text"], speech)
                    append_scene_audio(speech, track, counts, not counts)
                    scene["frames"] = counts[-1]
                    scene["words"] = word_times(speech, warnings)
            response = requests.post("http://remotion:3000/render", json={
                "scenes": scenes, "outputFile": silent.name, "images": images}, timeout=1800)
            response.raise_for_status()
            mux(silent, narration, output, sum(counts) / FPS, data.get("music", True))
        metadata = {"topic": topic, "category": category, "title": data.get("title", topic),
                    "description": data.get("description", ""), "researchNotes": data.get("researchNotes", ""),
                    "imageFiles": data.get("imageFiles", ""), "scenes": data["scenes"], "warnings": warnings}
        output.with_suffix(".json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        review_summary = run_review(output, metadata, scenes, data.get("review", True))
        return jsonify({"success": True, "videoPath": str(output), "renderer": "remotion",
                        "review": review_summary,
                        "title": data.get("title", topic), "warnings": warnings})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc), "warnings": warnings,
                        "hint": "Rebuild and start the remotion and python services."}), 500
    finally:
        silent.unlink(missing_ok=True)

app.view_functions["generate_synced"] = generate_story
register_review(app)
register_research(app)

register_reference_story(app)
register_scene_builder(app)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False, threaded=True)
