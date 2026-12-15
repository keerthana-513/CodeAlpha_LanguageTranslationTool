"""CodeAlpha AI Internship - Task 1: Language Translation Tool"""
import io
import time

import streamlit as st
from deep_translator import GoogleTranslator, MyMemoryTranslator
from gtts import gTTS


def translate_text(text, source, target):
    """Try Google Translate (with retries), then fall back to MyMemory."""
    last_error = None
    for attempt in range(3):
        try:
            return GoogleTranslator(source=source, target=target).translate(text)
        except Exception as e:  # rate limit, network error, etc.
            last_error = e
            time.sleep(1.5 * (attempt + 1))
    try:
        return MyMemoryTranslator(source=source, target=target).translate(text)
    except Exception:
        raise last_error

st.set_page_config(page_title="Language Translation Tool", page_icon="🌐")
st.title("🌐 Language Translation Tool")
st.caption("CodeAlpha AI Internship - Task 1")

# {"english": "en", "tamil": "ta", ...}
LANGUAGES = GoogleTranslator().get_supported_languages(as_dict=True)
names = sorted(LANGUAGES.keys())

col1, col2 = st.columns(2)
with col1:
    source_name = st.selectbox(
        "From", ["auto-detect"] + names, index=0
    )
with col2:
    default_target = names.index("tamil") if "tamil" in names else 0
    target_name = st.selectbox("To", names, index=default_target)

text = st.text_area("Enter text", height=150, placeholder="Type or paste text here...")

if st.button("Translate", type="primary"):
    if not text.strip():
        st.warning("Please enter some text to translate.")
    else:
        source = "auto" if source_name == "auto-detect" else LANGUAGES[source_name]
        target = LANGUAGES[target_name]
        try:
            with st.spinner("Translating..."):
                result = translate_text(text, source, target)
            st.session_state["result"] = result
            st.session_state["target"] = target
        except Exception as e:  # network errors, text too long, etc.
            st.error(f"Translation failed: {e}")

if "result" in st.session_state:
    st.subheader("Translation")
    # st.code shows a built-in copy button in the top-right corner
    st.code(st.session_state["result"], language=None, wrap_lines=True)

    if st.button("🔊 Listen"):
        try:
            audio = io.BytesIO()
            gTTS(st.session_state["result"], lang=st.session_state["target"]).write_to_fp(audio)
            st.audio(audio.getvalue(), format="audio/mp3")
        except Exception as e:
            st.error(f"Text-to-speech not available for this language: {e}")
