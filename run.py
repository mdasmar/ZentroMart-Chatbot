import os

import streamlit as st
from src.voice import TTS, transcribe_recording

st.set_page_config(page_title="ZentroMart Assistant", page_icon="🛍️", layout="centered")
st.title("ZentroMart Assistant")
st.divider()

required = ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT_NAME")
if not all(os.getenv(name) for name in required):
    st.error("Azure OpenAI configuration is incomplete. Check the service environment.")
    st.stop()

state = st.session_state
state.setdefault("msg_history", [])
state.setdefault("messages", [])
state.setdefault("recording_id", 0)


def take_recording():
    key = f"voice_{state.recording_id}"
    if state.get(key) is not None:
        state.pending = state[key]
        state.recording_id += 1


voice_enabled = bool(os.getenv("GNANI_API_KEY"))
if voice_enabled:
    st.audio_input("Record a question", key=f"voice_{state.recording_id}", on_change=take_recording)
else:
    st.info("Voice is unavailable. You can still type a question.")

for msg in state.msg_history:
    with st.chat_message(msg["role"]):
        st.text(msg["content"])

question = st.chat_input("Type your question here...")
recording = state.pop("pending", None)
if recording is not None:
    try:
        with st.spinner("Transcribing..."):
            question = transcribe_recording(recording)
        if not question:
            st.warning("I didn't catch that. Please record again.")
    except Exception:
        st.error("Transcription failed. Try recording again or type your question.")

if question:
    state.msg_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.text(question)

    with st.spinner("Thinking..."):
        try:
            from src.retreiver import respond

            result = respond(question, state.messages)
        except Exception as exc:
            print(f"Chat failed ({type(exc).__name__})")
            st.error("Could not complete the request. Check the index and Azure configuration.")
            st.stop()

    state.messages = result["messages"]
    answer = result["answer"]
    state.msg_history.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.text(answer)
        if voice_enabled:
            try:
                st.audio(TTS(answer), format="audio/wav", autoplay=True)
            except Exception:
                st.warning("Speech synthesis is unavailable. The text reply is above.")
