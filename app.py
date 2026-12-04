"""RoleFit - See how your CV fits the role. Quiet Ink design."""

import streamlit as st
import streamlit.components.v1 as components

from matcher import (
    MAX_FILE_MB,
    MIN_WORDS,
    band_for_score,
    compute_match,
    extract_text_from_pdf_bytes,
    validate_file_size,
    validate_word_count,
)
from sample_data import SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT
from ai_analysis import analyze_with_gemini, ai_configured

st.set_page_config(
    page_title="RoleFit - See how your CV fits the role.",
    page_icon="◈",
    layout="centered",
    initial_sidebar_state="collapsed",
)

QUIET_INK_CSS = """
<style>
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap");
/* Fixed: scoped font (do NOT use * !important breaking Material Symbols) */
p, li, h1, h2, h3, label, button, input, textarea, .stMarkdown {
    font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
.block-container h1, .block-container h2, .block-container h3,
[data-testid="stHeading"] h1, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3,
[data-testid="stMarkdown"] h1, [data-testid="stMarkdown"] h2, [data-testid="stMarkdown"] h3 {
    font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}
[data-testid="stHeading"] a, h1 a, h2 a, h3 a { display: none !important; }
html, body, [data-testid="stAppViewContainer"] {
    font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
[data-testid="stIconMaterial"] {
    font-family: "Material Symbols Rounded", "Material Symbols", "Material Icons", sans-serif !important;
}
body { background: #FAFBFC; color: #14171F; }
[data-testid="stAppViewContainer"] { background: #FAFBFC; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { display: none !important; }
[data-testid="stSidebarCollapsedControl"] { display: none !important; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
[data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stDecoration"] { visibility: hidden; }
hr { margin: 16px 0 !important; } .block-container { max-width: 720px !important; padding-top: 1.5rem !important; padding-bottom: 3rem !important; }
h1 { font-size: 32px !important; line-height: 1.2 !important; font-weight: 700 !important; margin: 0 0 12px 0 !important; }
@media (max-width: 640px) { h1 { font-size: 28px !important; } }
.screen-title { font-size: 28px !important; line-height: 1.25 !important; font-weight: 700 !important; margin: 0 0 12px 0 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
h2 { font-size: 20px !important; line-height: 1.3 !important; font-weight: 600 !important; margin: 12px 0 12px 0 !important; }
h3 { font-size: 18px !important; line-height: 1.35 !important; font-weight: 600 !important; margin: 12px 0 12px 0 !important; }
p, li, .stMarkdown { font-size: 16px !important; line-height: 1.55 !important; }
.wordmark { font-size: 14px !important; font-weight: 700 !important; letter-spacing: 0.08em !important; text-transform: uppercase !important; color: #3B4CCA !important; margin: 0 0 10px 0 !important; line-height: 1.2 !important; }
.small-note { font-size: 14px !important; color: #5B6475; line-height: 1.5 !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.rolefit-card, .rolefit-card *, .chip { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.rolefit-card {
    background: #FFFFFF;
    border: 1px solid #E3E6EC;
    border-radius: 12px;
    padding: 24px;
    margin: 16px 0 !important;
}
.rolefit-hero { text-align: left; margin-bottom: 8px; }
.chip {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 14px !important;
    font-weight: 500;
    margin: 4px 4px 4px 0;
    border: 1px solid #E3E6EC;
}
.chip-matched { background: #E6F4EC; color: #176B47; border-color: #CDE8D8; }
.chip-missing { background: #FDF3E1; color: #8A5A0B; border-color: #F5E2B8; }
.score-numeral { font-size: 56px; font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; }
.band-strong { color: #1F8A5B; }
.band-good { color: #B7791F; }
.band-early { color: #B7791F; }
.score-bar-track { background: #F1F3F7; border-radius: 999px; height: 8px; width: 100%; margin: 12px 0; overflow: hidden; }
.score-bar-fill-strong { background: #1F8A5B; height: 100%; }
.score-bar-fill-good { background: #B7791F; height: 100%; }
.score-bar-fill-early { background: #B7791F; height: 100%; }
.stButton > button { border-radius: 10px; font-weight: 600; min-height: 44px !important; font-size: 16px !important; }
.stButton > button[data-baseweb="button"][kind="primary"] { background: #3B4CCA; border-color: #3B4CCA; }
.stButton > button[data-baseweb="button"][kind="primary"]:hover { background: #2F3DA8; border-color: #2F3DA8; }
.stButton > button[data-baseweb="button"][kind="primary"]:disabled { background: #C9CEEE; border-color: #C9CEEE; color: #FFFFFF; cursor: not-allowed; opacity: 1; }
[class*="st-key-show_all_toggle"] { margin-top: -8px !important; }
.back-link > button, [class*="st-key-input_back"] button, [class*="st-key-show_all_toggle"] button, [class*="st-key-res_start"] button {
    background: transparent !important; border: none !important; color: #3B4CCA !important;
    text-decoration: underline; font-weight: 500 !important; min-height: 44px !important; padding: 14px 8px !important; box-shadow: none !important; line-height: 1.4 !important;
}
.back-link > button:hover, [class*="st-key-input_back"] button:hover { background: transparent !important; color: #2F3DA8 !important; }
[class*="st-key-res_start"] { display: flex; }
[data-testid="stExpander"] summary { min-height: 44px !important; display: flex; align-items: center; }
[data-testid="stExpander"], [data-testid="stExpander"] details, [data-testid="stExpander"] summary { background-color: #FFFFFF !important; }
[data-testid="stExpander"] summary p { font-size: 16px !important; font-weight: 600 !important; }
.stTabs [data-baseweb="tab"] { font-weight: 500; min-height: 44px !important; height: 44px !important; font-size: 16px !important; } [data-testid="stTextArea"] > div { border: none !important; box-shadow: none !important; background: transparent !important; }
.stTextArea textarea {
    background-color: #FFFFFF !important; border: 1px solid #E3E6EC !important;
    border-radius: 10px !important; color: #14171F !important; font-size: 16px !important;
}
.stTextArea textarea:focus { border-color: #3B4CCA !important; box-shadow: 0 0 0 1px #3B4CCA !important; }
.stFileUploader { border-radius: 10px; }
[data-testid="stFileUploader"] {
    background-color: #FFFFFF !important; border: 1px solid #E3E6EC !important; border-radius: 10px !important; padding: 12px !important;
}
[data-testid="stFileUploader"] label { font-size: 16px !important; font-weight: 600 !important; }
[data-testid="stText"] { font-size: 16px !important; }
.summary-text { font-size: 16px !important; line-height: 1.6 !important; word-wrap: break-word !important; white-space: pre-wrap !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; margin: 0 0 12px 0 !important; }
.copy-btn { white-space: nowrap !important; background: #FFFFFF !important; border: 1px solid #3B4CCA !important; color: #3B4CCA !important; border-radius: 10px !important; min-height: 44px !important; height: 44px !important; min-width: 168px !important; width: 168px !important; text-align: center !important; padding: 10px 18px !important; font-weight: 600 !important; font-size: 16px !important; cursor: pointer !important; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
[data-testid="stAlert"], [data-testid="stAlert"] * { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; font-size: 16px !important; line-height: 1.5 !important; }
[data-testid="stFileUploaderDropzone"] { background: #FFFFFF !important; border: 1px solid #E3E6EC !important; border-radius: 10px !important; }
[data-testid="stFileUploader"] button, [data-testid="stFileUploaderDropzone"] button { min-height: 44px !important; height: 44px !important; }
.screen-title { overflow-wrap: break-word !important; }
[class*="st-key-res_start"] { justify-content: flex-start !important; }
@media (max-width: 640px) { [data-testid="stElementContainer"] iframe { height: 56px !important; } }
@media (min-width: 641px) { [data-testid="stElementContainer"] iframe { height: 56px !important; } }

.home-h1 { font-size: 32px !important; line-height: 1.2 !important; font-weight: 700 !important; margin: 0 0 12px 0 !important; }
.mobile-br { display: none; }
@media (max-width: 640px) { .home-h1 { font-size: 28px !important; } .mobile-br { display: inline; } .how-row { flex-direction: column !important; } .how-row .rolefit-card { width: 100% !important; } }
.how-row { display: flex; gap: 16px; align-items: stretch; }
.how-row .rolefit-card { flex: 1 1 0; margin: 0 !important; }
.amber-note { background: #FDF3E1; border: 1px solid #F5E2B8; color: #8A5A0B; border-radius: 10px; padding: 14px 16px; font-size: 16px; line-height: 1.5; margin: 12px 0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important; }
.built-by { margin-top: 32px !important; }
</style>
"""

st.markdown(QUIET_INK_CSS, unsafe_allow_html=True)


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


def _go(screen: str):
    st.session_state.screen = screen
    st.rerun()


def _chips_html(skills, css_class):
    if not skills:
        return '<span class="small-note">None found yet.</span>'
    return "".join(f'<span class="chip {css_class}">{s}</span>' for s in skills)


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


def _home():
    st.markdown('<div class="rolefit-hero">', unsafe_allow_html=True)
    st.markdown('<p class="wordmark">RoleFit</p>', unsafe_allow_html=True)
    st.markdown('<h1 class="home-h1">See how your CV<br class="mobile-br"> fits the role.</h1>', unsafe_allow_html=True)
    st.markdown("Free, private, no sign-up. Upload or paste your CV and a job post — see your overall fit and the skills to add.")
    st.markdown("</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Match my CV", key="home_match", type="primary", use_container_width=True):
            _go("input")
    with col2:
        if st.button("Try sample data", key="home_sample", use_container_width=True):
            with st.spinner("Scoring sample match..."):
                st.session_state.cv_text = SAMPLE_CV_TEXT
                st.session_state.job_text = SAMPLE_JOB_TEXT
                st.session_state.result = compute_match(SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT)
                st.session_state.ai_result = None
                st.session_state.ai_error = None
            _go("results")

    st.markdown('<p class="small-note">Files are processed in memory during your session and never stored.</p>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### How it works")
    st.markdown(
        '<div class="how-row">'
        '<div class="rolefit-card"><b>1. Add CV</b><br><span class="small-note">Upload a PDF or paste your CV text.</span></div>'
        '<div class="rolefit-card"><b>2. Add job</b><br><span class="small-note">Paste the job post or upload its PDF.</span></div>'
        '<div class="rolefit-card"><b>3. Get score</b><br><span class="small-note">See what matches and what\'s missing.</span></div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<p class="small-note built-by">Built by Israel Emoefe</p>', unsafe_allow_html=True)


def _input():
    st.markdown('<p class="wordmark">RoleFit</p>', unsafe_allow_html=True)
    st.markdown('<h1 class="screen-title">Add your CV and the job post</h1>', unsafe_allow_html=True)
    st.markdown('<p class="small-note">Files are processed in memory during your session and never stored.</p>', unsafe_allow_html=True)
    st.markdown('<p class="small-note">Paste text or upload a PDF. Pasting is easiest on a phone.</p>', unsafe_allow_html=True)

    cv_text = ""
    job_text = ""

    with st.container():
        st.markdown("### Your CV")
        cv_tabs = st.tabs(["Paste text", "Upload PDF"])
        with cv_tabs[0]:
            cv_paste = st.text_area("Paste your CV", height=200, key="cv_paste", placeholder="Paste your CV text here...", label_visibility="collapsed")
            if cv_paste and cv_paste.strip():
                cv_text = cv_paste
        with cv_tabs[1]:
            st.markdown('<p class="small-note">PDF up to 5MB.</p>', unsafe_allow_html=True)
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

    with st.container():
        st.markdown("### Job post")
        job_tabs = st.tabs(["Paste text", "Upload PDF"])
        with job_tabs[0]:
            job_paste = st.text_area("Paste the job post", height=200, key="job_paste", placeholder="Paste the job description here...", label_visibility="collapsed")
            if job_paste and job_paste.strip():
                job_text = job_paste
        with job_tabs[1]:
            st.markdown('<p class="small-note">PDF up to 5MB.</p>', unsafe_allow_html=True)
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

    analyze_disabled = not (cv_text and job_text)
    if analyze_disabled:
        if cv_text and not job_text:
            _helper = "Add the job post to enable Analyze match."
        elif job_text and not cv_text:
            _helper = "Add your CV to enable Analyze match."
        else:
            _helper = "Add both your CV and the job post to enable Analyze match."
        st.markdown(f'<p class="small-note">{_helper}</p>', unsafe_allow_html=True)
    if st.button("Analyze match", key="analyze", type="primary", use_container_width=True, disabled=analyze_disabled):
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

    st.markdown('<p class="wordmark">RoleFit</p>', unsafe_allow_html=True)
    st.markdown('<h1 class="screen-title">Your match</h1>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="rolefit-card">'
        f'<div class="small-note" style="margin: 0 0 6px 0;">Overall fit</div>'
        f'<div class="score-numeral {band_cls}">{score}%</div>'
        f'<div class="{band_cls}" style="font-weight:600; font-size:20px; margin: 8px 0;">{band}</div>'
        f'<div style="margin: 8px 0 4px 0;">{result["verdict"]}</div>'
        f'<div class="score-bar-track" role="progressbar" aria-valuenow="{score}" aria-valuemin="0" aria-valuemax="100" aria-label="Overall fit"><div class="{bar_cls}" style="width: {score}%;"></div></div>'
        f'<div class="small-note">Skills covered {result["matched_count"]} of {result["job_skill_count"]} — overall fit blends skills covered and how closely your wording matches the post.</div>'
        f"</div>",
        unsafe_allow_html=True,
    )
    matched_list = result["matched_skills"]
    preview_count = min(8, len(matched_list))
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

    st.markdown("### Worth adding to your CV\n" + _chips_html(result["missing_skills"][:15], "chip-missing"), unsafe_allow_html=True)
    if len(result["missing_skills"]) > 15:
        st.markdown(f'<p class="small-note">+ {len(result["missing_skills"]) - 15} more missing skills in the full list below.</p>', unsafe_allow_html=True)
        st.markdown(_chips_html(result["missing_skills"][15:], "chip-missing"), unsafe_allow_html=True)

    _summary = result["summary"]
    _summary_esc = _summary.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    _copy_js = __import__("json").dumps(_summary)
    # Batch C fix: keep card + text in the page (Inter, no iframe inset/clip),
    # only the Copy button lives in the iframe (scripts survive there).
    st.markdown(
        f'<div class="rolefit-card" style="margin-bottom:12px;"><p style="font-weight:600; margin:0 0 8px 0;">Quick summary (copy this)</p><p class="summary-text">{_summary_esc}</p></div>',
        unsafe_allow_html=True,
    )
    _btn_styles = (
        "body{margin:0;font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;}"
        ".copy-btn{white-space:nowrap;text-align:center;background:#FFFFFF;border:1px solid #3B4CCA;color:#3B4CCA;border-radius:10px;"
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
                f'<div class="score-bar-track" role="progressbar" aria-valuenow="{_ai_score}" aria-valuemin="0" aria-valuemax="100" aria-label="AI fit"><div class="{_ai_bar_cls}" style="width: {_ai_score}%;"></div></div>'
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
        st.session_state.job_text = ""
        st.session_state.result = None
        st.session_state.ai_result = None
        st.session_state.ai_error = None
        st.session_state.screen = "input"
        st.rerun()
    st.markdown('<div class="back-link">', unsafe_allow_html=True)
    if st.button("Start over", key="res_start"):
        st.session_state.cv_text = ""
        st.session_state.job_text = ""
        st.session_state.result = None
        st.session_state.ai_result = None
        st.session_state.ai_error = None
        st.session_state.screen = "home"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<p class="small-note built-by">Built by Israel Emoefe</p>', unsafe_allow_html=True)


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
