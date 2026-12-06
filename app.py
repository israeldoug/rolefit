"""RoleFit - See how your CV fits the role. Initial widget UI (exact port) + updated Python core mechanics + optional AI layer.

UI source of truth: initial widget app f6f037bbdbeec270daea0672 v7
(web/screens/HomeScreen.tsx + web/styles/index.css), ported to Streamlit.
Core mechanics kept from the live Python build (matcher.py TF-IDF +
built-in skills, sample_data.py 10 pairs, PDF reading in memory, ai_analysis.py).
"""

import streamlit as st
import streamlit.components.v1 as components

from matcher import (
    MAX_FILE_MB,
    MIN_WORDS,
    band_for_score,
    compute_match,
    count_words,
    extract_text_from_pdf_bytes,
    validate_file_size,
    validate_word_count,
)
import random

from sample_data import SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT, SAMPLE_PAIRS
from ai_analysis import analyze_with_gemini, ai_configured

st.set_page_config(
    page_title="RoleFit - See how your CV fits the role.",
    page_icon="◈",
    layout="centered",
    initial_sidebar_state="collapsed",
)

ATELIER_CSS = """
<style>
@import url("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700&display=swap");
/* Initial widget UI (web/styles/index.css) ported to Streamlit. Do not restyle. */
p, li, label, button, input, textarea, .stMarkdown {
    font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
.block-container h1, .block-container h2, .block-container h3, .block-container h4,
[data-testid="stHeading"] h1, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3, [data-testid="stHeading"] h4,
[data-testid="stMarkdown"] h1, [data-testid="stMarkdown"] h2, [data-testid="stMarkdown"] h3, [data-testid="stMarkdown"] h4 {
    font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important;
}
[data-testid="stHeading"] a, h1 a, h2 a, h3 a { display: none !important; }
html, body, [data-testid="stAppViewContainer"] {
    font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
[data-testid="stIconMaterial"] {
    font-family: "Material Symbols Rounded", "Material Symbols", "Material Icons", sans-serif !important;
}
body { background: #F4EEE3; color: #1B1713; }
[data-testid="stAppViewContainer"] { background: #F4EEE3; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { display: none !important; }
[data-testid="stSidebarCollapsedControl"] { display: none !important; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
[data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stDecoration"] { visibility: hidden; }
hr { margin: 16px 0 !important; }
.block-container { max-width: 680px !important; padding: 1.5rem 20px 48px 20px !important; }
h1 { font-size: 32px !important; line-height: 36px !important; font-weight: 600 !important; letter-spacing: -0.01em !important; margin: 0 0 12px 0 !important; text-wrap: balance !important; }
.screen-title { font-size: 28px !important; line-height: 34px !important; font-weight: 600 !important; margin: 0 0 12px 0 !important; font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; overflow-wrap: break-word !important; }
h2 { font-size: 20px !important; line-height: 26px !important; font-weight: 600 !important; margin: 32px 0 12px 0 !important; font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; }
h3 { font-size: 16px !important; line-height: 24px !important; font-weight: 600 !important; margin: 0 0 8px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
h4 { font-size: 16px !important; line-height: 24px !important; font-weight: 600 !important; margin: 20px 0 8px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
p, li, .stMarkdown { font-size: 16px !important; line-height: 24px !important; }
.nw { display: inline-block; }
.wordmark { font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; font-size: 22px !important; font-weight: 700 !important; letter-spacing: normal !important; text-transform: none !important; color: #1B1713 !important; margin: 16px 0 24px 0 !important; line-height: 26px !important; }
.wordmark b { color: #8B1E3F !important; font-weight: 700 !important; }
.small-note { font-size: 14px !important; color: #5A5246; line-height: 20px !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.tape-strip { height: 12px; background: #EADFC6; border-radius: 0; position: relative; margin: 0 0 16px 0; }
.tape-strip::after { content: ""; position: absolute; inset: 0; pointer-events: none; background-image: repeating-linear-gradient(90deg, rgba(27,23,19,.75) 0 1.5px, transparent 1.5px 10%), repeating-linear-gradient(90deg, rgba(27,23,19,.4) 0 1px, transparent 1px 5%); background-size: 100% 12px, 100% 7px; background-repeat: no-repeat; background-position: left bottom; }
.tape-divider { height: 24px; background: #EADFC6; border-radius: 3px; position: relative; margin: 32px 0; }
.tape-divider::after { content: ""; position: absolute; inset: 0; pointer-events: none; background-image: repeating-linear-gradient(90deg, rgba(27,23,19,.75) 0 1.5px, transparent 1.5px 10%), repeating-linear-gradient(90deg, rgba(27,23,19,.4) 0 1px, transparent 1px 5%); background-size: 100% 12px, 100% 7px; background-repeat: no-repeat; background-position: left bottom; }
.rolefit-card, .rolefit-card *, .chip { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.rolefit-card {
    background: #FFFDF8;
    border: 1px solid #D8CDB8;
    border-radius: 8px;
    padding: 20px;
    margin: 16px 0 !important;
    position: relative;
}
.rolefit-card::before { content: ""; position: absolute; inset: 5px; border: 1px dashed #D8CDB8; border-radius: 4px; pointer-events: none; }
.rolefit-hero { text-align: left; margin-bottom: 8px; }
.chip {
    display: inline-flex;
    align-items: center;
    min-height: 32px;
    padding: 4px 10px 4px 8px;
    border-radius: 6px;
    font-size: 14px !important;
    font-weight: 500;
    margin: 0 8px 8px 0;
    border: 1px solid #D8CDB8;
}
.chip-matched { background: #E3F1E7; color: #17523A; border-color: #B9DCC4; }
.chip-missing { background: #FBEBCB; color: #7A4B05; border-color: #EBCB8B; }
.score-numeral { font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; font-size: 64px; font-weight: 700; line-height: 1; font-variant-numeric: lining-nums; margin: 0 0 4px 0; }
@media (min-width: 640px) { .score-numeral { font-size: 72px; } }
.band-strong { color: #1F6B45; }
.band-good { color: #A8700C; }
.band-early { color: #A8700C; }
.eyebrow { font-size: 14px !important; line-height: 20px !important; font-weight: 500; color: #5A5246; margin: 0 0 6px 0; }
.band-label { font-weight: 600; font-size: 20px; line-height: 26px; margin: 0 0 8px 0; }
.verdict { font-size: 16px; line-height: 24px; margin: 0 0 16px 0; }
.score-bar-track { background: #EADFC6; border-radius: 3px; height: 24px; width: 100%; margin: 12px 0; position: relative; overflow: hidden; }
.score-bar-track::after { content: ""; position: absolute; inset: 0; pointer-events: none; background-image: repeating-linear-gradient(90deg, rgba(27,23,19,.75) 0 1.5px, transparent 1.5px 10%), repeating-linear-gradient(90deg, rgba(27,23,19,.4) 0 1px, transparent 1px 5%); background-size: 100% 12px, 100% 7px; background-repeat: no-repeat; background-position: left bottom; }
.score-bar-fill-strong { background: #1F6B45; height: 100%; position: relative; }
.score-bar-fill-good { background: #A8700C; height: 100%; position: relative; }
.score-bar-fill-early { background: #A8700C; height: 100%; position: relative; }
.score-bar-fill-strong::after, .score-bar-fill-good::after, .score-bar-fill-early::after { content: ""; position: absolute; right: -1px; top: -6px; bottom: -6px; width: 2px; background: #1B1713; }
.tape-scale { display: flex; justify-content: space-between; margin-top: 6px; font: 500 14px/20px Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #5A5246; }
.stButton > button { border-radius: 6px; font-weight: 600; min-height: 48px !important; font-size: 16px !important; }
.stButton > button[data-baseweb="button"] { background: transparent; color: #1B1713; border: 1.5px solid #1B1713 !important; box-shadow: 0 2px 0 #1B1713; }
.stButton > button[data-baseweb="button"]:hover { background: rgba(27,23,19,.04); }
.stButton > button[data-baseweb="button"]:active { transform: translateY(2px); box-shadow: none !important; }
.stButton > button[data-baseweb="button"][kind="primary"] { background: #8B1E3F; border-color: #8B1E3F !important; color: #FFFDF8; box-shadow: 0 2px 0 #5E132C; }
.stButton > button[data-baseweb="button"][kind="primary"]:hover { background: #741836; border-color: #741836 !important; }
.stButton > button[data-baseweb="button"][kind="primary"]:active { transform: translateY(2px); box-shadow: none !important; }
.stButton > button[data-baseweb="button"][kind="primary"]:disabled { background: #E4DCCB !important; border-color: transparent !important; color: #6F6556 !important; box-shadow: none !important; cursor: not-allowed; opacity: 1; }
.stButton > button:focus-visible, .stTabs [data-testid="stTab"]:focus-visible, .stTextArea textarea:focus-visible, summary:focus-visible { outline: 3px solid #1B1713; outline-offset: 2px; }
[class*="st-key-show_all_toggle"] { margin-top: -8px !important; }
.back-link > button, [class*="st-key-input_back"] button, [class*="st-key-show_all_toggle"] button, [class*="st-key-res_start"] button {
    background: transparent !important; border: none !important; color: #8B1E3F !important; box-shadow: none !important;
    text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; font-weight: 500 !important; min-height: 44px !important; padding: 14px 8px !important; line-height: 24px !important;
}
.back-link > button:hover, [class*="st-key-input_back"] button:hover { background: transparent !important; color: #5E132C !important; }
[class*="st-key-show_all_toggle"] button { padding-left: 0 !important; margin-left: 0 !important; }
[class*="st-key-res_start"] { display: flex; justify-content: flex-start !important; }
[data-testid="stExpander"] summary { min-height: 44px !important; display: flex; align-items: center; }
[data-testid="stExpander"], [data-testid="stExpander"] details, [data-testid="stExpander"] summary { background-color: #FFFDF8 !important; }
[data-testid="stExpander"] { border: 1px solid #D8CDB8 !important; border-radius: 8px !important; }
[data-testid="stExpander"] summary p { font-size: 16px !important; font-weight: 600 !important; }
/* Segmented tabs (initial widget .seg): one box, selected = ink. */
.stTabs { background: transparent; }
[data-testid="stTabs"] [role="tablist"] { display: flex !important; gap: 0 !important; border: 1.5px solid #1B1713 !important; border-radius: 6px !important; overflow: hidden !important; background: transparent !important; margin: 0 0 12px 0 !important; }
[data-testid="stTabs"] [role="tab"] { flex: 1 1 0 !important; margin: 0 !important; border: none !important; border-radius: 0 !important; background: transparent !important; color: #1B1713 !important; min-height: 44px !important; height: 44px !important; font-weight: 600 !important; font-size: 16px !important; display: flex !important; align-items: center !important; justify-content: center !important; padding: 0 8px !important; }
[data-testid="stTabs"] [role="tab"] + [role="tab"] { border-left: 1.5px solid #1B1713 !important; }
[data-testid="stTabs"] [role="tab"]:hover:not([aria-selected="true"]) { background: rgba(27,23,19,.05) !important; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { background: #1B1713 !important; color: #FFFDF8 !important; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"]:hover { background: #1B1713 !important; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] * { color: #FFFDF8 !important; }
[data-testid="stTextArea"] > div { border: none !important; box-shadow: none !important; background: transparent !important; }
.stTextArea textarea {
    background-color: #FFFDF8 !important; border: 1px solid #8F8472 !important;
    border-radius: 6px !important; color: #1B1713 !important; font-size: 16px !important;
}
.stTextArea textarea::placeholder { color: #6F6556 !important; }
.stTextArea textarea:focus { border-color: #1B1713 !important; box-shadow: 0 0 0 1px #1B1713 !important; }
.stFileUploader { border-radius: 6px; }
[data-testid="stFileUploader"] {
    background-color: #FFFDF8 !important; border: 1.5px dashed #8F8472 !important; border-radius: 6px !important; padding: 24px 16px !important;
}
[data-testid="stFileUploader"] label { font-size: 16px !important; font-weight: 600 !important; }
[data-testid="stText"] { font-size: 16px !important; }
.summary-text { font-size: 16px !important; line-height: 26px !important; word-wrap: break-word !important; white-space: pre-wrap !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; margin: 0 0 12px 0 !important; }
[data-testid="stAlert"], [data-testid="stAlert"] * { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; font-size: 16px !important; line-height: 1.5 !important; }
[data-testid="stFileUploaderDropzone"] { background: #FFFDF8 !important; border: 1.5px dashed #8F8472 !important; border-radius: 6px !important; }
[data-testid="stFileUploader"] button, [data-testid="stFileUploaderDropzone"] button { min-height: 44px !important; height: 44px !important; }
@media (max-width: 640px) { [data-testid="stElementContainer"] iframe { height: 56px !important; } }
@media (min-width: 641px) { [data-testid="stElementContainer"] iframe { height: 56px !important; } }
.home-h1 { font-size: 32px !important; line-height: 36px !important; font-weight: 600 !important; letter-spacing: -0.01em !important; margin: 0 0 12px 0 !important; font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; }
@media (min-width: 640px) { .home-h1 { font-size: 40px !important; line-height: 44px !important; } }
.lede { font-size: 16px !important; line-height: 24px !important; margin: 0 0 16px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.helper { font-size: 16px !important; line-height: 24px !important; margin: 0 0 8px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.count { margin: 8px 0 0 !important; font-size: 14px !important; line-height: 20px !important; color: #5A5246 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.count.warn { color: #7A4B05 !important; }
.privacy { display: flex; align-items: center; gap: 6px; font-size: 14px !important; line-height: 20px !important; color: #5A5246 !important; margin: 0 0 8px 0 !important; }
.note-ok { background: #E3F1E7; border: 1px solid #B9DCC4; color: #17523A; border-radius: 6px; padding: 12px 14px; font-size: 16px; line-height: 24px; margin: 12px 0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.amber-note { background: #FBEBCB; border: 1px solid #EBCB8B; color: #7A4B05; border-radius: 6px; padding: 12px 14px; font-size: 16px; line-height: 24px; margin: 12px 0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.how-row { display: flex; gap: 12px; align-items: stretch; }
.how-row .rolefit-card { flex: 1 1 0; margin: 0 !important; display: flex; gap: 12px; align-items: flex-start; }
.how-num { font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; font-weight: 700 !important; font-size: 28px !important; line-height: 32px !important; color: #8B1E3F !important; display: block !important; margin: 0 !important; flex: none; min-width: 32px; }
.how-title { font-size: 16px !important; font-weight: 600 !important; display: block !important; margin: 0 0 4px 0 !important; line-height: 24px !important; }
.how-text { font-size: 14px !important; line-height: 20px !important; color: #5A5246 !important; margin: 0 !important; }
.how-body { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
@media (max-width: 640px) { .how-row { flex-direction: column !important; } .how-row .rolefit-card { width: 100% !important; } }
@media (min-width: 640px) { .how-row .rolefit-card { flex-direction: column; gap: 8px; align-items: stretch; } }
</style>
"""

st.markdown(ATELIER_CSS, unsafe_allow_html=True)


def _clear_cv_error():
    st.session_state["cv_error"] = None


def _clear_job_error():
    st.session_state["job_error"] = None


def _init_state():
    if "screen" not in st.session_state:
        st.session_state.screen = "home"
    if "cv_text" not in st.session_state:
        st.session_state.cv_text = ""
    if "job_text" not in st.session_state:
        st.session_state.job_text = ""
    if "result" not in st.session_state:
        st.session_state.result = None
    if "ai_result" not in st.session_state:
        st.session_state.ai_result = None
    if "ai_error" not in st.session_state:
        st.session_state.ai_error = None
    if "sample_title" not in st.session_state:
        st.session_state.sample_title = None
    if "last_sample_index" not in st.session_state:
        st.session_state.last_sample_index = None
    if "cv_error" not in st.session_state:
        st.session_state.cv_error = None
    if "job_error" not in st.session_state:
        st.session_state.job_error = None
    if "show_all_matched" not in st.session_state:
        st.session_state.show_all_matched = False


def _clear_inputs(clear_cv=True, clear_job=True):
    # Widget keys for the paste text areas. Setting these in a button
    # callback (before the next rerun instantiates the widgets) is the
    # Streamlit-sanctioned way to pre-fill / clear them.
    if clear_cv:
        st.session_state["cv_paste"] = ""
        st.session_state.cv_text = ""
    if clear_job:
        st.session_state["job_paste"] = ""
        st.session_state.job_text = ""
    st.session_state.result = None
    st.session_state.ai_result = None
    st.session_state.ai_error = None
    st.session_state.sample_title = None
    st.session_state.cv_error = None
    st.session_state.job_error = None
    st.session_state.show_all_matched = False


def _fill_sample():
    # Port of widget fillSample(): pick a random pair (never the same as
    # the previous tap), fill BOTH paste fields on Input, do NOT score.
    # The user presses Analyze match themselves, exactly like the widget.
    last = st.session_state.get("last_sample_index")
    idx = random.randrange(len(SAMPLE_PAIRS))
    if len(SAMPLE_PAIRS) > 1 and last is not None:
        while idx == last:
            idx = random.randrange(len(SAMPLE_PAIRS))
    pair = SAMPLE_PAIRS[idx]
    st.session_state["cv_paste"] = pair["cv"]
    st.session_state["job_paste"] = pair["job"]
    st.session_state.cv_text = pair["cv"]
    st.session_state.job_text = pair["job"]
    # file_uploader widget state is read-only in Streamlit; do not assign it.
    st.session_state.result = None
    st.session_state.ai_result = None
    st.session_state.ai_error = None
    st.session_state.last_sample_index = idx
    st.session_state.sample_title = f"Sample {idx + 1}/10 \u2014 {pair['title']}"
    st.session_state.cv_error = None
    st.session_state.job_error = None
    st.session_state.show_all_matched = False


def _clear_sample():
    # Kept for compatibility; the initial widget has no Clear button.
    _clear_inputs(clear_cv=True, clear_job=True)


def _go(screen: str):
    st.session_state.screen = screen
    st.rerun()


def _chips_html(skills, css_class):
    if not skills:
        return '<span class="small-note">None found yet.</span>'
    _prefix = '\u2713 ' if css_class == 'chip-matched' else '+ '
    return "".join(f'<span class="chip {css_class}">{_prefix}{s}</span>' for s in skills)


def _band_class(band: str) -> str:
    if band == "Strong match":
        return "band-strong", "score-bar-fill-strong"
    if band == "Good potential":
        return "band-good", "score-bar-fill-good"
    return "band-early", "score-bar-fill-early"


def _read_upload_text(uploaded_file, label: str):
    """Return text or error message string in st.session_state temp keys."""
    if uploaded_file is None:
        return None, "Please upload a PDF or switch to Paste text."
    fname = getattr(uploaded_file, "name", None) or "that file"
    label_text = "CV" if label == "CV" else "job"
    size_err = validate_file_size(uploaded_file.size)
    if size_err:
        return None, size_err
    try:
        pdf_bytes = uploaded_file.getvalue()
        text = extract_text_from_pdf_bytes(pdf_bytes)
    except Exception as e:  # noqa: BLE001
        return None, f"We couldn't read the {label_text} PDF ({fname}). Please try another file or paste the text instead."
    if not text or len(text.strip()) < 20:
        return None, f"We couldn't read any text in the {label_text} PDF ({fname}). Use Paste text above instead."
    if len(text.split()) < 50:
        return None, f"We couldn't read enough text from the {label_text} PDF ({fname}, only {len(text.split())} words). Use Paste text above instead."
    err = validate_word_count(text, MIN_WORDS)
    if err:
        return None, f"That text is quite short ({len(text.split())} words in {fname}). Please add at least {MIN_WORDS} words so the match is meaningful."
    return text, None


_LOCK_SVG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'

def _home():
    st.markdown('<div class="tape-strip" aria-hidden="true"></div>', unsafe_allow_html=True)
    st.markdown('<div class="rolefit-hero">', unsafe_allow_html=True)
    st.markdown('<p class="wordmark">Role<b>Fit</b></p>', unsafe_allow_html=True)
    st.markdown('<h1 class="home-h1">See how your CV <span class="nw">fits the role.</span></h1>', unsafe_allow_html=True)
    st.markdown('<p class="lede">Free, private, no sign-up. Add your CV and the job post, and see exactly where you line up.</p>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Match my CV", key="home_match", type="primary", use_container_width=True):
            # Widget handleMatchMyCv: open Input EMPTY. Only Try Sample populates.
            _clear_inputs(clear_cv=True, clear_job=True)
            _go("input")
    with col2:
        if st.button("Try sample data", key="home_sample", use_container_width=True):
            # Widget fillSample: fill BOTH fields on Input, do NOT jump to
            # Results and do NOT score yet. User presses Analyze themselves.
            _fill_sample()
            _go("input")

    st.markdown('<p class="helper">Try sample data fills a random sample CV and job so you can see them, then press Analyze match.</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="privacy">{_LOCK_SVG}<span>Files are processed in memory during your session and never stored.</span></p>', unsafe_allow_html=True)
    st.markdown('<div class="tape-divider" aria-hidden="true"></div>', unsafe_allow_html=True)
    st.markdown("## How it works")
    st.markdown(
        '<div class="how-row">'
        '<div class="rolefit-card"><span class="how-num">1</span><div class="how-body"><span class="how-title">Add your CV</span><p class="how-text">Upload a PDF or paste your CV text.</p></div></div>'
        '<div class="rolefit-card"><span class="how-num">2</span><div class="how-body"><span class="how-title">Add the job post</span><p class="how-text">Paste the job post or upload its PDF.</p></div></div>'
        '<div class="rolefit-card"><span class="how-num">3</span><div class="how-body"><span class="how-title">See where you stand</span><p class="how-text">Your score, what you already have, and what to add.</p></div></div>'
        '</div>',
        unsafe_allow_html=True,
    )


def _input():
    st.markdown('<div class="tape-strip" aria-hidden="true"></div>', unsafe_allow_html=True)
    st.markdown('<p class="wordmark">Role<b>Fit</b></p>', unsafe_allow_html=True)
    st.markdown('<h1 class="screen-title">Add your CV and <span class="nw">the job post</span></h1>', unsafe_allow_html=True)
    st.markdown(f'<p class="privacy">{_LOCK_SVG}<span>Files are processed in memory during your session and never stored.</span></p>', unsafe_allow_html=True)
    st.markdown('<p class="helper">Paste text or upload a PDF. Pasting is easiest on a phone.</p>', unsafe_allow_html=True)

    cv_text = ""
    job_text = ""

    # --- Your CV (initial widget: stacked, Your CV first, Job post second) ---
    st.markdown("## Your CV")
    cv_tabs = st.tabs(["Paste text", "Upload PDF"])
    with cv_tabs[0]:
        cv_paste = st.text_area("Paste your CV", height=200, key="cv_paste", placeholder="Paste your CV text here...", label_visibility="collapsed", on_change=_clear_cv_error)
        if cv_paste and cv_paste.strip():
            cv_text = cv_paste
        _cv_words = count_words(cv_paste or "")
        if _cv_words > 0:
            if _cv_words < MIN_WORDS:
                st.markdown(f'<p class="count warn">{_cv_words} words \u2014 add at least {MIN_WORDS - _cv_words} more.</p>', unsafe_allow_html=True)
            else:
                st.markdown(f'<p class="count">{_cv_words} words</p>', unsafe_allow_html=True)
        if st.session_state.get("cv_error"):
            st.markdown(f'<div class="amber-note">\u26a0 {st.session_state.cv_error}</div>', unsafe_allow_html=True)
    with cv_tabs[1]:
        cv_file = st.file_uploader("CV PDF", type=["pdf"], key="cv_file", label_visibility="collapsed")
        if cv_file is not None:
            t, err = _read_upload_text(cv_file, "CV")
            if err:
                st.markdown(f'<div class="amber-note">\u26a0 {err}</div>', unsafe_allow_html=True)
            else:
                cv_text = t
                st.markdown(f'<div class="note-ok">\u2713 CV read: about {len(t.split())} words.</div>', unsafe_allow_html=True)

    # --- Job post ---
    st.markdown("## Job post")
    job_tabs = st.tabs(["Paste text", "Upload PDF"])
    with job_tabs[0]:
        job_paste = st.text_area("Paste the job post", height=200, key="job_paste", placeholder="Paste the job description here...", label_visibility="collapsed", on_change=_clear_job_error)
        if job_paste and job_paste.strip():
            job_text = job_paste
        _job_words = count_words(job_paste or "")
        if _job_words > 0:
            if _job_words < MIN_WORDS:
                st.markdown(f'<p class="count warn">{_job_words} words \u2014 add at least {MIN_WORDS - _job_words} more.</p>', unsafe_allow_html=True)
            else:
                st.markdown(f'<p class="count">{_job_words} words</p>', unsafe_allow_html=True)
        if st.session_state.get("job_error"):
            st.markdown(f'<div class="amber-note">\u26a0 {st.session_state.job_error}</div>', unsafe_allow_html=True)
    with job_tabs[1]:
        job_file = st.file_uploader("Job PDF", type=["pdf"], key="job_file", label_visibility="collapsed")
        if job_file is not None:
            t, err = _read_upload_text(job_file, "Job")
            if err:
                st.markdown(f'<div class="amber-note">\u26a0 {err}</div>', unsafe_allow_html=True)
            else:
                job_text = t
                st.markdown(f'<div class="note-ok">\u2713 Job post read: about {len(t.split())} words.</div>', unsafe_allow_html=True)

    # Widget sample note: green "Sample X/10 added - review, then Analyze".
    # Clear the title if the user edited a filled sample by hand.
    if st.session_state.get("sample_title"):
        _saved_cv = st.session_state.get("cv_text", "")
        _saved_job = st.session_state.get("job_text", "")
        if (_saved_cv and cv_text and cv_text != _saved_cv) or (_saved_job and job_text and job_text != _saved_job):
            st.session_state.sample_title = None
    if st.session_state.get("sample_title"):
        st.markdown(f'<div class="note-ok">\u2713 {st.session_state.sample_title} added \u2014 review it, then press Analyze match.</div>', unsafe_allow_html=True)

    analyze_disabled = not (cv_text and job_text)
    if analyze_disabled:
        if cv_text and not job_text:
            _helper = "Add the job post to enable Analyze match."
        elif job_text and not cv_text:
            _helper = "Add your CV to enable Analyze match."
        else:
            _helper = "Add your CV and the job post to enable Analyze match."
        st.markdown(f'<p class="helper">{_helper}</p>', unsafe_allow_html=True)
    if st.button("Analyze match", key="analyze", type="primary", use_container_width=True, disabled=analyze_disabled):
        errors = []
        if not cv_text:
            errors.append("Add your CV first (upload a PDF or paste text).")
        else:
            werr = validate_word_count(cv_text, MIN_WORDS)
            if werr:
                _src = "Pasted text" if (st.session_state.get("cv_paste", "") or "").strip() else "Upload PDF"
                errors.append(f"CV ({_src}, {count_words(cv_text)} words): {werr}")
        if not job_text:
            errors.append("Add the job post first (paste text or upload a PDF).")
        else:
            werr = validate_word_count(job_text, MIN_WORDS)
            if werr:
                _src = "Pasted text" if (st.session_state.get("job_paste", "") or "").strip() else "Upload PDF"
                errors.append(f"Job post ({_src}, {count_words(job_text)} words): {werr}")

        if errors:
            st.session_state.cv_error = next((e for e in errors if e.startswith("CV") or e.startswith("Add your CV")), None)
            st.session_state.job_error = next((e for e in errors if e.startswith("Job post") or e.startswith("Add the job post")), None)
            st.rerun()

        with st.spinner("Analyzing your match..."):
            try:
                st.session_state.cv_text = cv_text
                st.session_state.job_text = job_text
                st.session_state.result = compute_match(cv_text, job_text)
                st.session_state.ai_result = None
                st.session_state.ai_error = None
                st.session_state.cv_error = None
                st.session_state.job_error = None
                st.session_state.show_all_matched = False
            except ValueError as ve:
                st.session_state.cv_error = str(ve)
                st.rerun()
        _go("results")

    # on_click callback (not if-button) so _fill_sample can set cv_paste /
    # job_paste BEFORE the text areas are instantiated on the next run.
    # Setting them in an if-button block in the same run throws
    # StreamlitWidgetAlreadyInstantiatedError.
    st.button("Try sample data", key="input_sample", use_container_width=True, on_click=_fill_sample)

    st.markdown('<div class="back-link">', unsafe_allow_html=True)
    if st.button("← Back", key="input_back", use_container_width=False):
        _go("home")
    st.markdown("</div>", unsafe_allow_html=True)


def _results():
    result = st.session_state.get("result")
    if not result:
        st.markdown('<div class="tape-strip" aria-hidden="true"></div>', unsafe_allow_html=True)
        st.markdown('<p class="wordmark">Role<b>Fit</b></p>', unsafe_allow_html=True)
        st.markdown('<h1 class="screen-title">Your match</h1>', unsafe_allow_html=True)
        st.markdown('<div class="amber-note">\u26a0 No result yet. Add a CV and job post first.</div>', unsafe_allow_html=True)
        if st.button("Go to input", key="res_go_input", type="primary", use_container_width=True):
            _go("input")
        return

    score = int(result["score"])
    band = str(result["band"])
    band_cls, bar_cls = _band_class(band)

    st.markdown('<div class="tape-strip" aria-hidden="true"></div>', unsafe_allow_html=True)
    st.markdown('<p class="wordmark">Role<b>Fit</b></p>', unsafe_allow_html=True)
    st.markdown('<h1 class="screen-title">Your match</h1>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="rolefit-card">'
        f'<p class="eyebrow">Overall fit</p>'
        f'<div class="score-numeral {band_cls}">{score}%</div>'
        f'<div class="band-label {band_cls}">{band}</div>'
        f'<div class="verdict">{result["verdict"]}</div>'
        f'<div class="score-bar-track" role="progressbar" aria-valuenow="{score}" aria-valuemin="0" aria-valuemax="100" aria-label="Overall fit"><div class="{bar_cls}" style="width: {score}%;"></div></div>'
        f'<div class="tape-scale"><span>0</span><span>50</span><span>100</span></div>'
        f'<p class="helper" style="margin-top: 8px;">Skills covered {result["matched_count"]} of {result["job_skill_count"]} \u2014 overall fit blends skills covered and how closely your wording matches the post.</p>'
        f"</div>",
        unsafe_allow_html=True,
    )
    matched_list = result["matched_skills"]
    preview_count = min(8, len(matched_list))
    # Widget Results order: Worth adding FIRST, then Skills you already have.
    st.markdown("## Worth adding to your CV")
    if result["missing_skills"]:
        st.markdown(_chips_html(result["missing_skills"], "chip-missing"), unsafe_allow_html=True)
    else:
        st.markdown('<div class="note-ok">\u2713 Nothing missing \u2014 every skill the post lists is in your CV.</div>', unsafe_allow_html=True)

    st.markdown("## Skills you already have")
    st.markdown(_chips_html(matched_list[:preview_count], "chip-matched"), unsafe_allow_html=True)
    if len(matched_list) > preview_count:
        st.markdown('<div class="back-link">', unsafe_allow_html=True)
        toggle_label = f"Show fewer" if st.session_state.show_all_matched else f"Show all {len(matched_list)} matched skills"
        if st.button(toggle_label, key="show_all_toggle"):
            st.session_state.show_all_matched = not st.session_state.show_all_matched
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        if st.session_state.show_all_matched:
            st.markdown(_chips_html(matched_list[preview_count:], "chip-matched"), unsafe_allow_html=True)

    _summary = result["summary"]
    _summary_esc = _summary.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    _copy_js = __import__("json").dumps(_summary)
    st.markdown(
        f'<div class="rolefit-card" style="margin-bottom:12px;"><p style="font-weight:600; margin:0 0 8px 0;">Quick summary (copy this)</p><p class="summary-text">{_summary_esc}</p></div>',
        unsafe_allow_html=True,
    )
    _btn_styles = (
        "body{margin:0;font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;}"
        ".copy-btn{white-space:nowrap;text-align:center;background:transparent;border:1.5px solid #1B1713;color:#1B1713;border-radius:6px;box-shadow:0 2px 0 #1B1713;"
        "min-height:44px;height:44px;min-width:168px;width:168px;padding:10px 18px;font-weight:600;"
        "font-size:16px;cursor:pointer;box-sizing:border-box;"
        "font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;}"
    )
    _btn_html = (
        f"<style>{_btn_styles}</style>"
        f'<button class="copy-btn" id="rolefit-copy">Copy summary</button>'
        f"<script>var b=document.getElementById('rolefit-copy'),t={_copy_js};"
        f"function done(){{b.textContent='Copied';}}"
        f"function fb(){{var ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';"
        f"ta.style.opacity='0';document.body.appendChild(ta);ta.select();"
        f"try{{document.execCommand('copy');}}catch(e){{}}document.body.removeChild(ta);done();}}"
        f"function fit(){{window.parent.postMessage({{isStreamlitMessage:true,"
        f"type:'streamlit:setFrameHeight',height:56}},'*');}}"
        f"window.addEventListener('load',fit);window.addEventListener('resize',fit);fit();"
        f"b.addEventListener('click',function(){{"
        f"if(navigator.clipboard&&navigator.clipboard.writeText){{"
        f"navigator.clipboard.writeText(t).then(done,fb);}}else{{fb();}}}});</script>"
    )
    # components.html renders in an iframe which does not strip <script>,
    # unlike st.html (which sanitizes scripts, so the Copy handler never runs).
    components.html(_btn_html, height=56, width=720)

    # --- Optional AI layer (server-side Gemini, opt-in), initial widget theme ---
    try:
        _ai_on = ai_configured()
    except Exception:
        _ai_on = False
    st.markdown("## Improve with AI (optional)", unsafe_allow_html=True)
    if _ai_on:
        st.markdown('<p class="small-note">Your CV and job text are sent to Google Gemini when you use AI. Offline mode sends nothing.</p>', unsafe_allow_html=True)
        if st.session_state.get("ai_result") is None:
            if st.button("Run AI check", key="ai_run", type="primary", use_container_width=True):
                with st.spinner("Asking AI to review your match..."):
                    try:
                        st.session_state.ai_result = analyze_with_gemini(st.session_state.get("cv_text", ""), st.session_state.get("job_text", ""))
                        st.session_state.ai_error = None
                    except RuntimeError as e:
                        st.session_state.ai_error = str(e)
                        st.session_state.ai_result = None
                st.rerun()
        else:
            _ai = st.session_state["ai_result"]
            _ai_score = int(_ai.get("overall_percent", 0))
            _ai_band = band_for_score(_ai_score)
            _ai_band_cls, _ai_bar_cls = _band_class(_ai_band)
            st.markdown(
                f'<div class="rolefit-card">'
                f'<p class="eyebrow">AI fit</p>'
                f'<div class="score-numeral {_ai_band_cls}">{_ai_score}%</div>'
                f'<div class="band-label {_ai_band_cls}">{_ai_band}</div>'
                f'<div class="verdict">{_ai.get("summary", "")}</div>'
                f'<div class="score-bar-track" role="progressbar" aria-valuenow="{_ai_score}" aria-valuemin="0" aria-valuemax="100" aria-label="AI fit"><div class="{_ai_bar_cls}" style="width: {_ai_score}%;"></div></div>'
                f'<div class="tape-scale"><span>0</span><span>50</span><span>100</span></div>'
                f"</div>",
                unsafe_allow_html=True,
            )
            if _ai.get("matched"):
                st.markdown("#### AI: skills matched\n" + _chips_html(_ai["matched"][:15], "chip-matched"), unsafe_allow_html=True)
            if _ai.get("missing"):
                st.markdown("#### AI: worth adding\n" + _chips_html(_ai["missing"][:15], "chip-missing"), unsafe_allow_html=True)
            if _ai.get("tailored_bullets"):
                st.markdown("#### AI: tailored CV bullets (copy-ready)")
                for _b in _ai["tailored_bullets"]:
                    st.markdown(f"- {_b}")
            st.markdown('<p class="small-note">AI result is an estimate. Keep the offline score above as your baseline.</p>', unsafe_allow_html=True)
            if st.button("Run AI again", key="ai_rerun"):
                st.session_state.ai_result = None
                st.session_state.ai_error = None
                st.rerun()
    else:
        st.markdown('<p class="small-note">AI mode: add GEMINI_API_KEY in Streamlit Secrets to enable. Offline scoring works without it.</p>', unsafe_allow_html=True)
    if st.session_state.get("ai_error"):
        st.markdown(f'<div class="amber-note">{st.session_state["ai_error"]}</div>', unsafe_allow_html=True)

    with st.expander("How this score works"):
        st.markdown(
            "RoleFit compares your CV and the job post word by word (TF-IDF cosine similarity) "
            "and checks a built-in list of skills. "
            "Raw text similarity on its own runs low (usually 0.1–0.4), so we calibrate it to a "
            f"0–100 score: raw similarity {result['raw_cosine']:.2f} and skill overlap "
            f"{int(round(result['skill_overlap'] * 100))}% combine into {score}%. "
            "Green skills are in both texts. Amber skills are in the job post but not your CV — "
            "add real evidence for them rather than just listing the words."
        )
        st.markdown('<p class="small-note">Offline scoring uses word matching plus a built-in skills list. Optional AI (Gemini) is off by default and only runs if the owner adds a key in Secrets.</p>', unsafe_allow_html=True)

    if st.button("Try another job", key="res_try_job", type="primary", use_container_width=True):
        # Widget tryAnotherJob: clear job only, keep CV, go to Input.
        _clear_inputs(clear_cv=False, clear_job=True)
        st.session_state.screen = "input"
        st.rerun()
    st.markdown('<div class="back-link">', unsafe_allow_html=True)
    if st.button("Start over", key="res_start"):
        # Widget startOver: clear BOTH fields, go Home empty.
        _clear_inputs(clear_cv=True, clear_job=True)
        st.session_state.screen = "home"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)



def main():
    _init_state()
    screen = st.session_state.get("screen", "home")
    if screen == "home":
        _home()
    elif screen == "input":
        _input()
    else:
        _results()


if __name__ == "__main__":
    main()
