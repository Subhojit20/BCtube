"""LLM provider selection and API cost guardrails for AutoTube.

Default behaviour is unchanged: local Ollama, no API spend. Set
AUTOTUBE_LLM_PROVIDER=openrouter plus OPENROUTER_API_KEY in .env to use a
hosted model for drafting/scoring/scene planning, with Ollama as fallback.

Every paid call is recorded in /videos/cost_ledger.jsonl and refused once
the monthly budget (AUTOTUBE_MONTHLY_BUDGET_INR, default 4000) is reached.
"""
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

import requests

_lock = threading.Lock()
LEDGER = Path(os.environ.get("AUTOTUBE_COST_LEDGER", "/videos/cost_ledger.jsonl"))


def _budget_inr():
    return float(os.environ.get("AUTOTUBE_MONTHLY_BUDGET_INR", "4000"))


def _usd_inr():
    return float(os.environ.get("AUTOTUBE_USD_INR", "90"))


def month_spend_inr():
    """Total recorded API spend for the current calendar month, in INR."""
    if not LEDGER.exists():
        return 0.0
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    total = 0.0
    for line in LEDGER.read_text(encoding="utf-8", errors="ignore").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if str(entry.get("at", "")).startswith(month):
            total += float(entry.get("inr", 0) or 0)
    return total


def check_budget(estimated_inr=0.0):
    spent = month_spend_inr()
    if spent + estimated_inr > _budget_inr():
        raise RuntimeError(
            "AutoTube monthly API budget reached: spent Rs %.2f of Rs %.2f. "
            "Raise AUTOTUBE_MONTHLY_BUDGET_INR in .env or wait for next month."
            % (spent, _budget_inr()))
    return spent


def record_cost(kind, usd, meta=None):
    entry = {"at": datetime.now(timezone.utc).isoformat(), "kind": kind,
             "usd": round(float(usd), 6), "inr": round(float(usd) * _usd_inr(), 4),
             "meta": meta or {}}
    with _lock:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with LEDGER.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def _parse_json(raw):
    raw = raw.strip()
    fence = chr(96) * 3
    return json.loads(raw.removeprefix(fence + "json").removeprefix(fence)
                      .removesuffix(fence).strip())


def _ask_ollama(system, payload, temperature, predict):
    base = os.environ.get("AUTOTUBE_OLLAMA_URL", "http://ollama:11434").rstrip("/")
    model = os.environ.get("AUTOTUBE_RESEARCH_MODEL", "llama3.1:8b")
    r = requests.post(base + "/api/chat", json={
        "model": model, "stream": False, "format": "json",
        "options": {"temperature": temperature, "num_ctx": 4096,
                    "num_predict": predict},
        "messages": [{"role": "system", "content": system},
                     {"role": "user",
                      "content": json.dumps(payload, ensure_ascii=False)}]},
        timeout=900)
    r.raise_for_status()
    return _parse_json(r.json()["message"]["content"])


def _ask_openrouter(system, payload, temperature, predict):
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is not set in .env")
    model = os.environ.get("AUTOTUBE_OPENROUTER_MODEL",
                           "google/gemini-2.5-flash")
    # Prices per 1M tokens; override in .env if you change model.
    price_in = float(os.environ.get("AUTOTUBE_LLM_PRICE_IN_PER_1M", "0.15"))
    price_out = float(os.environ.get("AUTOTUBE_LLM_PRICE_OUT_PER_1M", "0.60"))
    user = json.dumps(payload, ensure_ascii=False)
    est_in = (len(system) + len(user)) / 4
    est_usd = (est_in * price_in + predict * price_out) / 1_000_000
    check_budget(est_usd * _usd_inr())
    r = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": "Bearer " + key,
                 "Content-Type": "application/json"},
        json={"model": model, "temperature": temperature,
              "max_tokens": predict,
              "response_format": {"type": "json_object"},
              "messages": [{"role": "system", "content": system},
                           {"role": "user", "content": user}]},
        timeout=300)
    r.raise_for_status()
    data = r.json()
    usage = data.get("usage") or {}
    tokens_in = usage.get("prompt_tokens", est_in)
    tokens_out = usage.get("completion_tokens", predict)
    usd = (tokens_in * price_in + tokens_out * price_out) / 1_000_000
    record_cost("llm", usd, {"provider": "openrouter", "model": model,
                             "tokensIn": tokens_in, "tokensOut": tokens_out})
    return _parse_json(data["choices"][0]["message"]["content"])


def ask_llm(system, payload, temperature=.3, predict=1800):
    """Ask the configured LLM for a JSON reply.

    Provider comes from AUTOTUBE_LLM_PROVIDER (ollama | openrouter).
    OpenRouter failures fall back to local Ollama unless
    AUTOTUBE_LLM_FALLBACK_OLLAMA=false. Budget refusals never fall back
    silently to a paid retry; they raise so the run stops visibly.
    """
    provider = os.environ.get("AUTOTUBE_LLM_PROVIDER", "ollama").strip().lower()
    if provider != "openrouter":
        return _ask_ollama(system, payload, temperature, predict)
    try:
        return _ask_openrouter(system, payload, temperature, predict)
    except RuntimeError:
        raise
    except Exception:
        if os.environ.get("AUTOTUBE_LLM_FALLBACK_OLLAMA", "true").lower() == "false":
            raise
        return _ask_ollama(system, payload, temperature, predict)
