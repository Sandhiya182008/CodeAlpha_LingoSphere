"""Mocked unit tests for the Google Translate public endpoint backend."""

import unittest
from unittest.mock import Mock, patch

import requests

from src.translator import (
    GOOGLE_TRANSLATE_URL,
    MAX_QUERY_CHARS,
    TranslationError,
    translate_text,
)


class TestTranslator(unittest.TestCase):
    """Unit tests covering validation, language codes, paragraphs, and errors."""

    def test_empty_input_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            translate_text("   ", "en", "ta")

    def test_empty_language_code_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            translate_text("Hello", "", "ta")

    def test_input_exceeding_max_chars_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            translate_text("a" * (MAX_QUERY_CHARS + 1), "en", "ta")

    def test_same_source_and_target_returns_cleaned_text_without_api_call(self) -> None:
        with patch("src.translator.requests.get") as mock_get:
            result = translate_text("  Hello world  ", "en", "EN")
        self.assertEqual(result, "Hello world")
        mock_get.assert_not_called()

    def test_unsupported_language_raises_translation_error(self) -> None:
        with self.assertRaises(TranslationError):
            translate_text("Hello", "en", "xx")

    def test_explicit_source_translation_success(self) -> None:
        mock_response = Mock(ok=True, status_code=200)
        mock_response.json.return_value = [
            [["நீங்கள் சாப்பிட்டீர்களா?", "Did you eat?", None, None, 10]],
            None,
            "en",
        ]

        with patch("src.translator.requests.get", return_value=mock_response) as mock_get:
            result = translate_text("Did you eat?", "en", "ta")

        self.assertEqual(result, "நீங்கள் சாப்பிட்டீர்களா?")
        mock_get.assert_called_once_with(
            GOOGLE_TRANSLATE_URL,
            params={
                "client": "gtx",
                "sl": "en",
                "tl": "ta",
                "dt": "t",
                "q": "Did you eat?",
            },
            timeout=10,
        )

    def test_paragraph_translation_joins_all_segments(self) -> None:
        mock_response = Mock(ok=True, status_code=200)
        mock_response.json.return_value = [
            [
                ["வணக்கம். ", "Hello. ", None, None, 1],
                ["நீங்கள் எப்படி இருக்கிறீர்கள்?", "How are you?", None, None, 1],
            ],
            None,
            "en",
        ]

        with patch("src.translator.requests.get", return_value=mock_response):
            result = translate_text("Hello. How are you?", "en", "ta")

        self.assertEqual(result, "வணக்கம். நீங்கள் எப்படி இருக்கிறீர்கள்?")

    def test_auto_detect_passes_sl_auto(self) -> None:
        mock_response = Mock(ok=True, status_code=200)
        mock_response.json.return_value = [
            [["Hello", "Bonjour", None, None, 1]],
            None,
            "fr",
        ]

        with patch("src.translator.requests.get", return_value=mock_response) as mock_get:
            result = translate_text("Bonjour", "auto", "en")

        self.assertEqual(result, "Hello")
        self.assertEqual(mock_get.call_args.kwargs["params"]["sl"], "auto")
        self.assertEqual(mock_get.call_args.kwargs["params"]["tl"], "en")

    def test_chinese_code_preserved_as_zh_cn(self) -> None:
        mock_response = Mock(ok=True, status_code=200)
        mock_response.json.return_value = [[["早上好", "Good morning"]]]

        with patch("src.translator.requests.get", return_value=mock_response) as mock_get:
            result = translate_text("Good morning", "en", "zh-cn")

        self.assertEqual(result, "早上好")
        self.assertEqual(mock_get.call_args.kwargs["params"]["tl"], "zh-CN")

    def test_rate_limit_raises_translation_error(self) -> None:
        mock_response = Mock(ok=False, status_code=429)

        with patch("src.translator.requests.get", return_value=mock_response):
            with self.assertRaises(TranslationError) as ctx:
                translate_text("Hello", "en", "ta")
        self.assertIn("rate limit", str(ctx.exception).lower())

    def test_http_error_raises_translation_error(self) -> None:
        mock_response = Mock(ok=False, status_code=503)

        with patch("src.translator.requests.get", return_value=mock_response):
            with self.assertRaises(TranslationError):
                translate_text("Hello", "en", "ta")

    def test_timeout_raises_translation_error(self) -> None:
        with patch("src.translator.requests.get", side_effect=requests.exceptions.Timeout):
            with self.assertRaises(TranslationError) as ctx:
                translate_text("Hello", "en", "ta")
        self.assertIn("timed out", str(ctx.exception).lower())

    def test_network_error_raises_translation_error(self) -> None:
        with patch(
            "src.translator.requests.get",
            side_effect=requests.exceptions.ConnectionError,
        ):
            with self.assertRaises(TranslationError) as ctx:
                translate_text("Hello", "en", "ta")
        self.assertIn("connect", str(ctx.exception).lower())

    def test_invalid_json_raises_translation_error(self) -> None:
        mock_response = Mock(ok=True, status_code=200)
        mock_response.json.side_effect = ValueError("Invalid JSON")

        with patch("src.translator.requests.get", return_value=mock_response):
            with self.assertRaises(TranslationError):
                translate_text("Hello", "en", "ta")

    def test_unexpected_payload_raises_translation_error(self) -> None:
        mock_response = Mock(ok=True, status_code=200)
        mock_response.json.return_value = {"unexpected": "shape"}

        with patch("src.translator.requests.get", return_value=mock_response):
            with self.assertRaises(TranslationError):
                translate_text("Hello", "en", "ta")


if __name__ == "__main__":
    unittest.main()
