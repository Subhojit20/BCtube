# Phase 1: hosted models within a Rs 4,000/month budget

Defaults change nothing: LLM stays local Ollama, voice stays local Piper,
API spend stays Rs 0. Hosted models are opt-in via `.env`.

## What changed

- `scripts/autotube_llm.py` (new): provider selection
  (`AUTOTUBE_LLM_PROVIDER=ollama|openrouter`), Ollama fallback, per-call
  cost recording to `/videos/cost_ledger.jsonl`, and a hard monthly budget
  stop (`AUTOTUBE_MONTHLY_BUDGET_INR`, default 4000).
- `scripts/topic_research.py`: drafting/scoring/scene planning now go
  through the provider module. Function name `ask_ollama` kept so
  `scene_builder.py` imports keep working.
- `scripts/video_api_piper.py`: optional ElevenLabs Flash TTS
  (`AUTOTUBE_TTS_PROVIDER=elevenlabs`) with Piper fallback. Budget
  refusals stop the run instead of silently spending.
- Scene Review workflow: `verifyImages` is now `true`, so the local
  vision model checks illustration relevance before you review previews.
  Re-import this workflow JSON in n8n after pulling.
- `docker-compose.override.yml`: passes the new variables to the Python
  service. `.env.example` documents them (names only, no keys).

## Enable hosted models (optional)

1. Get an OpenRouter API key (openrouter.ai) and set a spend limit there.
2. Optionally get an ElevenLabs API key + voice ID.
3. In `short_automation/.env` on your PC only (never commit this file):

   ```
   AUTOTUBE_LLM_PROVIDER=openrouter
   OPENROUTER_API_KEY=your-key-here
   AUTOTUBE_TTS_PROVIDER=elevenlabs
   ELEVENLABS_API_KEY=your-key-here
   ELEVENLABS_VOICE_ID=your-voice-id
   AUTOTUBE_MONTHLY_BUDGET_INR=4000
   ```

4. Restart: `docker compose up -d --build python`
5. Test small first: Scene Review with count = 1, review the preview,
   render one approved plan, then check `/videos/cost_ledger.jsonl`.

## Expected cost

- LLM (Gemini 2.5 Flash class via OpenRouter): a few paise per script.
- Voice (ElevenLabs Flash, ~600 chars/video): roughly Rs 2-3 per video.
- Rendering (Remotion) and research sources (Wikipedia/PubMed): Rs 0.

Daily videos should stay far below the Rs 4,000 cap; the ledger and the
hard stop exist so a looping batch can never surprise you.
