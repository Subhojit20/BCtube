"""Find Commons-licensed images through English Wikipedia article files."""
import re
import threading
import time
import requests

WIKI = "https://en.wikipedia.org/w/api.php"
COMMONS = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "AutoTubeSceneBuilder/1.0 (local educational video production)"}
_request_lock = threading.Lock()
_last_request = 0.0

def query_api(endpoint, params):
    global _last_request
    for attempt in range(4):
        with _request_lock:
            delay = 1.2 - (time.monotonic() - _last_request)
            if delay > 0:
                time.sleep(delay)
            response = requests.get(endpoint, params=params, headers=HEADERS, timeout=35)
            _last_request = time.monotonic()
        if response.status_code != 429:
            break
        try:
            delay = float(response.headers.get("Retry-After", 0))
        except (TypeError, ValueError):
            delay = 0
        if attempt < 3:
            time.sleep(min(90, max(delay, (3, 10, 25)[attempt])))
    response.raise_for_status()
    data = response.json()
    if data.get("error"):
        raise ValueError(str(data["error"].get("info") or "MediaWiki request failed"))
    return data

def tokens(text):
    words = set(re.findall(r"[a-z]{4,}", text.lower()))
    return {w[:-1] if w.endswith("s") else w for w in words} - {
        "with", "from", "that", "this", "image", "photo", "illustration"}

def article_image_pages(search, article_title=""):
    base = {"action": "query", "prop": "pageimages|images", "piprop": "name",
            "imlimit": 30, "format": "json", "formatversion": 2, "redirects": 1}
    pages = []
    if article_title:
        data = query_api(WIKI, {**base, "titles": article_title[:160]})
        pages.extend(data.get("query", {}).get("pages", []))
    try:
        data = query_api(WIKI, {**base, "generator": "search", "gsrsearch": search,
                                "gsrlimit": 5})
        pages.extend(sorted(data.get("query", {}).get("pages", []),
                            key=lambda p: p.get("index", 999)))
    except (requests.RequestException, ValueError):
        if not pages:
            raise
    words = tokens(search + " " + article_title)
    ranked = {}
    for order, page in enumerate(pages):
        if page.get("missing"):
            continue
        title = page.get("title", "")
        lead = page.get("pageimage", "")
        files = [x.get("title", "") for x in page.get("images", [])]
        if lead:
            files.insert(0, "File:" + lead)
        for file in files:
            if not re.search(r"\.(?:jpe?g|png|webp|svg)$", file, re.I):
                continue
            if re.search(r"\b(logo|icon|flag|symbol|patch|badge|commons|wikidata|ambox)\b", file, re.I):
                continue
            overlap = len(words & tokens(file))
            title_overlap = len(words & tokens(title))
            is_lead = bool(lead and file.replace("File:", "").replace(" ", "_") == lead.replace(" ", "_"))
            exact = bool(article_title and title.lower() == article_title.lower())
            if not overlap and not (is_lead and (exact or title_overlap >= 2)):
                continue
            score = 4 * overlap + 2 * title_overlap + 3 * is_lead + 3 * exact - order * .1
            ranked[file] = max(ranked.get(file, -100), score)
    files = sorted(ranked, key=ranked.get, reverse=True)[:20]
    if not files:
        return []
    data = query_api(COMMONS, {"action": "query", "titles": "|".join(files),
        "prop": "imageinfo", "iiprop": "url|mime|thumbmime|extmetadata", "iiurlwidth": 1000,
        "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist|Restrictions",
        "format": "json", "formatversion": 2})
    by_title = {p.get("title", "").replace("_", " ").lower(): p
                for p in data.get("query", {}).get("pages", [])}
    return [by_title[f.replace("_", " ").lower()] for f in files
            if f.replace("_", " ").lower() in by_title]
