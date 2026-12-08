"""Translation module for LingoSphere using Google Translate's public JSON endpoint."""

from typing import Any

import requests

GOOGLE_TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"
REQUEST_TIMEOUT = 10
MAX_QUERY_CHARS = 500
AUTO_DETECT_ALIASES = {"auto", "auto-detect", "auto detect"}

SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "en",
    "ta": "ta",
    "hi": "hi",
    "te": "te",
    "ml": "ml",
    "kn": "kn",
    "fr": "fr",
    "de": "de",
    "es": "es",
    "ja": "ja",
    "zh": "zh-CN",
    "zh-cn": "zh-CN",
    "zh-hans": "zh-CN",
    "zh-tw": "zh-TW",
    "ar": "ar",
}


class TranslationError(Exception):
    """Raised when a translation request fails."""


def _map_language_code(code: str) -> str:
    """Map an app language code to the Google Translate code."""
    normalized = code.strip().lower()
    if normalized not in SUPPORTED_LANGUAGES:
        raise TranslationError(f"Unsupported language code: '{code.strip()}'.")
    return SUPPORTED_LANGUAGES[normalized]


def translate_text(text: str, source_language: str, target_language: str) -> str:
    """Translate text from source_language to target_language.

    Args:
        text: The input text or paragraph to translate.
        source_language: Language code of the input text (e.g., "en"), or "auto"
            to detect the source language automatically.
        target_language: Language code for the translation (e.g., "ta").

    Returns:
        The translated text string.

    Raises:
        ValueError: If text or language codes are empty, not strings, or exceed 500 characters.
        TranslationError: If language codes are unsupported or the translation service fails.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text cannot be empty.")

    if (
        not isinstance(source_language, str)
        or not source_language.strip()
        or not isinstance(target_language, str)
        or not target_language.strip()
    ):
        raise ValueError("Source and target language codes must be non-empty strings.")

    cleaned_text = text.strip()
    if len(cleaned_text) > MAX_QUERY_CHARS:
        raise ValueError(
            f"Input text exceeds the {MAX_QUERY_CHARS}-character limit "
            f"({len(cleaned_text)} characters provided)."
        )

    target_code = _map_language_code(target_language)
    raw_source = source_language.strip()
    source_code = (
        "auto"
        if raw_source.lower() in AUTO_DETECT_ALIASES
        else _map_language_code(raw_source)
    )

    if source_code != "auto" and source_code.lower() == target_code.lower():
        return cleaned_text

    params = {
        "client": "gtx",
        "sl": source_code,
        "tl": target_code,
        "dt": "t",
        "q": cleaned_text,
    }

    try:
        response = requests.get(
            GOOGLE_TRANSLATE_URL,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
    except requests.exceptions.Timeout as exc:
        raise TranslationError(
            "The translation request timed out. Please try again."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise TranslationError(
            "Unable to connect to the translation service. Please check your internet connection."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise TranslationError(
            f"A network error occurred while translating: {exc}"
        ) from exc

    if response.status_code == 429:
        raise TranslationError(
            "The translation service rate limit was reached. Please wait a moment and try again."
        )
    if response.status_code == 400:
        raise TranslationError("Invalid or unsupported translation request.")
    if not response.ok:
        raise TranslationError(
            f"Translation service returned an HTTP error ({response.status_code})."
        )

    try:
        data: Any = response.json()
    except ValueError as exc:
        raise TranslationError(
            "Received an invalid JSON response from the translation service."
        ) from exc

    if not isinstance(data, list) or not data or not isinstance(data[0], list):
        raise TranslationError("Unexpected response format from the translation service.")

    segments = [
        segment[0]
        for segment in data[0]
        if isinstance(segment, (list, tuple)) and segment and isinstance(segment[0], str)
    ]
    translated_text = "".join(segments).strip()

    if not translated_text:
        raise TranslationError("No translated text was returned by the translation service.")

    return translated_text
