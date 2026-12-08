"""LingoSphere – Multilingual Language Translation Tool (Streamlit UI)."""

import re

import streamlit as st

from src.translator import MAX_QUERY_CHARS, TranslationError, translate_text

st.set_page_config(
    page_title="LingoSphere",
    page_icon=":material/translate:",
    layout="wide",
)

AUTO_DETECT_OPTION = "Auto Detect"

LANGUAGES: dict[str, str] = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi",
    "Telugu": "te",
    "Malayalam": "ml",
    "Kannada": "kn",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Japanese": "ja",
    "Chinese": "zh-CN",
    "Arabic": "ar",
}

LANGUAGE_DISPLAY_META: dict[str, tuple[str, str, str]] = {
    "English": ("gb", "EN", "English"),
    "Tamil": ("in", "TA", "Tamil · தமிழ்"),
    "Hindi": ("in", "HI", "Hindi · हिन्दी"),
    "Telugu": ("in", "TE", "Telugu · తెలుగు"),
    "Malayalam": ("in", "ML", "Malayalam · മലയാളം"),
    "Kannada": ("in", "KN", "Kannada · ಕನ್ನಡ"),
    "French": ("fr", "FR", "French · Français"),
    "German": ("de", "DE", "German · Deutsch"),
    "Spanish": ("es", "ES", "Spanish · Español"),
    "Japanese": ("jp", "JA", "Japanese · 日本語"),
    "Chinese": ("cn", "ZH", "Chinese · 中文"),
    "Arabic": ("sa", "AR", "Arabic · العربية"),
}

SCRIPT_RANGES: tuple[tuple[str, int, int], ...] = (
    ("Tamil", 0x0B80, 0x0BFF),
    ("Hindi", 0x0900, 0x097F),
    ("Telugu", 0x0C00, 0x0C7F),
    ("Malayalam", 0x0D00, 0x0D7F),
    ("Kannada", 0x0C80, 0x0CFF),
    ("Arabic", 0x0600, 0x06FF),
    ("Arabic", 0x0750, 0x077F),
    ("Arabic", 0x08A0, 0x08FF),
)

LATIN_STOPWORDS: dict[str, set[str]] = {
    "English": {
        "the", "and", "is", "are", "was", "were", "have", "has", "had",
        "you", "your", "this", "that", "for", "with", "not", "but", "from",
        "what", "where", "when", "who", "why", "how", "can", "will", "would",
        "could", "should", "hello", "hi", "please", "thank", "thanks", "good",
        "morning", "evening", "night", "today", "world", "am", "it", "in", "on",
        "to", "of", "my", "we", "they",
    },
    "French": {
        "le", "la", "les", "un", "une", "des", "et", "est", "sont", "dans",
        "pour", "pas", "que", "qui", "vous", "nous", "je", "tu", "il", "elle",
        "avec", "sur", "bonjour", "salut", "merci", "comment", "oui", "non",
        "monde", "très", "bien", "mais", "c", "j", "l", "d", "qu", "au", "aux",
        "ce", "cette", "mon", "ma", "mes", "bonsoir", "aujourd", "hui",
    },
    "German": {
        "der", "die", "das", "und", "ist", "sind", "ein", "eine", "nicht",
        "ich", "du", "wir", "sie", "er", "es", "mit", "auf", "für", "von",
        "zu", "hallo", "danke", "guten", "tag", "morgen", "abend", "welt",
        "wie", "geht", "ihnen", "ja", "nein", "bitte", "sehr", "gut", "aber",
        "auch", "haben", "hat", "was", "wer", "wo", "wann", "warum",
    },
    "Spanish": {
        "el", "la", "los", "las", "un", "una", "y", "es", "son", "en", "por",
        "para", "con", "no", "que", "qué", "como", "cómo", "hola", "gracias",
        "buenos", "días", "tardes", "noches", "mundo", "yo", "tú", "nosotros",
        "muy", "bien", "pero", "más", "dónde", "cuándo", "quién", "favor",
        "sí", "de", "del", "mi", "tu", "su", "está", "están",
    },
}

LATIN_SPECIAL_CHARS: dict[str, set[str]] = {
    "Spanish": set("¿¡ñÑáíóúÁÍÓÚ"),
    "German": set("ßäöüÄÖÜ"),
    "French": set("çÇœŒæÆàâèêëîïôùûÿÀÂÈÊËÎÏÔÙÛŸéÉ"),
}

_UI_POLISH_CSS = """
<style>
.st-key-app_shell {
  max-width: 940px;
  margin: 0 auto;
}

.st-key-header_bar h1 {
  letter-spacing: -0.025em;
  line-height: 1.2;
}

.st-key-source_lang_panel,
.st-key-target_lang_panel {
  background-color: #F7F8FE;
  border-color: #E7EBF8;
  border-radius: 0.875rem;
  box-shadow: 0 1px 3px rgba(15, 30, 70, 0.03), 0 4px 12px rgba(99, 102, 241, 0.04);
}

.st-key-source_card,
.st-key-target_card {
  background-color: #FFFFFF;
  border-color: #E6EAF6;
  border-radius: 1rem;
  box-shadow: 0 1px 3px rgba(15, 30, 70, 0.03), 0 10px 28px rgba(30, 58, 138, 0.05);
}

.st-key-translation_output_box {
  background-color: #FAFBFD;
  border-color: #EBEEF8;
  border-radius: 0.75rem;
}

.st-key-translation_empty_box {
  background-color: #FBFCFF;
  border-color: #E5E9F6;
  border-style: dashed;
  border-radius: 0.75rem;
}

.st-key-swap_btn button {
  background-color: #F4F6FD;
  border-color: #DCE3F5;
  color: #1E3A8A;
  font-size: 1.1rem;
  font-weight: 600;
  border-radius: 0.75rem;
  box-shadow: 0 1px 4px rgba(15, 30, 70, 0.04);
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.st-key-swap_btn button:hover:not(:disabled) {
  background-color: #EAEFFC;
  border-color: #B8C4EC;
  color: #1E3A8A;
}

.st-key-clear_btn button {
  background-color: #FFFFFF;
  border-color: #E2E7F5;
  color: #334155;
  font-weight: 500;
  border-radius: 0.6rem;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.st-key-clear_btn button:hover {
  background-color: #F4F6FD;
  border-color: #CBD5E1;
  color: #0F1E46;
}

.st-key-translate_btn button {
  font-weight: 600;
  letter-spacing: 0.01em;
  border-radius: 0.7rem;
  box-shadow: 0 2px 6px rgba(30, 58, 138, 0.16), 0 6px 18px rgba(30, 58, 138, 0.12);
  transition: transform 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;
}

.st-key-translate_btn button:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(30, 58, 138, 0.22), 0 10px 24px rgba(30, 58, 138, 0.16);
}
</style>
"""

_EMPTY_STATE_HTML = """
<div style="
  height: 174px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 0.75rem;
">
  <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#6366F1" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="margin-bottom: 0.6rem; opacity: 0.85;">
    <circle cx="12" cy="12" r="9.5"></circle>
    <path d="M2.5 12h19"></path>
    <path d="M12 2.5a14.5 14.5 0 0 1 0 19 14.5 14.5 0 0 1 0-19Z"></path>
  </svg>
  <div style="font-weight: 600; font-size: 0.92rem; color: #1E293B; margin-bottom: 0.2rem;">
    Translation appears here
  </div>
  <div style="font-size: 0.8rem; color: #64748B;">
    Enter text on the left and click Translate
  </div>
</div>
"""

_LANGUAGE_SELECT_HTML = """
<div class="lang-select-root">
  <label id="select-label" class="select-label"></label>
  <button id="select-trigger" type="button" class="select-trigger" aria-haspopup="listbox" aria-expanded="false">
    <span class="trigger-main">
      <span id="trigger-flag" class="flag-slot" aria-hidden="true"></span>
      <span id="trigger-text" class="trigger-text"></span>
    </span>
    <svg class="chevron" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <polyline points="6 9 12 15 18 9"></polyline>
    </svg>
  </button>
  <div id="select-menu" class="select-menu" role="listbox" hidden></div>
</div>
"""

_LANGUAGE_SELECT_CSS = """
.lang-select-root {
  position: relative;
  font-family: var(--st-font);
  width: 100%;
}

.select-label {
  display: block;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--st-text-color);
  margin-bottom: 0.375rem;
  line-height: 1.4;
}

.select-trigger {
  width: 100%;
  min-height: 40px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.45rem 0.75rem;
  background-color: #FFFFFF;
  color: var(--st-text-color);
  border: 1px solid #DCE3F5;
  border-radius: 0.625rem;
  font-family: var(--st-font);
  font-size: 0.92rem;
  font-weight: 500;
  line-height: 1.4;
  cursor: pointer;
  text-align: left;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.select-trigger:hover {
  border-color: #B8C4EC;
}

.select-trigger:focus-visible,
.select-trigger[aria-expanded="true"] {
  outline: none;
  border-color: var(--st-primary-color);
  box-shadow: 0 0 0 2px rgba(30, 58, 138, 0.14);
}

.trigger-main {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  min-width: 0;
  flex: 1;
}

.trigger-text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chevron {
  flex-shrink: 0;
  color: #64748B;
  transition: transform 0.15s ease;
}

.select-trigger[aria-expanded="true"] .chevron {
  transform: rotate(180deg);
}

.flag-slot {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.flag-svg {
  display: block;
  width: 20px;
  height: 14px;
  border-radius: 2.5px;
  box-shadow: 0 0 0 1px rgba(15, 30, 70, 0.14);
}

.globe-svg {
  display: block;
  width: 18px;
  height: 18px;
  color: #1E3A8A;
}

.select-menu {
  position: fixed;
  z-index: 99999;
  background-color: #FFFFFF;
  border: 1px solid #DCE3F5;
  border-radius: 0.75rem;
  box-shadow: 0 12px 30px rgba(15, 30, 70, 0.14);
  padding: 0.3rem;
  max-height: 290px;
  overflow-y: auto;
  box-sizing: border-box;
}

.select-menu[hidden] {
  display: none;
}

.select-option {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.48rem 0.6rem;
  border: none;
  border-radius: 0.5rem;
  background: transparent;
  color: var(--st-text-color);
  font-family: var(--st-font);
  font-size: 0.9rem;
  font-weight: 400;
  cursor: pointer;
  text-align: left;
  transition: background-color 0.12s ease;
}

.select-option:hover,
.select-option.is-focused {
  background-color: #F4F6FD;
}

.select-option.is-selected {
  background-color: #EEF2FF;
  color: #1E3A8A;
  font-weight: 600;
}

.option-main {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  min-width: 0;
}

.option-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.check-icon {
  flex-shrink: 0;
  color: #1E3A8A;
}
"""

_LANGUAGE_SELECT_JS = """
const FLAG_SVGS = {
  globe: `<svg class="globe-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19"/><path d="M12 2.5a14.5 14.5 0 0 1 0 19 14.5 14.5 0 0 1 0-19Z"/></svg>`,
  gb: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="20" height="14" fill="#012169"/><path d="M0 0L20 14M20 0L0 14" stroke="#FFF" stroke-width="2.6"/><path d="M0 0L20 14M20 0L0 14" stroke="#C8102E" stroke-width="1.3"/><path d="M10 0V14M0 7H20" stroke="#FFF" stroke-width="4.2"/><path d="M10 0V14M0 7H20" stroke="#C8102E" stroke-width="2.4"/></svg>`,
  in: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="20" height="4.67" y="0" fill="#FF9933"/><rect width="20" height="4.67" y="4.67" fill="#FFFFFF"/><rect width="20" height="4.67" y="9.33" fill="#138808"/><circle cx="10" cy="7" r="1.5" fill="none" stroke="#000080" stroke-width="0.65"/></svg>`,
  fr: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="6.67" height="14" x="0" fill="#0055A4"/><rect width="6.67" height="14" x="6.67" fill="#FFFFFF"/><rect width="6.67" height="14" x="13.33" fill="#EF4135"/></svg>`,
  de: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="20" height="4.67" y="0" fill="#111827"/><rect width="20" height="4.67" y="4.67" fill="#DD0000"/><rect width="20" height="4.67" y="9.33" fill="#FFCE00"/></svg>`,
  es: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="20" height="3.5" y="0" fill="#AA151B"/><rect width="20" height="7" y="3.5" fill="#F1BF00"/><rect width="20" height="3.5" y="10.5" fill="#AA151B"/><rect x="4.5" y="5.4" width="2" height="3.2" rx="0.4" fill="#AA151B"/></svg>`,
  jp: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="20" height="14" fill="#FFFFFF"/><circle cx="10" cy="7" r="3.6" fill="#BC002D"/></svg>`,
  cn: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="20" height="14" fill="#DE2910"/><polygon points="4.2,2.2 4.8,4 6.7,4 5.1,5.1 5.7,6.9 4.2,5.8 2.7,6.9 3.3,5.1 1.7,4 3.6,4" fill="#FFDE00"/><circle cx="7.9" cy="2.3" r="0.55" fill="#FFDE00"/><circle cx="8.9" cy="3.8" r="0.55" fill="#FFDE00"/><circle cx="8.9" cy="5.6" r="0.55" fill="#FFDE00"/><circle cx="7.8" cy="7" r="0.55" fill="#FFDE00"/></svg>`,
  sa: `<svg class="flag-svg" viewBox="0 0 20 14"><rect width="20" height="14" fill="#006C35"/><path d="M5.2 5.4H14.8M6.5 7.4H13.5" stroke="#FFFFFF" stroke-width="1.15" stroke-linecap="round"/><path d="M5.5 9.8H14.5" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round"/></svg>`,
};

const CHECK_SVG = `<svg class="check-icon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>`;

export default function (component) {
  const { data, parentElement, setStateValue } = component;
  const root = parentElement.querySelector(".lang-select-root");
  const labelEl = parentElement.querySelector("#select-label");
  const trigger = parentElement.querySelector("#select-trigger");
  const triggerFlag = parentElement.querySelector("#trigger-flag");
  const triggerText = parentElement.querySelector("#trigger-text");
  const menu = parentElement.querySelector("#select-menu");
  if (!root || !labelEl || !trigger || !triggerFlag || !triggerText || !menu) return;

  const options = Array.isArray(data?.options) ? data.options : [];
  let selectedValue = data?.value ?? (options[0]?.value || "");
  let isOpen = false;
  let focusedIndex = Math.max(0, options.findIndex((o) => o.value === selectedValue));

  labelEl.textContent = data?.label ?? "";

  const updateTriggerDisplay = (value) => {
    const matched = options.find((o) => o.value === value) || options[0];
    if (!matched) return;
    triggerFlag.innerHTML = FLAG_SVGS[matched.flag] || FLAG_SVGS.globe;
    triggerText.textContent = matched.label;
  };

  const positionMenu = () => {
    const rect = trigger.getBoundingClientRect();
    const spaceBelow = window.innerHeight - rect.bottom;
    const menuHeight = Math.min(290, options.length * 38 + 12);
    menu.style.width = `${rect.width}px`;
    menu.style.left = `${rect.left}px`;
    if (spaceBelow < menuHeight && rect.top > menuHeight) {
      menu.style.top = `${rect.top - menuHeight - 6}px`;
    } else {
      menu.style.top = `${rect.bottom + 6}px`;
    }
  };

  const renderOptions = () => {
    menu.replaceChildren();
    options.forEach((opt, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "select-option";
      btn.setAttribute("role", "option");
      btn.setAttribute("aria-selected", opt.value === selectedValue ? "true" : "false");
      if (opt.value === selectedValue) btn.classList.add("is-selected");
      if (idx === focusedIndex) btn.classList.add("is-focused");

      const main = document.createElement("span");
      main.className = "option-main";

      const flagSpan = document.createElement("span");
      flagSpan.className = "flag-slot";
      flagSpan.setAttribute("aria-hidden", "true");
      flagSpan.innerHTML = FLAG_SVGS[opt.flag] || FLAG_SVGS.globe;

      const textSpan = document.createElement("span");
      textSpan.className = "option-label";
      textSpan.textContent = opt.label;

      main.appendChild(flagSpan);
      main.appendChild(textSpan);
      btn.appendChild(main);

      if (opt.value === selectedValue) {
        const checkWrap = document.createElement("span");
        checkWrap.innerHTML = CHECK_SVG;
        btn.appendChild(checkWrap);
      }

      btn.onclick = (e) => {
        e.stopPropagation();
        selectOption(opt.value);
      };

      menu.appendChild(btn);
    });
  };

  const openMenu = () => {
    isOpen = true;
    focusedIndex = Math.max(0, options.findIndex((o) => o.value === selectedValue));
    renderOptions();
    positionMenu();
    menu.hidden = false;
    trigger.setAttribute("aria-expanded", "true");
  };

  const closeMenu = () => {
    if (!isOpen) return;
    isOpen = false;
    menu.hidden = true;
    trigger.setAttribute("aria-expanded", "false");
  };

  const selectOption = (nextVal) => {
    const changed = nextVal !== selectedValue;
    selectedValue = nextVal;
    updateTriggerDisplay(selectedValue);
    closeMenu();
    if (changed) {
      setStateValue("value", selectedValue);
    }
  };

  updateTriggerDisplay(selectedValue);

  trigger.onclick = (e) => {
    e.stopPropagation();
    if (isOpen) closeMenu();
    else openMenu();
  };

  trigger.onkeydown = (e) => {
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (!isOpen) {
        openMenu();
        return;
      }
      const delta = e.key === "ArrowDown" ? 1 : -1;
      focusedIndex = (focusedIndex + delta + options.length) % options.length;
      renderOptions();
    } else if (e.key === "Enter" || e.key === " ") {
      if (isOpen) {
        e.preventDefault();
        const opt = options[focusedIndex];
        if (opt) selectOption(opt.value);
      }
    } else if (e.key === "Escape") {
      closeMenu();
    }
  };

  const onPointerDown = (e) => {
    if (!isOpen) return;
    const path = typeof e.composedPath === "function" ? e.composedPath() : [];
    if (!path.includes(root)) {
      closeMenu();
    }
  };

  const onViewportChange = () => {
    if (isOpen) positionMenu();
  };

  document.addEventListener("pointerdown", onPointerDown, true);
  window.addEventListener("resize", onViewportChange);
  window.addEventListener("scroll", onViewportChange, true);

  return () => {
    document.removeEventListener("pointerdown", onPointerDown, true);
    window.removeEventListener("resize", onViewportChange);
    window.removeEventListener("scroll", onViewportChange, true);
  };
}
"""

_LANGUAGE_SELECT_COMPONENT = st.components.v2.component(
    "lingosphere_language_select",
    html=_LANGUAGE_SELECT_HTML,
    css=_LANGUAGE_SELECT_CSS,
    js=_LANGUAGE_SELECT_JS,
)


_COPY_BUTTON_HTML = """
<div class="copy-wrapper">
  <button id="copy-btn" type="button" class="copy-btn">
    <svg id="copy-icon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
      <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
    </svg>
    <span id="copy-label">Copy translation</span>
  </button>
  <span id="copy-status" class="copy-status" aria-live="polite"></span>
</div>
"""

_COPY_BUTTON_CSS = """
.copy-wrapper {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  font-family: var(--st-font);
}

.copy-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  appearance: none;
  background-color: #FFFFFF;
  color: #334155;
  border: 1px solid #E2E7F5;
  border-radius: 0.6rem;
  padding: 0.38rem 0.8rem;
  font-family: var(--st-font);
  font-size: 0.85rem;
  font-weight: 500;
  line-height: 1.4;
  cursor: pointer;
  transition: border-color 0.15s ease, color 0.15s ease, background-color 0.15s ease;
}

.copy-btn:hover {
  background-color: #F4F6FD;
  border-color: #CBD5E1;
  color: #0F1E46;
}

.copy-btn:focus-visible {
  outline: 2px solid var(--st-primary-color);
  outline-offset: 2px;
}

.copy-status {
  font-size: 0.82rem;
  color: #1E3A8A;
  font-weight: 500;
}
"""

_COPY_BUTTON_JS = """
export default function (component) {
  const { data, parentElement } = component;
  const button = parentElement.querySelector("#copy-btn");
  const label = parentElement.querySelector("#copy-label");
  const status = parentElement.querySelector("#copy-status");
  if (!button || !label || !status) return;

  let timerId = null;

  const fallbackCopy = (text) => {
    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.opacity = "0";
    document.body.appendChild(textarea);
    textarea.select();
    let copied = false;
    try {
      copied = document.execCommand("copy");
    } finally {
      document.body.removeChild(textarea);
    }
    return copied;
  };

  button.onclick = async () => {
    const textToCopy = (data && data.text) || "";
    if (!textToCopy) return;

    let copied = false;
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(textToCopy);
        copied = true;
      } catch (_err) {
        copied = fallbackCopy(textToCopy);
      }
    } else {
      copied = fallbackCopy(textToCopy);
    }

    if (timerId !== null) {
      clearTimeout(timerId);
    }

    if (copied) {
      label.textContent = "Copied!";
      status.textContent = "Copied to clipboard";
    } else {
      status.textContent = "Copy unavailable in this browser context";
    }

    timerId = setTimeout(() => {
      label.textContent = "Copy translation";
      status.textContent = "";
      timerId = null;
    }, 2000);
  };

  return () => {
    if (timerId !== null) {
      clearTimeout(timerId);
    }
  };
}
"""

_COPY_BUTTON_COMPONENT = st.components.v2.component(
    "lingosphere_copy_button",
    html=_COPY_BUTTON_HTML,
    css=_COPY_BUTTON_CSS,
    js=_COPY_BUTTON_JS,
)


def render_copy_button(text: str, key: str = "copy_translation_btn") -> None:
    """Render a themed button that copies the translated text to the clipboard."""
    _COPY_BUTTON_COMPONENT(data={"text": text}, key=key)


def format_language_option(option: str) -> str:
    """Format a language option with a globe or clean language label."""
    if option == AUTO_DETECT_OPTION:
        return "🌐 Auto Detect"
    _flag, _code, display_name = LANGUAGE_DISPLAY_META.get(option, ("", "", option))
    return display_name


def format_language_badge(language: str) -> str:
    """Return a compact language badge string like 'EN · English'."""
    if language == AUTO_DETECT_OPTION:
        return "🌐 Auto Detect"
    _flag, code, _display_name = LANGUAGE_DISPLAY_META.get(
        language, ("", LANGUAGES.get(language, "").upper(), language)
    )
    return f"{code} · {language}" if code else language


def build_language_options(include_auto: bool = False) -> list[dict[str, str]]:
    """Build structured language options with reliable SVG flag keys."""
    items: list[dict[str, str]] = []
    if include_auto:
        items.append({"value": AUTO_DETECT_OPTION, "label": "Auto Detect", "flag": "globe"})
    for lang_name in LANGUAGES:
        flag_code, _iso, _display = LANGUAGE_DISPLAY_META[lang_name]
        items.append(
            {
                "value": lang_name,
                "label": format_language_option(lang_name),
                "flag": flag_code,
            }
        )
    return items


def _sync_source_language() -> None:
    """Sync source dropdown CCv2 component state into session_state."""
    comp_state = st.session_state.get("source_language_select")
    selected = comp_state.get("value") if isinstance(comp_state, dict) else getattr(comp_state, "value", None)
    if selected and selected != st.session_state.get("source_language"):
        st.session_state["source_language"] = selected
        st.session_state["detected_language"] = None


def _sync_target_language() -> None:
    """Sync target dropdown CCv2 component state into session_state."""
    comp_state = st.session_state.get("target_language_select")
    selected = comp_state.get("value") if isinstance(comp_state, dict) else getattr(comp_state, "value", None)
    if selected and selected != st.session_state.get("target_language"):
        st.session_state["target_language"] = selected


def language_select(
    *,
    label: str,
    options: list[dict[str, str]],
    session_key: str,
    component_key: str,
    on_change,
) -> str:
    """Render a themed language dropdown with reliable SVG country flags."""
    current_value = st.session_state.get(session_key, options[0]["value"])
    _LANGUAGE_SELECT_COMPONENT(
        key=component_key,
        data={
            "label": label,
            "options": options,
            "value": current_value,
        },
        default={"value": current_value},
        on_value_change=on_change,
    )
    return st.session_state.get(session_key, current_value)


def detect_source_language(text: str) -> str | None:
    """Detect the language name from supported languages using script and lexical cues.

    Returns the language name from LANGUAGES if detected with confidence, or None
    when the input is ambiguous or does not match a supported language.
    """
    cleaned = text.strip()
    if not cleaned:
        return None

    script_counts: dict[str, int] = {}
    has_kana = False
    cjk_count = 0

    for char in cleaned:
        code = ord(char)
        if 0x3040 <= code <= 0x309F or 0x30A0 <= code <= 0x30FF:
            has_kana = True
            script_counts["Japanese"] = script_counts.get("Japanese", 0) + 1
            continue
        if 0x4E00 <= code <= 0x9FFF:
            cjk_count += 1
            continue
        for lang_name, start, end in SCRIPT_RANGES:
            if start <= code <= end:
                script_counts[lang_name] = script_counts.get(lang_name, 0) + 1
                break

    if has_kana:
        script_counts["Japanese"] = script_counts.get("Japanese", 0) + cjk_count
    elif cjk_count > 0:
        script_counts["Chinese"] = cjk_count

    if script_counts:
        return max(script_counts, key=lambda lang: script_counts[lang])

    tokens = re.findall(r"[a-zA-ZÀ-ÿ]+", cleaned.lower())
    if not tokens:
        return None

    scores: dict[str, int] = {lang: 0 for lang in LATIN_STOPWORDS}

    for char in cleaned:
        for lang, special_chars in LATIN_SPECIAL_CHARS.items():
            if char in special_chars:
                scores[lang] += 2

    for token in tokens:
        for lang, stopwords in LATIN_STOPWORDS.items():
            if token in stopwords:
                scores[lang] += 3

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    top_lang, top_score = ranked[0]
    second_score = ranked[1][1]

    if top_score == 0 or top_score == second_score:
        return None

    return top_lang


def format_friendly_error(exc: Exception) -> str:
    """Convert backend exceptions into clear, beginner-friendly messages."""
    message = str(exc)
    lowered = message.lower()

    if "invalid language pair" in lowered or "invalid source" in lowered or "invalid target" in lowered:
        return (
            "The selected language pair is not supported by the translation service. "
            "Please choose a different source or target language."
        )
    if "quota" in lowered:
        return (
            "The free daily translation limit for the MyMemory API has been reached. "
            "Please try again later."
        )
    return message


def initialize_state() -> None:
    """Initialize required Streamlit session state keys."""
    st.session_state.setdefault("source_language", AUTO_DETECT_OPTION)
    st.session_state.setdefault("target_language", "Spanish")
    st.session_state.setdefault("source_text", "")
    st.session_state.setdefault("translated_text", "")
    st.session_state.setdefault("detected_language", None)
    st.session_state.setdefault("last_pair_label", "")
    st.session_state.setdefault("feedback_level", "")
    st.session_state.setdefault("feedback_message", "")


def clear_translation() -> None:
    """Reset the input text, translated result, and status messages."""
    st.session_state["source_text"] = ""
    st.session_state["translated_text"] = ""
    st.session_state["detected_language"] = None
    st.session_state["last_pair_label"] = ""
    st.session_state["feedback_level"] = ""
    st.session_state["feedback_message"] = ""


def swap_languages() -> None:
    """Swap source and target languages, and carry translated text back to input."""
    current_source = st.session_state["source_language"]
    current_target = st.session_state["target_language"]

    if current_source == AUTO_DETECT_OPTION:
        detected = st.session_state.get("detected_language")
        if not detected:
            detected = detect_source_language(st.session_state.get("source_text", ""))
        if not detected:
            st.session_state["feedback_level"] = "info"
            st.session_state["feedback_message"] = (
                "Choose a source language or translate some text first to swap languages."
            )
            return
        new_target = detected
    else:
        new_target = current_source

    st.session_state["source_language"] = current_target
    st.session_state["target_language"] = new_target
    st.session_state.setdefault("source_language_select", {})["value"] = current_target
    st.session_state.setdefault("target_language_select", {})["value"] = new_target

    if st.session_state["translated_text"]:
        st.session_state["source_text"] = st.session_state["translated_text"][:MAX_QUERY_CHARS]
        st.session_state["translated_text"] = ""

    st.session_state["detected_language"] = None
    st.session_state["last_pair_label"] = ""
    st.session_state["feedback_level"] = ""
    st.session_state["feedback_message"] = ""


def format_character_counter(char_count: int) -> str:
    """Return a clean, accessible character counter string."""
    if char_count >= MAX_QUERY_CHARS:
        return f":red[**{char_count} / {MAX_QUERY_CHARS} characters** (limit reached)]"
    if char_count >= 450:
        return f":orange[**{char_count} / {MAX_QUERY_CHARS} characters**]"
    return f"{char_count} / {MAX_QUERY_CHARS} characters"


initialize_state()
st.html(_UI_POLISH_CSS)

with st.container(key="app_shell", gap="small"):
    with st.container(
        key="header_bar",
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        with st.container(gap=None):
            st.title("🌐 LingoSphere")
            st.caption("Seamless multilingual translation across 12 languages with smart detection.")
        st.badge("12 Languages", color="blue")

    lang_col_left, swap_col, lang_col_right = st.columns(
        [5, 1, 5], gap="small", vertical_alignment="bottom"
    )
    with lang_col_left:
        with st.container(border=True, key="source_lang_panel"):
            source_choice = language_select(
                label="Source language",
                options=build_language_options(include_auto=True),
                session_key="source_language",
                component_key="source_language_select",
                on_change=_sync_source_language,
            )
    with swap_col:
        st.button(
            "⇄",
            key="swap_btn",
            help="Swap source and target languages",
            on_click=swap_languages,
            width="stretch",
        )
    with lang_col_right:
        with st.container(border=True, key="target_lang_panel"):
            target_choice = language_select(
                label="Target language",
                options=build_language_options(include_auto=False),
                session_key="target_language",
                component_key="target_language_select",
                on_change=_sync_target_language,
            )

    source_pane, target_pane = st.columns(2, gap="medium")

    with source_pane:
        with st.container(border=True, key="source_card", height="stretch"):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                st.markdown(":material/edit_note: **Source text**")
                source_badge_slot = st.empty()

            source_text = st.text_area(
                "Source text",
                label_visibility="collapsed",
                key="source_text",
                height=210,
                max_chars=MAX_QUERY_CHARS,
                placeholder="Type or paste text here to translate...",
            )

            st.space("stretch")
            char_count = len(source_text or "")
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                st.caption(format_character_counter(char_count))
                st.button(
                    "Clear",
                    icon=":material/backspace:",
                    key="clear_btn",
                    on_click=clear_translation,
                )

    with target_pane:
        target_card = st.container(border=True, key="target_card", height="stretch")

    translate_clicked = st.button(
        "Translate",
        type="primary",
        icon=":material/translate:",
        key="translate_btn",
        width="stretch",
    )

    if translate_clicked:
        st.session_state["feedback_level"] = ""
        st.session_state["feedback_message"] = ""
        st.session_state["detected_language"] = None

        cleaned_input = (source_text or "").strip()
        if not cleaned_input:
            st.session_state["translated_text"] = ""
            st.session_state["last_pair_label"] = ""
            st.session_state["feedback_level"] = "warning"
            st.session_state["feedback_message"] = "Please enter some text to translate."
        else:
            resolved_source = source_choice
            if source_choice == AUTO_DETECT_OPTION:
                detected = detect_source_language(cleaned_input)
                if detected is None:
                    st.session_state["translated_text"] = ""
                    st.session_state["last_pair_label"] = ""
                    st.session_state["feedback_level"] = "warning"
                    st.session_state["feedback_message"] = (
                        "Could not automatically detect the source language. "
                        "Please choose a source language manually or enter a longer phrase."
                    )
                    resolved_source = ""
                else:
                    resolved_source = detected
                    st.session_state["detected_language"] = detected

            if resolved_source:
                if resolved_source == target_choice:
                    st.session_state["translated_text"] = cleaned_input
                    st.session_state["last_pair_label"] = f"{resolved_source} → {target_choice}"
                    st.session_state["feedback_level"] = "info"
                    st.session_state["feedback_message"] = (
                        f"Source and target languages are both {target_choice}. "
                        "Select a different target language to translate."
                    )
                else:
                    source_code = LANGUAGES[resolved_source]
                    target_code = LANGUAGES[target_choice]
                    try:
                        with st.spinner("Translating..."):
                            translated = translate_text(
                                cleaned_input,
                                source_code,
                                target_code,
                            )
                    except (ValueError, TranslationError) as exc:
                        st.session_state["translated_text"] = ""
                        st.session_state["last_pair_label"] = ""
                        st.session_state["feedback_level"] = "error"
                        st.session_state["feedback_message"] = format_friendly_error(exc)
                    else:
                        st.session_state["translated_text"] = translated
                        st.session_state["last_pair_label"] = f"{resolved_source} → {target_choice}"

    if (
        source_choice == AUTO_DETECT_OPTION
        and st.session_state.get("detected_language")
    ):
        source_badge_slot.badge(
            f"Detected: {format_language_badge(st.session_state['detected_language'])}",
            color="blue",
        )
    else:
        source_badge_slot.badge(format_language_badge(source_choice), color="gray")

    with target_card:
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.markdown(":material/translate: **Translation**")
            st.badge(format_language_badge(target_choice), color="blue")

        if st.session_state["translated_text"]:
            with st.container(height=210, border=True, key="translation_output_box"):
                st.text(st.session_state["translated_text"])
        else:
            with st.container(height=210, border=True, key="translation_empty_box"):
                st.html(_EMPTY_STATE_HTML)

        st.space("stretch")
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            if st.session_state["translated_text"]:
                if st.session_state["detected_language"]:
                    st.caption(
                        f"Detected: {st.session_state['detected_language']} "
                        f"({st.session_state['last_pair_label']})"
                    )
                else:
                    st.caption(st.session_state["last_pair_label"] or "Translation complete")
                render_copy_button(
                    st.session_state["translated_text"],
                    key="copy_translation_btn",
                )
            else:
                st.caption("Ready to translate")

    feedback_level = st.session_state["feedback_level"]
    feedback_message = st.session_state["feedback_message"]
    if feedback_message:
        if feedback_level == "error":
            st.error(feedback_message, icon=":material/error:")
        elif feedback_level == "warning":
            st.warning(feedback_message, icon=":material/warning:")
        elif feedback_level == "info":
            st.info(feedback_message, icon=":material/info:")
