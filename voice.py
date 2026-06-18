"""Voice I/O for Sidhu PersonaAI.

Two responsibilities:
  - transcribe(audio_bytes) -> str   (ears: speech -> text, via OpenAI Whisper)
  - speak(text) -> bytes             (mouth: text -> audio, via a TTS provider)

The TTS provider is selected via the TTS_PROVIDER env var so you can swap
ElevenLabs <-> HeyGen <-> (future: Coqui) without touching app.py.

ELI5: this file is the "ears and mouth" of Sidhu. The brain (persona_ai.py)
and the face (app.py) don't care HOW sound becomes text or vice versa --
they just call transcribe() and speak().
"""
from __future__ import annotations

import io
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_openai_client = OpenAI()


# ---------- EARS: Speech-to-Text ----------
def transcribe(audio_bytes: bytes, filename: str = "input.wav") -> str:
    """Convert recorded audio bytes into text using OpenAI Whisper."""
    buf = io.BytesIO(audio_bytes)
    buf.name = filename  # Whisper SDK uses .name to infer format
    result = _openai_client.audio.transcriptions.create(
        model="whisper-1",
        file=buf,
    )
    return result.text


# ---------- MOUTH: Text-to-Speech ----------
def speak(text: str) -> bytes:
    """Convert text into Sidhu-voiced audio bytes (MP3).

    Picks provider based on TTS_PROVIDER env var:
      - "elevenlabs" (default)
      - "heygen"
      - "openai" (fallback voice, not cloned -- useful before you have a clone)
    """
    provider = os.getenv("TTS_PROVIDER", "openai").lower()
    if provider == "elevenlabs":
        return _speak_elevenlabs(text)
    if provider == "heygen":
        return _speak_heygen(text)
    return _speak_openai_fallback(text)


def _speak_elevenlabs(text: str) -> bytes:
    """ElevenLabs TTS. Requires ELEVENLABS_API_KEY and SIDHU_VOICE_ID."""
    from elevenlabs.client import ElevenLabs

    api_key = os.environ["ELEVENLABS_API_KEY"]
    voice_id = os.environ["SIDHU_VOICE_ID"]
    client = ElevenLabs(api_key=api_key)
    audio_stream = client.text_to_speech.convert(
        voice_id=voice_id,
        model_id="eleven_multilingual_v2",
        text=text,
        output_format="mp3_44100_128",
    )
    return b"".join(audio_stream)


def _speak_heygen(text: str) -> bytes:
    """HeyGen voice-only TTS. Requires HEYGEN_API_KEY and HEYGEN_VOICE_ID.

    NOTE: HeyGen's pure-audio endpoint is only on paid API tiers. If this
    fails with 401/403, your plan likely doesn't expose the voice API --
    switch TTS_PROVIDER to elevenlabs.
    """
    import requests

    api_key = os.environ["HEYGEN_API_KEY"]
    voice_id = os.environ["HEYGEN_VOICE_ID"]
    resp = requests.post(
        "https://api.heygen.com/v1/voice.generate",
        headers={"X-Api-Key": api_key, "Content-Type": "application/json"},
        json={"voice_id": voice_id, "input_text": text},
        timeout=60,
    )
    resp.raise_for_status()
    # HeyGen returns a URL to the generated audio; fetch it.
    audio_url = resp.json()["data"]["audio_url"]
    return requests.get(audio_url, timeout=60).content


def _speak_openai_fallback(text: str) -> bytes:
    """OpenAI TTS as a non-cloned fallback so the app works before you
    have a Sidhu voice clone set up. Voice 'onyx' is the deepest available."""
    result = _openai_client.audio.speech.create(
        model="tts-1",
        voice="onyx",
        input=text,
    )
    return result.content
