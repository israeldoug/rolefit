# RoleFit

**Live app:** [https://rolefit-dynihwccus2wujp6xxtqel.streamlit.app/](https://rolefit-dynihwccus2wujp6xxtqel.streamlit.app/)

AI CV/job matcher — offline scoring plus optional Gemini AI review.

See how your CV fits the role. Free, no sign-up. Offline scoring by default, optional AI if you add a key.

RoleFit is a web app that scores how well your CV matches a job post. Upload or paste both texts and you get a calibrated 0–100 match score, the skills you already have (green), the skills to add (amber), and a short copyable summary.

Built by Israel Emoefe — Web Developer / IT support, Warri, Nigeria.

## How scoring works

- Text is cleaned and normalised.
- Skills are extracted from a built-in dictionary of ~100 junior dev, IT support, office and soft skills (JavaScript, React, Python, HTML, CSS, Microsoft Excel, troubleshooting, inventory, and more). The dictionary is in `matcher.py` as `SKILL_ALIASES` and is easy to extend.
- TF-IDF cosine similarity compares the full CV text vs the job text.
- Skill overlap is `matched job skills / total job skills`.
- Raw TF-IDF cosine alone usually runs 0.1–0.4, which looks discouraging. RoleFit calibrates it: `score = 100 * (0.6 * min(1, raw*2.0) + 0.4 * skill_overlap)`, so a decent sample match lands around 55–85.
- Bands: 70+ Strong match, 40–69 Good potential, under 40 Early match. Wording stays calm — amber means opportunity, not failure.

## Optional AI (Gemini)

Offline scoring is the default and needs no key. If you want AI, RoleFit has an opt-in "Improve with AI" section on the Results screen.

- AI is server-side only. The key is read from `st.secrets["GEMINI_API_KEY"]` or the `GEMINI_API_KEY` environment variable. It is never hardcoded, never logged, and never committed to GitHub.
- When you tap "Run AI check", your CV and job text are sent to Google Gemini (generativelanguage.googleapis.com) and RoleFit shows an AI fit, skills matched / missing, and tailored CV bullets. If the call fails, the offline score stays visible.
- When you don't tap AI, nothing is sent anywhere. PDFs are still read in memory only.

To enable AI after deploying (see below), paste your free key in Streamlit Cloud > your app > Settings > Secrets as:

```
GEMINI_API_KEY = "your-key-here"
```

Locally, set the same in `.streamlit/secrets.toml` (gitignored) or as an env var. Never put the key in code.

## Run locally

```bash
cd rolefit
pip install -r requirements.txt
streamlit run app.py
# Optional: GEMINI_API_KEY=... streamlit run app.py
```

Then open the printed localhost URL. On a phone, paste text instead of uploading PDFs if that is easier.

## Test

```bash
python -m py_compile app.py matcher.py sample_data.py ai_analysis.py
python -m unittest discover -s tests -v
```

CLI smoke test of the matcher with the built-in sample:

```bash
python -c "from sample_data import SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT; from matcher import compute_match; r=compute_match(SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT); print(r)"
```

## Deploy free on Streamlit Cloud

1. Push this folder to GitHub as `israeldoug/rolefit` (branch `main`, main file `app.py`).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. New app → pick the repo `rolefit`, branch `main`, main file `app.py`.
4. Deploy. You get a public `*.streamlit.app` link for your CV.
5. Optional AI: in your app's Settings > Secrets, add `GEMINI_API_KEY = "your-key-here"` and reboot the app. No code change needed.

Streamlit free apps may sleep after inactivity and wake on the next visit. That is fine for a portfolio link.

## Privacy

Nothing you upload is saved after you close the page. PDFs are read in memory only. There is no database and no account system. Use sample data if you do not want to share a real CV. AI mode sends text to Gemini only when you tap it.

## Layout

- `app.py` — Streamlit UI, Quiet Ink design (light, indigo accent, mobile-first, max-width 720px, hidden sidebar/menu).
- `matcher.py` — offline PDF text extraction (PyMuPDF), skill extraction, TF-IDF scoring and calibration.
- `ai_analysis.py` — optional Gemini layer (server-side, secrets/env key only, stdlib urllib, no hardcoded key).
- `sample_data.py` — realistic sample CV (junior dev, JavaScript/React, Microsoft 365) and sample job post (Warri junior front-end / IT support) so the demo scores strong.
- `tests/test_matcher.py` — unit tests for skills, scoring, validation and PDF errors.
- `.streamlit/config.toml` — forces the light Quiet Ink theme.
