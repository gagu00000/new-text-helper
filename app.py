# app.py
"""
Streamlit Text Helper App
- Allows upload of .txt files only
- Read / Append modes
- Preview first 20 lines + stats
- String tools (uppercase, lowercase, strip, replace, count)
- Append mode: add extra text and download edited .txt with timestamp

If text_utils.py is not present, this app will create it on first run
so you only need to keep three files in your repo (app.py, README.md, requirements.txt).
"""

from pathlib import Path
import importlib
import sys
import io
from datetime import datetime
import streamlit as st

# ---------------------------
# Ensure helper module exists
# ---------------------------
HELPER_PATH = Path("text_utils.py")
HELPER_TEMPLATE = '''"""
text_utils.py
Pure string-processing helper functions for Text Helper app.
All functions are pure: input -> output.
"""

def to_upper(text: str) -> str:
    return text.upper()

def to_lower(text: str) -> str:
    return text.lower()

def strip_text(text: str) -> str:
    return text.strip()

def replace_text(text: str, old: str, new: str) -> str:
    if not old:
        return text
    return text.replace(old, new)

def count_substring(text: str, sub: str) -> int:
    if not sub:
        return 0
    return text.count(sub)
'''

if not HELPER_PATH.exists():
    with open(HELPER_PATH, "w", encoding="utf-8") as f:
        f.write(HELPER_TEMPLATE)

# Import the helper module (reload if already loaded)
import text_utils
importlib.reload(text_utils)

# ---------------------------
# Helper (UI-local) helpers
# ---------------------------
def read_text_from_uploaded(uploaded_file) -> str:
    try:
        raw = uploaded_file.read()
        text = raw.decode("utf-8")
    except Exception:
        try:
            text = raw.decode("latin-1")
        except Exception:
            text = raw.decode("utf-8", errors="ignore")
    return text

def preview_lines(text: str, n: int = 20):
    lines = text.splitlines()
    preview = lines[:n]
    return preview, lines

def make_stats(lines_all: list, full_text: str):
    line_count = len(lines_all)
    word_count = sum(len(line.split()) for line in lines_all)
    char_count = len(full_text)
    return line_count, word_count, char_count

def timestamp_now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ---------------------------
# Streamlit UI
# ---------------------------
st.set_page_config(page_title="Text Helper", layout="centered", initial_sidebar_state="expanded")
st.title("📄 Text Helper — Streamlit")
st.write("Upload a .txt file, preview it, apply string operations, and (optionally) save the edited file.")

# Sidebar: Mode selector
mode = st.sidebar.radio("Open mode", ["Read", "Append"])
st.sidebar.markdown(
    "- **Read**: view & transform preview only. Saving is disabled.\n"
    "- **Append**: you can add extra text and save as a new file."
)

# File uploader
uploaded_file = st.file_uploader("Upload a .txt file", type=["txt"], accept_multiple_files=False)

if "current_text" not in st.session_state:
    st.session_state.current_text = ""
if "last_filename" not in st.session_state:
    st.session_state.last_filename = ""

if uploaded_file is None:
    st.info("Please upload a .txt file to begin.")
    st.session_state.current_text = ""
else:
    filename = Path(uploaded_file.name).name
    suffix = Path(filename).suffix.lower()
    if suffix != ".txt":
        st.error("Only .txt files are supported.")
        st.session_state.current_text = ""
    else:
        raw_text = read_text_from_uploaded(uploaded_file)
        if st.session_state.last_filename != filename:
            st.session_state.current_text = raw_text
            st.session_state.last_filename = filename

if st.session_state.current_text:
    text = st.session_state.current_text

    preview, full_lines = preview_lines(text, n=20)
    st.subheader("Preview (first 20 lines)")
    st.code("\n".join(preview), language="text")
    line_count, word_count, char_count = make_stats(full_lines, text)
    st.metric("Lines", line_count)
    st.metric("Words", word_count)
    st.metric("Characters", char_count)

    st.subheader("String tools")
    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button("UPPERCASE"):
            st.session_state.current_text = text_utils.to_upper(st.session_state.current_text)
            st.experimental_rerun()

        if st.button("lowercase"):
            st.session_state.current_text = text_utils.to_lower(st.session_state.current_text)
            st.experimental_rerun()

        if st.button("strip"):
            st.session_state.current_text = text_utils.strip_text(st.session_state.current_text)
            st.experimental_rerun()

    with col2:
        st.markdown("**Replace**")
        replace_cols = st.columns([1, 1])
        old = replace_cols[0].text_input("old", key="replace_old")
        new = replace_cols[1].text_input("new", key="replace_new")
        if st.button("Apply replace"):
            st.session_state.current_text = text_utils.replace_text(st.session_state.current_text, old, new)
            st.experimental_rerun()

        st.markdown("**Count substring**")
        sub = st.text_input("substring to count", key="count_sub")
        if st.button("Count"):
            count_result = text_utils.count_substring(st.session_state.current_text, sub)
            st.success(f"'{sub}' appears {count_result} times in the current text.")

    st.write("---")
    st.subheader("Current text (editable preview)")
    st.text_area("Edit text (this updates the in-memory text)", value=st.session_state.current_text, height=250, key="editable_area")

    st.session_state.current_text = st.session_state.editable_area

    st.write("---")
    st.subheader("Save (Append mode only)")
    if mode == "Read":
        st.info("Saving is disabled in Read mode.")
    else:
        extra_text = st.text_area("Extra text to append (this will be added at the end of the processed text)", height=120)
        save_btn = st.button("Create downloadable edited .txt file")
        if save_btn:
            final_lines = [st.session_state.current_text.rstrip("\n")]
            if extra_text.strip():
                final_lines.append("\n" + extra_text.rstrip("\n"))
            final_lines.append(f"\n\nProcessed on: {timestamp_now()}")
            final_text = "\n".join(final_lines)

            download_bytes = final_text.encode("utf-8")
            out_filename = f"{Path(st.session_state.last_filename).stem}_edited.txt"

            st.success("File ready — click the download button below.")
            st.download_button(label="Download edited file", data=download_bytes, file_name=out_filename, mime="text/plain")
else:
    if uploaded_file is None:
        st.write("No file uploaded yet.")
    else:
        st.write("Upload a valid .txt file to use the tools.")

st.write("---")
st.caption("Built with ♥ using Streamlit. Follow the README to run locally.")
