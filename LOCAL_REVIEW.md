# RoleFit — complete local review package
Date: 2026-12-04 (Africa/Lagos) · Owner: Israel Emoefe · Status: Claude DESIGN-APPROVED for Part 3b, awaiting owner review. NO GitHub push / Streamlit deploy (held per owner).

## What RoleFit is
Streamlit web app (Python, offline TF-IDF + skills matching, no AI API). "See how your CV fits the role." Quiet Ink: bg #FAFBFC, white cards, indigo #3B4CCA, green matched / amber missing, Inter, max-width ~720px, mobile-first. 3 screens: Home, Input, Results.
Sample: 72% Strong match — 31 of 32 job skills matched, only Hardware Support missing.

## How to run locally (port 8511)
```
cd /home/user/workspace/rolefit
uv run --with streamlit --with scikit-learn --with PyMuPDF streamlit run app.py --server.port 8511 --server.headless true
```
Open http://localhost:8511 — Home -> "Try sample data" shows Results (72%). Or "Match my CV" -> paste/upload CV + job post -> "Analyze match".
Tests (13/13 pass):
```
uv run --with scikit-learn --with PyMuPDF --with streamlit python -m unittest discover -s tests -v
```
(Fitz FutureWarning only; Streamlit 1.68 deprecation note: st.components.v1.html to be replaced by st.iframe after 2026-06-01.)

## Claude sign-off
Chat 494c5627 (RoleFit design review Part 3a), account jones13 lineage, no limits. Round 7 sent 03_results + 15_short_text_guard. Verdict: "DESIGN-APPROVED for Part 3b. The three must-fixes are done, and nothing remaining blocks launch."
Full log: HANDOFF.md (this folder). Launch gates still open (need live URL): real-phone clipboard (iOS Safari/Android Chrome, fallback kept), sticky-hover returns to indigo on touch, page title/favicon + Home 390 check live. Product call pending owner: 100-word floor vs 60-90 word ads (Claude suggests hard-block 40-50 + soft note to 100) — not changed.

## Screenshots (fresh, port 8511, design-review/)
- 01_home.png — Home, 32px Built by gap, equal-height cards
- 02_input.png — Input paste-first, Analyze disabled, Back link
- 03_results.png — Results 72%, "Quick summary (copy this)" heading, Start over left
- 13_copied_state.png — Copy summary -> Copied, 168x44 both states
- 15_short_text_guard.png — 20w/19w refused, amber Inter, no scoring (+ 15_short_text_guard_390.png)
- Plus: 04-14 (upload tabs, errors, mobile 390, how-score-works expanded)

## Files
app.py (Round 7 patched), matcher.py, sample_data.py, requirements.txt, tests/test_matcher.py (13 tests), HANDOFF.md, LOCAL_REVIEW.md (this file), .streamlit/config.toml.
