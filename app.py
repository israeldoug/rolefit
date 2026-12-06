"""RoleFit - See how your CV fits the role. Atelier design (ported from the Wabi widget) + optional AI layer."""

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
/* Atelier (from Wabi widget v7): warm paper, hibiscus, Fraunces display, Inter UI. Scoped font rules keep Material Symbols intact. */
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
.block-container { max-width: 680px !important; padding-top: 1.5rem !important; padding-bottom: 96px !important; }
h1 { font-size: 32px !important; line-height: 36px !important; font-weight: 600 !important; letter-spacing: -0.01em !important; margin: 0 0 12px 0 !important; text-wrap: balance !important; }
@media (max-width: 640px) { h1 { font-size: 28px !important; line-height: 34px !important; } }
.screen-title { font-size: 28px !important; line-height: 34px !important; font-weight: 600 !important; margin: 0 0 12px 0 !important; font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; }
h2 { font-size: 20px !important; line-height: 26px !important; font-weight: 600 !important; margin: 48px 0 12px 0 !important; }
h3 { font-size: 20px !important; line-height: 26px !important; font-weight: 600 !important; margin: 32px 0 12px 0 !important; font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; }
h4 { font-size: 16px !important; line-height: 24px !important; font-weight: 600 !important; margin: 20px 0 8px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
p, li, .stMarkdown { font-size: 16px !important; line-height: 24px !important; }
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
.chip-matched { background: #8B1E3F; color: #FFFDF8; border-color: #8B1E3F; }
.chip-missing { background: transparent; color: #8B1E3F; border-style: dashed; border-width: 1.5px; border-color: #8B1E3F; }
.score-numeral { font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; font-size: 64px; font-weight: 700; line-height: 1; font-variant-numeric: lining-nums; }
@media (min-width: 640px) { .score-numeral { font-size: 72px; } }
.band-strong { color: #1F6B45; }
.band-good { color: #A8700C; }
.band-early { color: #A8700C; }
.score-bar-track { background: #EADFC6; border-radius: 3px; height: 24px; width: 100%; margin: 12px 0; position: relative; overflow: hidden; }
.score-bar-track::after { content: ""; position: absolute; inset: 0; pointer-events: none; background-image: repeating-linear-gradient(90deg, rgba(27,23,19,.75) 0 1.5px, transparent 1.5px 10%), repeating-linear-gradient(90deg, rgba(27,23,19,.4) 0 1px, transparent 1px 5%); background-size: 100% 12px, 100% 7px; background-repeat: no-repeat; background-position: left bottom; }
.score-bar-fill-strong { background: #1F6B45; height: 100%; position: relative; }
.score-bar-fill-good { background: #A8700C; height: 100%; position: relative; }
.score-bar-fill-early { background: #A8700C; height: 100%; position: relative; }
.score-bar-fill-strong::after, .score-bar-fill-good::after, .score-bar-fill-early::after { content: ""; position: absolute; right: -1px; top: -6px; bottom: -6px; width: 2px; background: #1B1713; }
.tape-scale { display: flex; justify-content: space-between; margin-top: 6px; font: 500 14px/20px Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #5A5246; }
.band-tick { position: absolute; top: -4px; bottom: -4px; width: 2px; background: #1B1713; opacity: 0.85; pointer-events: none; }
.band-caption { margin: 6px 0 0 0; font: 500 13px/18px Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #5A5246; }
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
[class*="st-key-res_start"] { display: flex; }
[data-testid="stExpander"] summary { min-height: 44px !important; display: flex; align-items: center; }
[data-testid="stExpander"], [data-testid="stExpander"] details, [data-testid="stExpander"] summary { background-color: #FFFDF8 !important; }
[data-testid="stExpander"] { border: 1px solid #D8CDB8 !important; border-radius: 8px !important; }
[data-testid="stExpander"] summary p { font-size: 16px !important; font-weight: 600 !important; }
.stTabs { background: transparent; }
.stTabs [data-testid="stTab"] { min-height: 44px !important; height: 44px !important; font-weight: 600; font-size: 16px !important; color: #1B1713; background: #FFFDF8; border: 1.5px solid #1B1713; border-radius: 6px; padding: 0 18px; margin: 0 8px 8px 0; }
.stTabs [data-testid="stTab"]:hover { background: rgba(27,23,19,.05); }
.stTabs [data-testid="stTab"][aria-selected="true"] { background: #1B1713 !important; color: #FFFDF8 !important; }
.stTabs [data-testid="stTab"][aria-selected="true"]:hover { background: #1B1713 !important; }
.stTabs [data-testid="stTab"][aria-selected="true"] * { color: #FFFDF8 !important; }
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
.copy-btn { white-space: nowrap !important; background: transparent !important; border: 1.5px solid #1B1713 !important; color: #1B1713 !important; border-radius: 6px !important; box-shadow: 0 2px 0 #1B1713 !important; min-height: 44px !important; height: 44px !important; min-width: 168px !important; width: 168px !important; text-align: center !important; padding: 10px 18px !important; font-weight: 600 !important; font-size: 16px !important; cursor: pointer !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
[data-testid="stAlert"], [data-testid="stAlert"] * { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; font-size: 16px !important; line-height: 1.5 !important; }
[data-testid="stFileUploaderDropzone"] { background: #FFFDF8 !important; border: 1.5px dashed #8F8472 !important; border-radius: 6px !important; }
[data-testid="stFileUploader"] button, [data-testid="stFileUploaderDropzone"] button { min-height: 44px !important; height: 44px !important; }
.screen-title { overflow-wrap: break-word !important; }
[class*="st-key-res_start"] { justify-content: flex-start !important; }
@media (max-width: 640px) { [data-testid="stElementContainer"] iframe { height: 56px !important; } }
@media (min-width: 641px) { [data-testid="stElementContainer"] iframe { height: 56px !important; } }
.home-h1 { font-size: 32px !important; line-height: 36px !important; font-weight: 600 !important; letter-spacing: -0.01em !important; margin: 0 0 12px 0 !important; font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; }
@media (min-width: 640px) { .home-h1 { font-size: 40px !important; line-height: 44px !important; } }
.mobile-br { display: none; }
@media (max-width: 640px) { .home-h1 { font-size: 28px !important; line-height: 34px !important; } .mobile-br { display: inline; } .how-row { flex-direction: column !important; } .how-row .rolefit-card { width: 100% !important; } }
.how-row { display: flex; gap: 12px; align-items: stretch; }
.how-row .rolefit-card { flex: 1 1 0; margin: 0 !important; }
.how-num { font-family: Fraunces, "Iowan Old Style", "Palatino Linotype", Georgia, serif !important; font-weight: 700 !important; font-size: 28px !important; line-height: 32px !important; color: #8B1E3F !important; display: block !important; margin-bottom: 8px !important; }
.how-title { font-size: 16px !important; font-weight: 600 !important; display: block !important; margin-bottom: 4px !important; }
.lede { font-size: 16px !important; line-height: 24px !important; margin: 0 0 16px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.helper { font-size: 16px !important; line-height: 24px !important; margin: 0 0 8px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.count { margin: 8px 0 0 !important; font-size: 14px !important; line-height: 20px !important; color: #5A5246 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.count.warn { color: #7A4B05 !important; }
.privacy { display: flex; align-items: center; gap: 6px; font-size: 14px !important; line-height: 20px !important; color: #5A5246 !important; margin: 0 0 8px 0 !important; }
.note-ok { background: #E3F1E7; border: 1px solid #B9DCC4; color: #17523A; border-radius: 6px; padding: 12px 14px; font-size: 16px; line-height: 24px; margin: 12px 0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.how-body { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.how-row .rolefit-card { display: flex; gap: 12px; align-items: flex-start; }
.how-num { flex: none; min-width: 32px; }
@media (min-width: 640px) { .how-row .rolefit-card { flex-direction: column; gap: 8px; align-items: stretch; } }
/* Underline tabs: ink text, 3px burgundy underline (Claude) */
[data-testid="stTabs"] [role="tablist"] { display: flex !important; gap: 24px !important; border: none !important; border-bottom: 1px solid #D9CCB0 !important; margin: 0 0 12px 0 !important; background: transparent !important; }
[data-testid="stTabs"] [role="tab"] { background: transparent !important; color: #1B1713 !important; border: none !important; border-radius: 0 !important; padding: 0 4px 10px !important; margin: 0 !important; min-height: 44px !important; font-weight: 500; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { color: #1B1713 !important; background: transparent !important; box-shadow: inset 0 -3px 0 #8B1E3F !important; font-weight: 600 !important; }
.amber-note { background: #FBEBCB; border: 1px solid #EBCB8B; color: #7A4B05; border-radius: 6px; padding: 12px 14px; font-size: 16px; line-height: 24px; margin: 12px 0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.mobile-only{display:none}@media(max-width:640px){.mobile-only{display:inline}}
.steps{list-style:none;margin:12px 0;padding:0;border-top:1px solid #D9CCB0}
.steps li{display:grid;grid-template-columns:2rem 1fr;gap:8px;padding:14px 0;border-bottom:1px solid #D9CCB0}
.steps li:before{content:attr(data-n);font-family:Fraunces,"Iowan Old Style","Palatino Linotype",Georgia,serif;color:#8B1E3F;font-weight:700;font-size:22px;line-height:1.3}
.steps .t{font-weight:600}
.sub{display:grid;grid-template-columns:11rem 1fr 5rem;gap:12px;align-items:center;margin-top:12px;font-size:14px;line-height:20px;color:#1B1713}
.sub .btrack{height:6px;background:#EADFC6;border-radius:2px}
.sub .btrack b{display:block;height:100%;background:#1B1713;border-radius:2px}
.sub span:last-child{text-align:right;color:#5A5246}
[class*="st-key-show_all_toggle"] button{padding-left:0 !important;margin-left:0 !important}
</style>
"""

st.markdown(ATELIER_CSS, unsafe_allow_html=True)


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


def _clear_sample():
    # Claude: sample notice gets a Clear link. Clear fields, stay on Input.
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
    st.markdown('<h1 class="home-h1">See how your CV<br class="mobile-br"> fits the role.</h1>', unsafe_allow_html=True)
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

    st.markdown('<p class="helper">Loads a sample CV and job post so you can see how it works.</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="privacy">{_LOCK_SVG}<span>Files are processed in memory during your session and never stored.</span></p>', unsafe_allow_html=True)
    st.markdown("### How it works")
    st.markdown(
        '<ol class="steps">'
        '<li data-n="1"><span><span class="t">Add your CV.</span> Upload a PDF or paste your CV text.</span></li>'
        '<li data-n="2"><span><span class="t">Add the job post.</span> Paste the job post or upload its PDF.</span></li>'
        '<li data-n="3"><span><span class="t">See where you stand.</span> Your score, what you already have, and what to add.</span></li>'
        '</ol>',
        unsafe_allow_html=True,
    )


def _input():
    st.markdown('<div class="tape-strip" aria-hidden="true"></div>', unsafe_allow_html=True)
    st.markdown('<p class="wordmark">Role<b>Fit</b></p>', unsafe_allow_html=True)
    st.markdown('<style>.block-container{max-width:1040px !important}</style>', unsafe_allow_html=True)
    st.markdown('<h1 class="screen-title">Add your CV and the job post</h1>', unsafe_allow_html=True)
    st.markdown('<p class="helper">Paste text or upload a PDF.<span class="mobile-only"> Pasting is easiest on a phone.</span></p>', unsafe_allow_html=True)

    cv_text = ""
    job_text = ""

    cv_col, job_col = st.columns(2, gap="large")

    with cv_col:
        st.markdown("### Your CV")
        cv_tabs = st.tabs(["Paste text", "Upload PDF"])
        with cv_tabs[0]:
            cv_paste = st.text_area("Paste your CV", height=320, key="cv_paste", placeholder="Paste your CV text here...", label_visibility="collapsed")
            if cv_paste and cv_paste.strip():
                cv_text = cv_paste
            _cv_words = count_words(cv_paste or "")
            if _cv_words > 0:
                if _cv_words < MIN_WORDS:
                    st.markdown(f'<p class="count warn">{_cv_words} words \u2014 add at least {MIN_WORDS - _cv_words} more.</p>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<p class="count">{_cv_words} words</p>', unsafe_allow_html=True)
        with cv_tabs[1]:
            st.markdown('<p class="small-note">PDF up to 5MB. PDFs are read in memory and never stored.</p>', unsafe_allow_html=True)
            cv_file = st.file_uploader("CV PDF", type=["pdf"], key="cv_file", label_visibility="collapsed")
            if cv_file is not None:
                t, err = _read_upload_text(cv_file, "CV")
                if err:
                    if "couldn't read" in err or "Could not read" in err or "No text" in err or "quite short" in err:
                        st.markdown(f'<div class="amber-note">{err}</div>', unsafe_allow_html=True)
                    else:
                        st.error(err)
                else:
                    cv_text = t
                    st.success(f"CV read: about {len(t.split())} words.")

    with job_col:
        st.markdown("### Job post")
        job_tabs = st.tabs(["Paste text", "Upload PDF"])
        with job_tabs[0]:
            job_paste = st.text_area("Paste the job post", height=320, key="job_paste", placeholder="Paste the job description here...", label_visibility="collapsed")
            if job_paste and job_paste.strip():
                job_text = job_paste
            _job_words = count_words(job_paste or "")
            if _job_words > 0:
                if _job_words < MIN_WORDS:
                    st.markdown(f'<p class="count warn">{_job_words} words \u2014 add at least {MIN_WORDS - _job_words} more.</p>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<p class="count">{_job_words} words</p>', unsafe_allow_html=True)
        with job_tabs[1]:
            st.markdown('<p class="small-note">PDF up to 5MB. PDFs are read in memory and never stored.</p>', unsafe_allow_html=True)
            job_file = st.file_uploader("Job PDF", type=["pdf"], key="job_file", label_visibility="collapsed")
            if job_file is not None:
                t, err = _read_upload_text(job_file, "Job")
                if err:
                    if "couldn't read" in err or "Could not read" in err or "No text" in err or "quite short" in err:
                        st.markdown(f'<div class="amber-note">{err}</div>', unsafe_allow_html=True)
                    else:
                        st.error(err)
                else:
                    job_text = t
                    st.success(f"Job post read: about {len(t.split())} words.")

    # Widget sample note: green "Sample X/10 added - review, then Analyze".
    # Clear the title if the user edited a filled sample by hand.
    if st.session_state.get("sample_title"):
        _saved_cv = st.session_state.get("cv_text", "")
        _saved_job = st.session_state.get("job_text", "")
        if (_saved_cv and cv_text and cv_text != _saved_cv) or (_saved_job and job_text and job_text != _saved_job):
            st.session_state.sample_title = None
    if st.session_state.get("sample_title"):
        _n_col, _c_col = st.columns([5, 1], vertical_alignment="center")
        with _n_col:
            st.markdown(f'<div class="note-ok">{st.session_state.sample_title} loaded. Replace it with your own, or press Match my CV.</div>', unsafe_allow_html=True)
        with _c_col:
            st.button("Clear", key="clear_sample", type="tertiary", on_click=_clear_sample)

    analyze_disabled = not (cv_text and job_text)
    if analyze_disabled:
        if cv_text and not job_text:
            _helper = "Add the job post to enable Match my CV."
        elif job_text and not cv_text:
            _helper = "Add your CV to enable Match my CV."
        else:
            _helper = "Add both your CV and the job post to enable Match my CV."
        st.markdown(f'<p class="small-note">{_helper}</p>', unsafe_allow_html=True)
    if st.button("Match my CV", key="analyze", type="primary", use_container_width=True, disabled=analyze_disabled):
        errors = []
        if not cv_text:
            errors.append("Add your CV first (upload a PDF or paste text).")
        else:
            werr = validate_word_count(cv_text, MIN_WORDS)
            if werr:
                errors.append(f"CV: {werr}")
        if not job_text:
            errors.append("Add the job post first (paste text or upload a PDF).")
        else:
            werr = validate_word_count(job_text, MIN_WORDS)
            if werr:
                errors.append(f"Job post: {werr}")

        if errors:
            for e in errors:
                st.markdown(f'<div class="amber-note">{e}</div>', unsafe_allow_html=True)
            return

        with st.spinner("Analyzing your match..."):
            try:
                st.session_state.cv_text = cv_text
                st.session_state.job_text = job_text
                st.session_state.result = compute_match(cv_text, job_text)
                st.session_state.ai_result = None
                st.session_state.ai_error = None
            except ValueError as ve:
                st.markdown(f'<div class="amber-note">{ve}</div>', unsafe_allow_html=True)
                return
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
        st.warning("No result yet. Add a CV and job post first.")
        if st.button("Go to input", key="res_go_input", type="primary"):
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
        f'<div class="small-note" style="margin: 0 0 6px 0;">Overall fit</div>'
        f'<div class="score-numeral {band_cls}">{score}%</div>'
        f'<div class="{band_cls}" style="font-weight:600; font-size:20px; margin: 8px 0;">{band}</div>'
        f'<div style="margin: 8px 0 4px 0;">{result["verdict"]}</div>'
        f'<div class="score-bar-track" role="progressbar" aria-valuenow="{score}" aria-valuemin="0" aria-valuemax="100" aria-label="Overall fit"><div class="{bar_cls}" style="width: {score}%;"></div><span class="band-tick" style="left: 40%;"></span><span class="band-tick" style="left: 70%;"></span></div>'
        f'<div class="tape-scale"><span>0</span><span>50</span><span>100</span></div>'
        f'<p class="band-caption">Bands: Early below 40 &middot; Good 40&ndash;69 &middot; Strong 70+ (ticks on the bar)</p>'
        f'<div class="sub"><span>Skills covered</span><div class="btrack"><b style="width:{int(round(100 * result["matched_count"] / max(result["job_skill_count"], 1)))}%"></b></div><span>{result["matched_count"]} of {result["job_skill_count"]}</span></div>'
        f'<div class="sub"><span>Wording match</span><div class="btrack"><b style="width:{int(round(min(100, result["raw_cosine"] * 200)))}%"></b></div><span>{result["raw_cosine"]:.2f} raw</span></div>'
        f'<p class="small-note">Overall = 40% skills covered + 60% wording match (calibrated). It compares keywords; it is not how a recruiter will read your CV.</p>'
        f"</div>",
        unsafe_allow_html=True,
    )
    matched_list = result["matched_skills"]
    preview_count = min(8, len(matched_list))
    # Widget Results order: Worth adding FIRST, then Skills you already have.
    # (Streamlit previously had this reversed, which read differently from the widget.)
    st.markdown("### Worth adding to your CV\n" + (_chips_html(result["missing_skills"][:15], "chip-missing") if result["missing_skills"] else '<span class="small-note">Nothing missing \u2014 every skill the post lists is in your CV.</span>'), unsafe_allow_html=True)
    if len(result["missing_skills"]) > 15:
        st.markdown(f'<p class="small-note">+ {len(result["missing_skills"]) - 15} more missing skills in the full list below.</p>', unsafe_allow_html=True)
        st.markdown(_chips_html(result["missing_skills"][15:], "chip-missing"), unsafe_allow_html=True)

    st.markdown("### Skills you already have for this role\n" + _chips_html(matched_list[:preview_count], "chip-matched"), unsafe_allow_html=True)
    if len(matched_list) > preview_count:
        if "show_all_matched" not in st.session_state:
            st.session_state.show_all_matched = False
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
    # Batch C fix: keep card + text in the page (Inter, no iframe inset/clip),
    # only the Copy button lives in the iframe (scripts survive there).
    st.markdown(
        f'<div class="rolefit-card" style="margin-bottom:12px;"><p style="font-weight:600; margin:0 0 8px 0;">Summary for your application</p><p class="summary-text">{_summary_esc}</p></div>',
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

    # --- Optional AI layer (server-side Gemini, opt-in) ---
    try:
        _ai_on = ai_configured()
    except Exception:
        _ai_on = False
    st.markdown("### Improve with AI (optional)", unsafe_allow_html=True)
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
                f'<div class="small-note" style="margin: 0 0 6px 0;">AI fit</div>'
                f'<div class="score-numeral {_ai_band_cls}">{_ai_score}%</div>'
                f'<div class="{_ai_band_cls}" style="font-weight:600; font-size:20px; margin: 8px 0;">{_ai_band}</div>'
                f'<div style="margin: 8px 0 4px 0;">{_ai.get("summary", "")}</div>'
                f'<div class="score-bar-track" role="progressbar" aria-valuenow="{_ai_score}" aria-valuemin="0" aria-valuemax="100" aria-label="AI fit"><div class="{_ai_bar_cls}" style="width: {_ai_score}%;"></div><span class="band-tick" style="left: 40%;"></span><span class="band-tick" style="left: 70%;"></span></div>'
                f'<div class="tape-scale"><span>0</span><span>50</span><span>100</span></div>'
                f'<p class="band-caption">Bands: Early below 40 &middot; Good 40&ndash;69 &middot; Strong 70+ (ticks on the bar)</p>'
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

    if st.button("Match another job", key="res_try_job", type="primary", use_container_width=True):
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
