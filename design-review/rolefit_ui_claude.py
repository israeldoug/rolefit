"""RoleFit UI (Quiet Ink). Paste sections into app.py, or run: streamlit run rolefit_ui.py

Assumes a recent Streamlit (1.40+). Replace analyze() with your matcher; it must return:
{"score": int, "wording": int, "matched": [str], "missing": [str], "total": int}
Edit BANDS to match your own band boundaries.
"""
import html, random
import streamlit as st
import streamlit.components.v1 as components

# ───────────────────────── 1. DATA ─────────────────────────
BANDS = [(0, 40, "Low"), (40, 60, "Partial"), (60, 80, "Good"), (80, 100, "Strong")]
SCORE_WEIGHTS = (0.7, 0.3)  # skills covered, wording match. Show the real weights to users.
SKILLS = ["Data Entry", "Filing", "Scheduling", "Microsoft Excel", "Google Sheets",
          "Zendesk", "Bookkeeping", "Attention to Detail", "Communication"]
SAMPLES = [  # first sample has deliberate gaps (Zendesk, Bookkeeping) so the demo shows "Worth adding"
    {"cv": "Office administrator, five years. Data entry and filing for a 40-person firm. Built Microsoft Excel and Google Sheets trackers, handled scheduling, strong attention to detail and clear communication with clients.",
     "job": "Office assistant wanted. You will do data entry, filing, scheduling and bookkeeping, use Microsoft Excel, Google Sheets and Zendesk, with attention to detail and good communication."},
    {"cv": "Records clerk. Data entry, filing, scheduling, Microsoft Excel, Google Sheets, Zendesk, bookkeeping, attention to detail, communication.",
     "job": "Records clerk needed: data entry, filing, Microsoft Excel, Google Sheets, attention to detail, communication."},
]

def band_of(score):
    return next((n for lo, hi, n in BANDS if lo <= score < hi), BANDS[-1][2])

def analyze(cv, job):  # STUB: swap for your real matcher
    c, j = cv.lower(), job.lower()
    need = [s for s in SKILLS if s.lower() in j]
    got = [s for s in need if s.lower() in c]
    cov = 100 * len(got) / max(len(need), 1)
    cw, jw = set(c.split()), set(j.split())
    wording = round(100 * len(cw & jw) / max(len(cw | jw), 1))
    score = round(SCORE_WEIGHTS[0] * cov + SCORE_WEIGHTS[1] * wording)
    return {"score": score, "wording": wording, "matched": got,
            "missing": [s for s in need if s not in got], "total": len(need)}

# ───────────────────────── 2. CSS ─────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600&display=swap');
:root{--paper:#F4EEE2;--ink:#1B1812;--wine:#8B1E3F;--tape:#E8DCC4;--card:#FFFDF8;--edge:#7D7362;--hair:#D9CCB0;--muted:#5C5648;--r:6px}
html,body,.stApp{background:var(--paper)}
#MainMenu,footer,[data-testid="stHeader"],[data-testid="stToolbar"]{display:none}
.block-container{max-width:680px;padding:40px 16px 96px}   /* 96px keeps content clear of Streamlit Cloud badges */
.stApp,.stApp p,.stApp label,.stApp li,.stApp summary{font-family:Inter,system-ui,sans-serif;color:var(--ink);font-size:1rem;line-height:1.55}
.stApp .rf-h1,.stApp .rf-h2,.stApp .rf-mark{font-family:Fraunces,Georgia,serif;font-weight:650;letter-spacing:-.01em;color:var(--ink);padding:0}
.stApp .rf-h1{font-size:2.5rem;line-height:1.1;margin:40px 0 16px}
.stApp .rf-h2{font-size:1.25rem;margin:48px 0 12px}
.stApp .rf-mark{font-size:1.5rem;margin:24px 0 0}
.rf-mark i{font-style:normal;color:var(--wine)}
.rf-muted,.stApp [data-testid="stCaptionContainer"]{color:var(--muted);font-size:.875rem}
.mobile-only{display:none}@media(max-width:640px){.mobile-only{display:inline}}

/* ruler (brand motif) */
.ruler{height:12px;background-color:var(--tape);background-repeat:no-repeat;background-size:100% 12px,100% 6px;
 background-image:repeating-linear-gradient(90deg,var(--ink) 0 1.5px,transparent 1.5px 64px),
 repeating-linear-gradient(90deg,transparent 0 32px,rgba(27,24,18,.5) 32px 33px,transparent 33px 64px)}

/* band bar with ticks at band boundaries */
.band .track{position:relative;height:14px;background:var(--tape);border-radius:2px}
.band .track b{position:absolute;inset:0 auto 0 0;background:var(--wine);border-radius:2px 0 0 2px}
.band .tick{position:absolute;top:-4px;bottom:-4px;width:1.5px;background:var(--ink);box-shadow:0 0 0 .5px var(--paper)}
.bandnames{display:flex;margin-top:10px;font-size:.8125rem;color:var(--muted)}
.bandnames span{padding-left:6px}.bandnames .on{color:var(--ink);font-weight:600}
.score{display:flex;align-items:baseline;gap:12px;margin:8px 0 20px}
.score .num{font:700 3.5rem/1 Fraunces,Georgia,serif}.score .lab{font-size:1.25rem}
.sub{display:grid;grid-template-columns:9rem 1fr 4.5rem;gap:12px;align-items:center;margin-top:12px;font-size:.9rem}
.sub .t{height:6px;background:var(--tape);border-radius:2px}.sub .t b{display:block;height:100%;background:var(--ink);border-radius:2px}
.sub span:last-child{text-align:right;color:var(--muted)}

/* cards, chips: solid = have, dashed = add */
.card{background:var(--card);border:1px solid var(--hair);border-radius:var(--r);padding:20px 24px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{border:1px solid var(--edge);background:var(--card);border-radius:var(--r);padding:6px 12px;font-size:.9rem}
.chip.have:before{content:"✓ ";color:var(--wine);font-weight:700}
.chip.add{border-style:dashed;background:transparent}.chip.add:before{content:"+ ";color:var(--wine);font-weight:700}
details summary{cursor:pointer;color:var(--wine);text-decoration:underline;margin-top:16px;list-style:none}
details summary::-webkit-details-marker{display:none}
details[open] .when-closed,details:not([open]) .when-open{display:none}
.steps{list-style:none;margin:0;padding:0;border-top:1px solid var(--edge)}
.steps li{display:grid;grid-template-columns:2rem 1fr;gap:8px;padding:14px 0;border-bottom:1px solid var(--hair)}
.steps li:before{content:attr(data-n);font:650 1.25rem/1.3 Fraunces,Georgia,serif;color:var(--wine)}

/* buttons */
[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-secondary"]{min-height:48px;border-radius:var(--r);border:1.5px solid var(--edge);font-weight:500}
[data-testid="stBaseButton-primary"]{background:var(--wine);border-color:var(--wine);color:#fff}
[data-testid="stBaseButton-secondary"]{background:var(--card);color:var(--ink)}
[data-testid="stBaseButton-primary"]:disabled{background:var(--tape);border-color:var(--hair);color:var(--muted)}
[data-testid="stBaseButton-tertiary"]{background:none;border:0;min-height:0;padding:0;color:var(--wine);text-decoration:underline}
[data-testid^="stBaseButton"] p{color:inherit}
:focus-visible{outline:2px solid var(--wine)!important;outline-offset:2px}

/* tabs: underline style, no black pill */
[data-baseweb="tab-list"]{gap:24px;border-bottom:1px solid var(--edge)}
button[data-baseweb="tab"]{background:none;height:44px;padding:0}
button[data-baseweb="tab"] p{color:var(--muted);font-weight:500}
button[data-baseweb="tab"][aria-selected="true"] p{color:var(--ink);font-weight:600}
[data-baseweb="tab-highlight"]{background:var(--wine);height:3px}
[data-baseweb="tab-border"]{display:none}

/* inputs */
[data-baseweb="textarea"],[data-baseweb="base-input"]{background:var(--card);border:1px solid var(--edge);border-radius:var(--r)}
[data-testid="stTextArea"] textarea{background:var(--card);font-size:1rem;line-height:1.5}
[data-testid="stTextArea"] textarea::placeholder{color:#6B6355;opacity:1}
"""

def inject_css(max_width=None):
    extra = f".block-container{{max-width:{max_width}px}}" if max_width else ""
    st.markdown(f"<style>{CSS}{extra}</style>", unsafe_allow_html=True)

# ───────────────────────── 3. COMPONENTS ─────────────────────────
def header():  # identical on every page
    st.markdown('<div class="ruler" aria-hidden="true"></div><div class="rf-mark">Role<i>Fit</i></div>',
                unsafe_allow_html=True)

def band_bar(score):
    ticks = "".join(f'<i class="tick" style="left:{lo}%"></i>' for lo, _, _ in BANDS[1:])
    names = "".join(f'<span class="{"on" if n == band_of(score) else ""}" style="width:{hi - lo}%">{n}</span>'
                    for lo, hi, n in BANDS)
    return (f'<div class="band" role="meter" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{score}" '
            f'aria-label="Overall fit {score} percent, {band_of(score)}">'
            f'<div class="track"><b style="width:{score}%"></b>{ticks}</div><div class="bandnames">{names}</div></div>')

def sub_row(label, pct, note):
    return (f'<div class="sub"><span>{label}</span><div class="t"><b style="width:{pct}%"></b></div>'
            f'<span>{note}</span></div>')

def chips(items, kind="have", show=8):
    one = lambda s: f'<span class="chip {kind}">{html.escape(s)}</span>'
    head = f'<div class="chips">{"".join(one(s) for s in items[:show])}</div>'
    if len(items) <= show:
        return head
    rest = f'<div class="chips" style="margin-top:8px">{"".join(one(s) for s in items[show:])}</div>'
    return (f'<details>{head}{rest}<summary><span class="when-closed">Show all {len(items)} skills</span>'
            f'<span class="when-open">Show fewer</span></summary></details>')

def join_and(xs):
    return xs[0] if len(xs) < 2 else ", ".join(xs[:-1]) + " and " + xs[-1]

def summary_text(r):  # first person, paste-ready for a cover letter
    top = join_and(r["matched"][:4])
    if not r["missing"]:
        return f"My CV covers all {r['total']} skills listed in the post, including {top}."
    return (f"My CV covers {len(r['matched'])} of the {r['total']} skills listed in the post, including {top}. "
            f"Still to add: {join_and(r['missing'][:3])}.")

def copy_button(text, label="Copy summary"):  # real clipboard copy, label flips to "Copied"
    safe = html.escape(text, quote=True)
    components.html(f"""
<button id="b" data-t="{safe}" style="font:500 16px Inter,system-ui,sans-serif;min-height:48px;padding:0 20px;
 background:#FFFDF8;color:#1B1812;border:1.5px solid #7D7362;border-radius:6px;cursor:pointer">{label}</button>
<script>
const b=document.getElementById('b');
b.onclick=async()=>{{const t=b.dataset.t;
 try{{await navigator.clipboard.writeText(t)}}catch(e){{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()}}
 b.textContent='Copied';setTimeout(()=>b.textContent='{label}',2000)}};
</script>""", height=60)

# ───────────────────────── 4. PAGES ─────────────────────────
def go(page): st.session_state.page = page

def load_sample():
    s = random.choice(SAMPLES)
    st.session_state.update(cv_text=s["cv"], job_text=s["job"], sample=True, page="input")

def clear_inputs():
    st.session_state.update(cv_text="", job_text="", sample=False)

def run():
    st.session_state.result = analyze(st.session_state.cv_text, st.session_state.job_text)
    go("results")

def match_another():  # keep the CV, clear only the job post
    st.session_state.update(job_text="", sample=False, page="input")

def render_home():
    header()
    st.markdown('<h1 class="rf-h1">See how your CV fits the role.</h1>'
                '<p>Free, private, no sign-up. Add your CV and the job post, and see exactly where you line up.</p>',
                unsafe_allow_html=True)
    a, b = st.columns(2)
    a.button("Match my CV", type="primary", use_container_width=True, on_click=go, args=("input",))
    b.button("Try sample data", use_container_width=True, on_click=load_sample)
    st.caption("Sample data loads an example CV and job post so you can see how it works. "
               "Text and PDFs are read in memory during your session and never stored.")
    st.markdown('<h2 class="rf-h2">How it works</h2><ol class="steps">'
                '<li data-n="1">Paste your CV and the job post, or upload PDFs.</li>'
                '<li data-n="2">See your overall fit and which skills the post asks for.</li>'
                '<li data-n="3">Add what is missing, then copy a summary for your application.</li></ol>',
                unsafe_allow_html=True)

def source_box(title, key, placeholder):
    st.markdown(f'<h2 class="rf-h2" style="margin-top:32px">{title}</h2>', unsafe_allow_html=True)
    paste, upload = st.tabs(["Paste text", "Upload PDF"])
    with paste:
        st.text_area(title, key=key, height=320, placeholder=placeholder, label_visibility="collapsed")
        st.caption(f"{len(st.session_state.get(key, '').split())} words")
    with upload:
        st.caption("PDFs are read in memory and never stored.")
        f = st.file_uploader(f"{title} PDF", type="pdf", key=key + "_pdf", label_visibility="collapsed")
        if f:  # plug in your own PDF extractor here if you have one
            from pypdf import PdfReader
            st.session_state[key] = "\n".join(p.extract_text() or "" for p in PdfReader(f).pages)
            st.caption("PDF read. Switch to Paste text to review it.")

def render_input():
    st.markdown("<style>.block-container{max-width:1040px}</style>", unsafe_allow_html=True)
    header()
    st.markdown('<h1 class="rf-h1" style="font-size:2rem">Add your CV and the job post</h1>'
                '<p>Paste text or upload a PDF.<span class="mobile-only"> Pasting is easiest on a phone.</span></p>',
                unsafe_allow_html=True)
    if st.session_state.get("sample"):
        n, c = st.columns([5, 1], vertical_alignment="center")
        n.markdown('<div class="card">Sample CV and job post loaded. Replace them with your own, or press Match my CV.</div>',
                   unsafe_allow_html=True)
        c.button("Clear", type="tertiary", on_click=clear_inputs)
    left, right = st.columns(2, gap="large")
    with left:  source_box("Your CV", "cv_text", "Paste your CV text here…")
    with right: source_box("Job post", "job_text", "Paste the job post here…")
    ready = bool(st.session_state.get("cv_text", "").strip() and st.session_state.get("job_text", "").strip())
    st.button("Match my CV", type="primary", disabled=not ready, on_click=run)
    if not ready:
        st.caption("Add both your CV and the job post to continue.")

def render_results():
    r = st.session_state.get("result")
    if not r:
        return go("home")
    header()
    s = r["score"]
    st.markdown(f'<h1 class="rf-h1" style="font-size:2rem">Overall fit</h1>'
                f'<div class="score"><span class="num">{s}%</span><span class="lab">{band_of(s)}</span></div>'
                f'{band_bar(s)}'
                f'<div style="margin-top:24px">'
                f'{sub_row("Skills covered", round(100 * len(r["matched"]) / max(r["total"], 1)), f"{len(r["matched"])} of {r["total"]}")}'
                f'{sub_row("Wording match", r["wording"], f"{r["wording"]}%")}</div>'
                f'<p class="rf-muted" style="margin-top:16px">Overall fit is {round(SCORE_WEIGHTS[0]*100)}% skills covered and '
                f'{round(SCORE_WEIGHTS[1]*100)}% wording match. It compares keywords; it is not how a recruiter will read your CV.</p>',
                unsafe_allow_html=True)
    st.markdown('<h2 class="rf-h2">Worth adding to your CV</h2>', unsafe_allow_html=True)
    if r["missing"]:
        st.markdown(chips(r["missing"], "add", show=12), unsafe_allow_html=True)
    else:
        st.markdown('<p class="rf-muted">Nothing missing. Every skill the post lists is in your CV.</p>', unsafe_allow_html=True)
    st.markdown('<h2 class="rf-h2">Skills you already have for this role</h2>', unsafe_allow_html=True)
    st.markdown(chips(r["matched"], "have"), unsafe_allow_html=True)  # pass matched sorted by importance in the post
    st.markdown('<h2 class="rf-h2">Summary for your application</h2>'
                f'<div class="card">{html.escape(summary_text(r))}</div>', unsafe_allow_html=True)
    copy_button(summary_text(r))
    st.button("Match another job", type="primary", on_click=match_another)

# ───────────────────────── 5. APP ─────────────────────────
if __name__ == "__main__":
    st.set_page_config(page_title="RoleFit", layout="centered")
    st.session_state.setdefault("page", "home")
    inject_css()
    {"home": render_home, "input": render_input, "results": render_results}[st.session_state.page]()
