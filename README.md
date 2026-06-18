# Sidhu Paaji PersonaAI 🎤

An interactive chatbot in the persona of **Navjot Singh Sidhu** -- shayari, "Thoko taali!", and all. Optional voice input/output.

## Architecture (the 3-layer mental model)

| Layer    | File             | Responsibility                          |
|----------|------------------|------------------------------------------|
| Brain    | `persona_ai.py`  | LLM call + Sidhu system prompt           |
| Senses   | `voice.py`       | Speech-to-text (Whisper) + TTS (Sidhu)   |
| Face     | `app.py`         | Streamlit chat UI                        |

**Key takeaway:** swap any layer without touching the others. Want Next.js instead of Streamlit? Rewrite only `app.py`. Want HeyGen instead of ElevenLabs? Flip `TTS_PROVIDER` in `.env`.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env       # then fill in your keys
```

## Run

**Web app (recommended):**
```powershell
streamlit run app.py
```

**Original CLI:**
```powershell
python persona_ai.py
```

## Voice setup ladder

1. **No clone yet** -> leave `TTS_PROVIDER=openai`. You'll hear a generic deep voice. Useful for testing the pipeline.
2. **ElevenLabs clone** -> clone Sidhu's voice on elevenlabs.io (free tier: 1 min sample). Set `TTS_PROVIDER=elevenlabs`, fill `ELEVENLABS_API_KEY` and `SIDHU_VOICE_ID`.
3. **HeyGen clone** -> requires HeyGen API-tier plan. Set `TTS_PROVIDER=heygen`.

## Ethics

This is a **personal learning project**. Public deployment of cloned celebrity voices is legally and ethically dicey. The app shows an "AI voice -- not the real Navjot Singh Sidhu" disclaimer; keep it. Don't publish clips that could deceive people.
