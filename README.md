# **LingoSphere – Multilingual Language Translation Tool**

## **🌐 Live Demo**

**Try LingoSphere here:** [Launch LingoSphere](https://lingosphere-92jg.onrender.com/)

LingoSphere is a multilingual language translation tool built using Python and Streamlit, supporting translation across 12 languages. It integrates Google Translate to provide fast and convenient text translation with support for sentences and paragraphs.


> **Note:** LingoSphere does **not** use a custom-trained machine learning model. It connects to Google's public translation endpoint (`https://translate.googleapis.com/translate_a/single`), requires an active internet connection, and enforces a **500-character limit** per translation request.

---

## 1. Project Overview

LingoSphere was created as **CodeAlpha AI Internship – Task 1** to demonstrate how to build a structured, modular Python translation application with a responsive web interface, automatic source-language detection, input validation, and clear error handling—without requiring API keys or complex account setup.

---

## 2. Objectives

- Build a clean, accessible multilingual translation interface using Streamlit.
- Separate UI presentation (`app.py`) from translation backend logic (`src/translator.py`).
- Support 12 widely used languages along with automatic source-language detection.
- Handle empty input, character limits, unsupported language codes, timeouts, rate limits, and network errors gracefully.
- Validate core backend behavior with automated unit tests.

---

## 3. Features

- **12 Supported Languages + Auto Detect:** Translate between 12 languages with inline SVG flag icons in both dropdown selectors.
- **Automatic Source-Language Detection:** Detects non-Latin scripts via Unicode ranges and common Latin-script languages (English, French, German, Spanish) using lexical and diacritic cues before translating (`translate_text()` also supports `sl="auto"`).
- **Balanced Dual-Pane Workspace:** Side-by-side source input and translated output panels with a one-click **Swap (`⇄`)** button.
- **500-Character Input Guard & Live Counter:** Enforces a maximum of **500 characters** in both the UI (`max_chars=500`) and backend (`MAX_QUERY_CHARS = 500`) with a live character counter.
- **Copy & Clear Controls:** One-click **Copy translation** clipboard button and **Clear** button to reset the workspace.
- **Graceful Error Handling:** Displays clear messages for empty input, ambiguous auto-detection, unsupported language codes, HTTP `429` rate limits, request timeouts (`10s`), and offline/network failures.

---

## 4. Supported 12 Languages

| Language | Code | Script / Region |
| :--- | :--- | :--- |
| English | `en` | Latin |
| Tamil | `ta` | Tamil |
| Hindi | `hi` | Devanagari |
| Telugu | `te` | Telugu |
| Malayalam | `ml` | Malayalam |
| Kannada | `kn` | Kannada |
| French | `fr` | Latin |
| German | `de` | Latin |
| Spanish | `es` | Latin |
| Japanese | `ja` | Kana / Kanji |
| Chinese (Simplified) | `zh-CN` | Han (Simplified) |
| Arabic | `ar` | Arabic |

---

## 5. Technologies Used

- **Python** (3.10+ / tested on Python 3.12)
- **Streamlit** (`streamlit==1.68.0`) – Web UI, layout, session state, and custom components
- **Requests** (`requests==2.34.2`) – HTTP client for translation API calls
- **Google Translate Public Endpoint** (`https://translate.googleapis.com/translate_a/single`) – Live translation backend (internet connection required)

---

## 6. Project Folder Structure

```text
CodeAlpha_LingoSphere/
├── .streamlit/
│   └── config.toml          # Streamlit light theme colors, typography, and spacing
├── src/
│   ├── __init__.py          # Package marker
│   └── translator.py        # Translation logic, validation, and error handling
├── tests/
│   └── test_translator.py   # Mocked unit tests for src/translator.py
├── .gitignore               # Ignores virtual environments, cache files, and .env
├── app.py                   # Streamlit user interface
├── README.md                # Project documentation
└── requirements.txt         # Project Python dependencies
```

---

## 7. Installation Instructions

1. **Clone or open the project folder:**
   ```powershell
   cd CodeAlpha_LingoSphere
   ```

2. **Create and activate a virtual environment (if not already active):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(On macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`)*

3. **Install the required dependencies:**
   ```powershell
   python -m pip install -r requirements.txt
   ```

---

## 8. How to Run the Application

Make sure you have an active internet connection, then start the Streamlit server from the project root:

```powershell
python -m streamlit run app.py
```

Streamlit will start locally (typically at `http://localhost:8501`) and open the LingoSphere interface in your browser.

---

## 9. How the Translation Process Works

1. **User Input & Validation (`app.py`):**
   - The user selects a source language (or **Auto Detect**) and a target language, then enters up to **500 characters** in the source text box.
   - If **Auto Detect** is selected, `detect_source_language()` in `app.py` identifies the language from Unicode script ranges or Latin-script cues.
2. **Backend Request (`src/translator.py`):**
   - `app.py` calls `translate_text(text, source_language, target_language)`.
   - `translate_text()` verifies that the text and language codes are non-empty, enforces the **500-character limit** (`MAX_QUERY_CHARS = 500`), maps the language codes, and returns early if source and target languages match.
   - It sends an HTTP `GET` request (with a `10`-second timeout) to Google's public translation endpoint (`https://translate.googleapis.com/translate_a/single?client=gtx&sl=...&tl=...&dt=t&q=...`).
   - Multi-sentence or paragraph responses are reconstructed by joining all translated text segments returned in the JSON payload.
3. **Result & Error Display (`app.py`):**
   - The translated text appears in the **Translation** panel with a **Copy translation** button.
   - Any validation or network/API failures (`ValueError`, `TranslationError`) are shown as clear alerts in the UI.

---

## 10. Testing Details

The backend module includes **15 mocked unit tests** in `tests/test_translator.py` using Python's built-in `unittest` framework (no live network requests are made during unit tests):

- Empty text and empty language code rejection (`ValueError`)
- Over-500-character input rejection (`ValueError`)
- Same-source-and-target short-circuit (skips HTTP request)
- Unsupported language code handling (`TranslationError`)
- Explicit source translation and `zh-CN` mapping
- Multi-segment paragraph translation joining
- Automatic detection (`sl="auto"`) parameter passing
- HTTP `429` rate limit, non-2xx HTTP error, timeout, connection error, invalid JSON, and unexpected payload handling (`TranslationError`)

Run the unit test suite with:

```powershell
python -m unittest discover -s tests -v
```
