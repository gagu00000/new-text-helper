# Text Helper — Streamlit App

A Streamlit-based dashboard to upload, preview, and edit `.txt` files. It supports two modes:

- **Read mode:** Preview and transform text only (no saving).
- **Append mode:** Add extra content and download a new file with a timestamp.

## 📦 Features
- Upload only `.txt` files.
- Preview first 20 lines with line, word, and character count.
- Perform string operations: uppercase, lowercase, strip, replace, count.
- Editable text area.
- Append new text and download processed file with a timestamp.
- Auto-creates `text_utils.py` helper file if missing.

## 🚀 How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the app:
   ```bash
   streamlit run app.py
   ```

3. Upload a `.txt` file and use the dashboard.

## 🧾 Requirements
See `requirements.txt`

## 💡 Notes
- The app auto-generates `text_utils.py` at runtime if not found.
- Works perfectly on **Streamlit Cloud**, **VS Code**, or **local environments**.
