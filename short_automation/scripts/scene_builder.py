"""Plan and preview sourced, scene-specific illustrations before rendering."""
import base64
import html
import io
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import requests
from flask import jsonify, request
from PIL import Image, ImageDraw, ImageFont, ImageOps
from topic_research import ask_ollama
from article_image_search import article_image_pages, query_api
from vector_storyboard import create_vector, make_review_card

COMMONS = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "AutoTubeSceneBuilder/1.0 (local educational video production)"}
ROOT = Path("/videos/scene_plans")
ASSETS = Path("/assets/story")
_commons_search_unavailable_until = 0.0
CAMERAS = {
    "push": [(1.00, 0, 0), (1.035, 0, 0), (1.07, 0, 0)],
    "pull": [(1.07, 0, 0), (1.035, 0, 0), (1.00, 0, 0)],
    "panLeft": [(1.05, 8, 0), (1.05, 0, 0), (1.05, -8, 0)],
    "panRight": [(1.05, -8, 0), (1.05, 0, 0), (1.05, 8, 0)],
    "static": [(1.00, 0, 0)] * 3,
}

PLAN_PROMPT = """You are a visual director planning accurate educational illustrations.
For each supplied scene, identify the specific visible subject and what must be visible
to explain its narration. Return JSON {"scenes":[{"index":0,"subject":"...",
"searchQuery":"short Wikimedia Commons image search terms",
"articleTitle":"exact relevant English Wikipedia article title",
"mustShow":["..."],"avoid":["..."],"camera":"push|pull|panLeft|panRight|static",
"direction":"concise visual instruction for a single still image"}]}.
Keep scene indices and order exactly as supplied. Search for a single concrete subject
or diagram, using specific names when known. Choose a photograph or illustration that
actually depicts the subject. Avoid inventing species, anatomy, historical details or
labels. If the narration is abstract, use a clear relevant diagram. Each scene uses one
still image with camera motion. Do not request actions impossible in a still image."""

def clean(value):
    return html.unescape(re.sub(r"<[^>]+>", "", str(value or ""))).strip()

def metadata_value(meta, key):
    return clean((meta.get(key) or {}).get("value", ""))

def license_allowed(name):
    return bool(re.fullmatch(r"(?:Public domain|CC0(?: 1\.0)?|CC BY (?:1\.0|2\.0|2\.5|3\.0|4\.0))",
                             name, re.I))

def commons_candidates(query):
    global _commons_search_unavailable_until
    if time.monotonic() < _commons_search_unavailable_until:
        return []
    params = {"action": "query", "generator": "search", "gsrsearch": query,
              "gsrnamespace": 6, "gsrlimit": 5, "prop": "imageinfo",
              "iiprop": "url|mime|thumbmime|extmetadata", "iiurlwidth": 1000,
              "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist|Restrictions",
              "format": "json", "formatversion": 2}
    try:
        data = query_api(COMMONS, params)
    except (ValueError, requests.RequestException):
        _commons_search_unavailable_until = time.monotonic() + 120
        return []
    pages = sorted(data.get("query", {}).get("pages", []), key=lambda p: p.get("index", 999))
    return licensed_candidates(pages)

def licensed_candidates(pages):
    candidates = []
    for page in pages:
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        meta = info.get("extmetadata") or {}
        license_name = metadata_value(meta, "LicenseShortName")
        raster = info.get("mime") in ("image/jpeg", "image/png", "image/webp")
        svg_thumbnail = info.get("mime") == "image/svg+xml" and info.get("thumburl")
        if (not (raster or svg_thumbnail)
                or not license_allowed(license_name) or metadata_value(meta, "Restrictions")):
            continue
        url = info.get("thumburl") or info.get("url")
        if not url or not info.get("descriptionurl"):
            continue
        candidates.append({"title": page.get("title", ""), "url": url,
                           "sourceUrl": info["descriptionurl"], "license": license_name,
                           "licenseUrl": metadata_value(meta, "LicenseUrl"),
                           "artist": metadata_value(meta, "Artist")[:500]})
    return candidates

def fetch_image(url):
    for attempt in range(4):
        with requests.get(url, headers=HEADERS, timeout=45, stream=True) as response:
            if response.status_code == 429:
                try:
                    delay = float(response.headers.get("Retry-After", 0))
                except (TypeError, ValueError):
                    delay = 0
            else:
                response.raise_for_status()
                data = bytearray()
                for chunk in response.iter_content(65536):
                    data.extend(chunk)
                    if len(data) > 12 * 1024 * 1024:
                        raise ValueError("Image exceeds 12 MB.")
                return bytes(data)
        if attempt < 3:
            time.sleep(min(90, max(delay, (3, 10, 25)[attempt])))
    raise RuntimeError("Wikimedia image downloads are rate limited. Try again later.")

def image_bytes(raw):
    with Image.open(io.BytesIO(raw)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((1200, 1200))
        out = io.BytesIO()
        image.save(out, "JPEG", quality=86, optimize=True)
        return out.getvalue()

def verify_image(raw, scene, direction):
    import os
    base = os.environ.get("AUTOTUBE_OLLAMA_URL", "http://ollama:11434").rstrip("/")
    model = os.environ.get("AUTOTUBE_VISION_MODEL", "qwen2.5vl:3b")
    response = requests.post(base + "/api/chat", json={"model": model, "stream": False,
        "format": "json", "messages": [{"role": "user",
        "images": [base64.b64encode(raw).decode("ascii")],
        "content": "Evaluate whether this image accurately depicts the specific subject for this "
                   "narration. Return JSON matchScore (0-100), reason, mismatch. "
                   "Penalize generic, incorrect or unrelated images. Narration: " + scene +
                   " Required subject: " + direction}]}, timeout=900)
    response.raise_for_status()
    return json.loads(response.json()["message"]["content"])

def local_image(name):
    if Path(name).name != name or "/" in name or "\\" in name:
        raise ValueError("sceneImages must contain filenames in assets/story.")
    path = ASSETS / name
    if path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or not path.is_file():
        raise ValueError("Missing scene image: " + name)
    return image_bytes(path.read_bytes()), {"title": name, "license": "User supplied",
                                            "sourceUrl": "", "artist": "", "licenseUrl": ""}

def make_keyframes(camera):
    return [{"at": at, "zoom": z, "x": x, "y": y}
            for at, (z, x, y) in zip((0, .5, 1), CAMERAS[camera])]

def font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()

def preview_sheet(entries, folder):
    # Three representative camera positions per scene. Final motion interpolates every frame.
    sheet = Image.new("RGB", (960, len(entries) * 300), "#121c2b")
    draw = ImageDraw.Draw(sheet)
    for row, entry in enumerate(entries):
        source = Image.open(folder / entry["asset"]).convert("RGB")
        draw.text((12, row * 300 + 5), str(row + 1) + ". " + entry["subject"][:95],
                  font=font(18), fill="white")
        for col, key in enumerate(entry["keyframes"]):
            x, y = 12 + col * 318, row * 300 + 35
            tile = Image.new("RGB", (306, 225), "#243349")
            fitted = ImageOps.contain(source, (306, 225))
            scale = key["zoom"]
            fitted = fitted.resize((round(fitted.width * scale), round(fitted.height * scale)))
            tile.paste(fitted, ((306 - fitted.width) // 2 + round(key["x"] * .56),
                                (225 - fitted.height) // 2 + round(key["y"] * .44)))
            sheet.paste(tile, (x, y))
            draw.text((x, y + 228), str(round(key["at"] * 100)) + "%", font=font(13), fill="#b9d8ef")
        draw.text((12, row * 300 + 278), entry["camera"] + " | " +
                  entry["direction"][:112], font=font(14), fill="#b9d8ef")
        source.close()
    sheet.save(folder / "preview.jpg", quality=85)

def build_plan(settings):
    payload = settings.get("videoPayload") or {}
    scenes = payload.get("scenes")
    if not isinstance(scenes, list) or not 3 <= len(scenes) <= 10:
        raise ValueError("Provide a valid videoPayload with 3 to 10 scenes.")
    requested = [x.strip() for x in str(settings.get("sceneImages") or "").split(",") if x.strip()]
    if requested and len(requested) != len(scenes):
        raise ValueError("sceneImages must list one filename per scene, in order.")
    plan = ask_ollama(PLAN_PROMPT, {"topic": payload.get("topic"),
        "referenceTechniques": settings.get("referenceAnalysis") or {},
        "scenes": [{"index": i, "narration": s.get("narration", "")}
                   for i, s in enumerate(scenes)]}, temperature=.2, predict=2200)
    directions = plan.get("scenes")
    if not isinstance(directions, list) or len(directions) != len(scenes):
        raise ValueError("Scene planner returned an incomplete plan. Run again.")
    plan_id = uuid4().hex
    folder = ROOT / plan_id
    folder.mkdir(parents=True, exist_ok=False)
    entries = []
    used_sources = set()
    for i, (scene, direction) in enumerate(zip(scenes, directions)):
        if not isinstance(direction, dict) or direction.get("index") != i:
            raise ValueError("Scene planner returned incorrect scene order.")
        subject = str(direction.get("subject") or "").strip()[:120]
        query = str(direction.get("searchQuery") or "").strip()[:140]
        if not subject or not query:
            raise ValueError("Scene planner omitted a subject or image search.")
        camera = direction.get("camera") if direction.get("camera") in CAMERAS else "static"
        match = None
        if requested:
            raw, credit = local_image(requested[i])
            if settings.get("verifyImages"):
                match = verify_image(raw, scene.get("narration", ""), subject)
                if int(match.get("matchScore", 0)) < 70:
                    raise ValueError("Supplied image did not pass review for scene " + str(i + 1))
        else:
            try:
                candidates = commons_candidates(query)
            except (requests.RequestException, ValueError):
                candidates = []
            if not candidates:
                try:
                    candidates = licensed_candidates(article_image_pages(
                        query, str(direction.get("articleTitle") or "").strip()))
                except (requests.RequestException, ValueError):
                    candidates = []
            raw = credit = None
            for candidate in [c for c in candidates if c["sourceUrl"] not in used_sources][:2]:
                try:
                    image = image_bytes(fetch_image(candidate["url"]))
                except (ValueError, OSError, RuntimeError, requests.RequestException):
                    continue
                review = verify_image(image, scene.get("narration", ""), subject) if settings.get("verifyImages") else None
                if review and int(review.get("matchScore", 0)) < 70:
                    continue
                raw, credit, match = image, candidate, review
                break
            if raw is None:
                try:
                    illustration = create_vector(subject, str(direction.get("direction") or ""),
                                               direction.get("mustShow") or [])
                    kind = "AI-generated vector illustration"
                except (ValueError, TypeError, KeyError, requests.RequestException):
                    illustration = make_review_card(subject, direction.get("mustShow") or [])
                    kind = "Storyboard review card - replace before publishing"
                buffer = io.BytesIO()
                illustration.save(buffer, format="JPEG", quality=90)
                raw = buffer.getvalue()
                credit = {"title": kind, "artist": "AutoTube local renderer", "license": "",
                          "licenseUrl": "", "sourceUrl": ""}
                match = {"requiresReview": True, "type": kind}
        if credit.get("sourceUrl"):
            used_sources.add(credit["sourceUrl"])
        asset = "scene_" + str(i) + ".jpg"
        (folder / asset).write_bytes(raw)
        entry = {"index": i, "subject": subject, "searchQuery": query, "camera": camera,
                 "direction": str(direction.get("direction") or "")[:350],
                 "mustShow": direction.get("mustShow", []), "avoid": direction.get("avoid", []),
                 "keyframes": make_keyframes(camera), "asset": asset, "credit": credit,
                 "imageReview": match, "narration": scene.get("narration", "")}
        entries.append(entry)
        scene["sceneAsset"] = plan_id + "/" + asset
        scene["visualPlan"] = {"keyframes": entry["keyframes"], "direction": entry["direction"]}
    credits = []
    for entry in entries:
        c = entry["credit"]
        credits.append(" | ".join(str(c.get(k) or "") for k in
                                  ("title", "artist", "license", "licenseUrl", "sourceUrl")))
    payload["description"] = str(payload.get("description") or "") + "\n\nVisual credits\n" + "\n".join(credits) + "\nImages resized and animated with camera movement."
    report = {"planId": plan_id, "createdAt": datetime.now(timezone.utc).isoformat(),
              "topic": payload.get("topic"), "scenes": entries, "videoPayload": payload,
              "previewPath": str(folder / "preview.jpg"),
              "note": "Review the images and facts before rendering. Camera keyframes are normalized."}
    preview_sheet(entries, folder)
    (folder / "plan.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return {k: v for k, v in report.items() if k != "videoPayload"}

def load_plan(plan_id):
    if not re.fullmatch(r"[a-f0-9]{32}", str(plan_id)):
        raise ValueError("Enter the 32-character planId from Build Scene Plan.")
    path = ROOT / plan_id / "plan.json"
    if not path.is_file():
        raise ValueError("Scene plan not found.")
    return json.loads(path.read_text(encoding="utf-8"))["videoPayload"]

def register_scene_builder(app):
    @app.route("/scene-plans", methods=["POST"])
    def create_scene_plan():
        try:
            return jsonify({"success": True, **build_plan(request.get_json(silent=True) or {})})
        except (ValueError, TypeError, FileNotFoundError) as exc:
            return jsonify({"success": False, "error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"success": False, "error": str(exc)}), 500

    @app.route("/scene-plans/load", methods=["POST"])
    def load_scene_plan():
        try:
            return jsonify(load_plan((request.get_json(silent=True) or {}).get("planId")))
        except (ValueError, FileNotFoundError) as exc:
            return jsonify({"success": False, "error": str(exc)}), 400
