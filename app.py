"""Streamlit frontend for Sidhu Paaji PersonaAI.

Run with:
    streamlit run app.py

Architecture (ELI5):
  - persona_ai.py = BRAIN  (decides what to say)
  - voice.py      = SENSES (ears + mouth)
  - app.py        = FACE   (what the user sees + clicks)
"""
import streamlit as st

from persona_ai import get_sidhu_reply
from voice import speak, transcribe

# ---------- Page setup ----------
st.set_page_config(page_title="Sidhu Paaji PersonaAI", page_icon="🎤", layout="centered")
st.title("🎤 Sidhu Paaji PersonaAI")
st.caption("Oye guru! Type or talk -- shayari guaranteed. *AI voice -- not the real Navjot Singh Sidhu.*")

# ---------- Session state ----------
# `history` is the LLM-facing chat log (user/assistant turns only, no system).
# Streamlit reruns the whole script on every interaction, so we persist state here.
if "history" not in st.session_state:
    st.session_state.history = []

# ---------- Sidebar controls ----------
with st.sidebar:
    st.subheader("Settings")
    voice_on = st.toggle("🔊 Speak replies", value=True,
                         help="Generate audio for Sidhu's reply via TTS.")
    if st.button("🧹 Clear chat"):
        st.session_state.history = []
        st.rerun()

    st.divider()
    st.markdown(
        "**Mic input (v3):** install `streamlit-mic-recorder` then a mic "
        "button will appear below the chat. Without it, text chat still works."
    )

# ---------- Render existing chat ----------
for turn in st.session_state.history:
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])
        if turn["role"] == "assistant" and turn.get("audio"):
            st.audio(turn["audio"], format="audio/mp3", autoplay=False)


# ---------- Helper: full one-shot turn ----------
def handle_user_message(user_text: str) -> None:
    """Append user msg, get Sidhu reply, optionally synthesize audio, rerender."""
    st.session_state.history.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    with st.chat_message("assistant"):
        with st.spinner("Sidhu paaji soch rahe hain..."):
            # Brain only needs role+content -- strip any extra keys (like 'audio').
            llm_history = [{"role": t["role"], "content": t["content"]}
                           for t in st.session_state.history]
            reply = get_sidhu_reply(llm_history)
        st.markdown(reply)

        audio_bytes = None
        if voice_on:
            try:
                with st.spinner("🔊 Sidhu paaji bol rahe hain..."):
                    audio_bytes = speak(reply)
                st.audio(audio_bytes, format="audio/mp3", autoplay=True)
            except Exception as e:
                st.warning(f"Voice generation failed: {e}")

    st.session_state.history.append(
        {"role": "assistant", "content": reply, "audio": audio_bytes}
    )


# ---------- Voice input (optional, only if package installed) ----------
try:
    from streamlit_mic_recorder import mic_recorder

    audio = mic_recorder(
        start_prompt="🎤 Talk to Sidhu paaji",
        stop_prompt="⏹ Stop",
        just_once=True,
        use_container_width=True,
        key="mic",
    )
    if audio and audio.get("bytes"):
        with st.spinner("Sun raha hoon..."):
            user_text = transcribe(audio["bytes"])
        if user_text.strip():
            handle_user_message(user_text)
except ImportError:
    pass  # mic not installed -- text-only mode

# ---------- Text input ----------
if user_text := st.chat_input("Sat sri akaal paaji..."):
    handle_user_message(user_text)
