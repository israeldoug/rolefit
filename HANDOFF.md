# RoleFit — Handoff & Log
Date started: 2026-12-04 (Africa/Lagos)
Owner: Israel Emoefe
Project: RoleFit — AI Job Matcher web app (Streamlit, Python, offline TF-IDF, free hosting). "See how your CV fits the role."

## Role split
- Claude (via browser, email sign-in): design lead — Quiet Ink spec, design code direction, critique/judge (new flow from 4 Dec: Claude writes design code and self-critiques; Wabi handles programming).
- Wabi (key orchestrator): programming, builds, tests, screenshots, liaison, GitHub + Streamlit deploy. Logs everything here. No interruption until complete.

## Email rotation (Claude)
1. jones13mark13@gmail.com (first, used Part 3a + fix review)
2. r.y.ancole1112.0@gmail.com
3. israeldougls1@gmail.com
4. israeldougsal@gmail.com
Rule: email sign-in only, never Google. If limits hit, auto-switch and fetch magic link from that inbox via Gmail (no user ask).

## Part 2 (built)
- app.py, matcher.py, sample_data.py, requirements.txt, tests, .streamlit/config.toml, README.
- Sample: 72% Strong, 31/32 skills, only Hardware Support missing. 13/13 tests pass.

## Part 3a — Claude review (2026-12-04)
- Account: jones13mark13@gmail.com, no limits hit.
- Screenshots: design-review/01_home.png, 02_input.png, 03_results.png
- Verdict: FIX FIRST, small pass, no redesign. Palette/cards/chips/layout on spec.
- Must-fix: 72% vs 31/32 contradiction, false browser-only privacy, duplicate progress bar.
- Should-fix: wordmark, heading scale, 13px too small, grey inputs, <44px buttons, tight gaps, uploader icon-font bug, 200MB→5MB, paste-first, collapse matched, rename Worth adding, disable Analyze, Back as text link, soften copy, viewer mode.

## Fix pass (2026-12-04, orchestrated)
- Overall fit label + "Skills covered 31 of 32 — overall fit blends skills covered and wording overlap." Added.
- Privacy corrected everywhere to "Files are processed in memory during your session and never stored."
- Deleted st.progress, kept custom bar with role=progressbar aria-valuenow. Low-score bar amber #B7791F (no red).
- Wordmark ROLEFIT added (14px uppercase, indigo) above H1/H2 on all 3 screens.
- Heading scale: H1 32px desktop/28 mobile, H2 20, H3 18, body 16, small-note 14 (no 13px), chips 14.
- Inputs white with 1px #E3E6EC border, focus indigo. Buttons/tabs min-height 44px, disabled style for Analyze.
- Card margins 24px, 16px gaps above matched, spacing added.
- Font fix: removed global `* !important`; scoped Inter to text elements, restored Material Symbols for icons. Fixes uploader "upload" overlap + tab/expander icons.
- Config: server.maxUploadSize=5. Upload helper "PDF up to 5MB". Toolbar hidden via CSS (toolbarMode viewer workaround for current Streamlit), menu/footer hidden, sidebar hidden.
- Tabs: both Paste first (CV swapped). Analyze disabled until both inputs present + helper note. Back as underline text-link style.
- Matched collapsed to 8 preview chips + checkbox "Show all 31 matched skills". Heading renamed to "Worth adding to your CV".
- Hero softened: "Free, private, no sign-up." No "no AI APIs" — expander keeps "No AI API is used."
- Tests: 13/13 pass. Smoke: score 72, matched 31/32, overlap 0.969, raw 0.28.
- Screenshots re-captured tall viewport 1280x3000: Home/Input/Results (full Results incl Quick summary + Start over). Verified visually: wordmark, no duplicate bar, privacy, collapsed matched, disabled Analyze, paste-first, white inputs.

## Part 3b (pending sign-off)
- After Claude sign-off: GitHub push (israeldoug/rolefit), Streamlit Cloud free deploy, verify live link, final ZIP.

## Fix pass 2 — Claude round 2 (2026-12-04, orchestrated)
Claude verdict: NOT signed off yet, 5 small must-fixes, then approve. Can start 3b repo/README in parallel, don't deploy until fixed.
Confirmed fixed by Claude: wordmark, single green bar, score card explains itself, Analyze disabled, paste-first, matched collapsed, white inputs, softened hero, no Deploy toolbar, icons render.
Must-fix applied:
1. Heading Inter: added high-specificity Inter for .block-container/[data-testid=stHeading]/stMarkdown h1-h3. Screen titles Input/Results now 28px .screen-title (was 20px).
2. Privacy repeat: removed from Home hero (keep once under cards) and removed from Results score card (keep once on Input).
3. Quick summary: replaced st.code monospace with white bordered card, wrapped Inter text, visible Copy summary button (clipboard), fixed "31 skill(s)" -> "31 skills" plural in matcher.py.
4. Back: moved below Analyze (was above), fixed CSS via [class*="st-key-input_back"] so it renders as underline text link, not bordered button.
5. Uploader proof: captured Upload PDF tabs empty + with file, desktop + 390px.
Polish also applied: hide heading anchor, hide repeated Paste labels (label_visibility=collapsed), heading gaps tightened (h2 16/12, h3 32/12), Show all checkbox -> text toggle button, "wording overlap" -> "how closely your wording matches the post", low-score band color amber #B7791F (was reddish), unreadable PDF error amber note with paste-text-instead (not red st.error).
Before-deploy captures: Home 390px (cards stack 1/2/3 cleanly), page title/favicon already set in st.set_page_config ("RoleFit - See how your CV fits the role.", icon ◈), low-score 0% Early match captured, image-only PDF amber error captured.
Screenshots round 2: 01_home, 02_input, 03_results (updated), 04_upload_cv_desktop, 05_upload_job_desktop, 06_upload_cv_with_file, 07_upload_image_only_error, 08_home_mobile_390, 09_low_score_results, 10_upload_mobile_390, 11_results_mobile_390.
Tests after round 2: 13/13 pass.

## Round 3 — Claude "nearly there" verdict + fixes (2026-12-04, orchestrated)
Claude verdict on Results batch: "Results is nearly there, but I'm holding DESIGN-APPROVED until your next batch." Confirmed: headings Inter fixed, duplicate bar gone, privacy off score card, Quick summary card good, Show-all-31 text link, palette/layout on spec.
Must-fix applied:
1. Score card default font: scoped Inter to card root — `.rolefit-card, .rolefit-card *, .chip { font-family: Inter...!important }` (no global override). Computed-style verified in headless Chromium: scoreCardRoot/numeral/band/smallNote/chip all compute to Inter stack.
2. Quick summary copy (matcher.py):
   - Singular: 1 missing -> "The biggest gap is Hardware Support. Adding evidence for it in your CV would lift this score."
   - Low-score: "No direct skill overlap was found yet. " (full stop, was hyphen+capital).
   - Zero matched -> "Skills worth adding: ..." instead of "The biggest gaps are [everything]."
3. Spacing: card margin 24->16px, h3 margin 32/12 -> 20/12, both spacer divs after score card removed. Measured gap score-card->first heading = 36px (was ~110px mobile). Heading-to-content 12px.
4. "How this score works" header: 44px min-height via [data-testid=stExpander] summary CSS.
5. 0% check (Claude flag): 0% is REAL — matcher._calibrate has no floor/clamp (only 0-100 bounds). Low case measured: raw_cosine 0.0, skill_overlap 0.0 -> score 0, band Early match, verdict "This is a stretch role for now. Focus on the missing skills below before applying." Kept hard 0 (honest), soft wording kept.
6. Tab title confirmed live: "RoleFit - See how your CV fits the role." (page_icon ◈). Told Claude already set.
Tests after round 3: 13/13 pass.
Round 3 captures (fresh restarted server, single-command server+capture): 01_home, 02_input, 03_results, 04_upload_cv_desktop, 05_upload_job_desktop, 06_upload_cv_with_file, 07_upload_image_only_error, 08_home_mobile_390, 09_low_score_results, 10_upload_mobile_390, 11_results_mobile_390 (full-height 390), 12_how_score_works_expanded (NEW).
Note: background `bash` Streamlit keeps dying between calls; use single-command server+capture pattern (start with &, capture, kill).

## Round 4 — Results signed off + 0% guard + polish (2026-12-04, orchestrated)
Claude verdict: "Verdict: Results is signed off." DESIGN-APPROVED still held for Home, Input, Upload PDF tabs, Back link, PDF error state. Confirmed: score card Inter, all 3 copy strings, spacing, touch targets, no h-scroll at 390, explainer math (31/32=97%, 0.28+97% -> 72%), 0% true zero accepted WITH condition.
Condition implemented (matcher/app):
- 0% guard: _read_upload_text now blocks PDFs with <50 extracted words: amber "Could not read enough text from that PDF (only N words). It may be a scanned image. Please try pasting the text instead." -> no scoring. (MIN_WORDS=100 existing validate keeps 50-99 no-score too.)
Polish implemented (non-blocking items):
- Headings combined with content in one markdown block (Skills / Worth adding / Quick summary) to kill stacked Streamlit gaps.
- Show-all toggle pulled up (margin-top fix, 44px tap kept).
- "Try another job" now indigo primary; "Start over" quiet text link (.back-link style).
- Expander forced white (was blue-grey when expanded).
- Expander note: privacy line removed there (was repeated); "No AI API is used" -> "No AI service is used. Scoring is word matching plus a built-in skills list."
- Copy nit: "No direct skill overlap found yet." (was "was found yet").
Tests after round 4: 13/13 pass.
Round 4 captures: full re-capture incl 13_copied_state (NEW, Copy button "Copied" after tap).
STATUS: GitHub push + Streamlit deploy PAUSED per user (04 Dec 05:17). Complete-now = Claude sign-off + this log + fresh screenshots + 13/13 tests. User reviews complete thing locally first; push/deploy only on his go.

## Round 5 — Copy button fix (2026-12-04, orchestrated)
- Root cause confirmed: Quick-summary card rendered via st.html, which strips all <script> tags (probe: bodyHasDone False, bodyHasScriptTag False). Clipboard handler never existed in page; st.markdown had already stripped onclick earlier. Not a clipboard-permission issue.
- Fix applied (app.py ~line 370): render card via streamlit.components.v1.html (iframe, no script sanitization), same inline styles, navigator.clipboard + textarea/execCommand fallback, "Copied" label flip. Added streamlit:setFrameHeight postMessage attempt + media-query iframe/container heights (190px desktop, 280px mobile) so Copy button is not clipped at 390px.
- Verified: capture_results_only.py on fresh server port 8511 printed "copy txt after: Copied"; 13_copied_state.png shows "Copied"; 03_results.png (desktop) and 11_results_mobile_390.png (mobile, button fully visible, no overlap) visually checked.
- Start-over fix (from Round 4, re-confirmed in captures): "Start over" is quiet text link, "Try another job" is primary.
- Tests after Round 5: 13/13 pass.
- STATUS: GitHub push + Streamlit deploy PAUSED per user (04 Dec 05:17). User wants to see complete thing first. Complete-now = Claude sign-off + this log + fresh screenshots + 13/13 tests.

## Round 5 Batch B fixes — Home/Input spacing (2026-12-04, orchestrated)
Claude verdict on Batch B: Home/Input pass with one small must-fix. Applied and re-captured on fresh server port 8511 (`command_111613`, CAPEXIT:0):
1. Home cards equal height: `.how-row` now `display:flex; align-items:stretch`, cards `flex:1 1 0`, margin 0; card 3 copy shortened to "See what matches and what's missing." Verified in 01_home.png — all three cards same height.
2. H1 balanced break at 390px: `.home-h1` + `<br class="mobile-br">` so mobile reads "See how your CV / fits the role." Verified in 08_home_mobile_390.png.
3. Spacing: h2/h3 margins 12px, hr margin 16px; cards gap 16px, stacked cards 16px at 390. Verified in 01_home + 08_home_mobile_390.
4. Privacy line moved: single Home privacy line now directly under the two buttons (removed from under cards); Input keeps privacy once + merged grey line "Paste text or upload a PDF. Pasting is easiest on a phone." Verified in 01_home + 02_input.
5. Back link tap area: 14px vertical / 8px horizontal padding, min-height 44px. Verified in 02_input (← Back under Analyze).
6. Tabs/inputs: tabs 44px height; textarea wrapper border removed so only textarea draws 1px #E3E6EC. Verified in 02_input + 04_upload_cv_desktop.
Re-capture outputs (fresh, same run): 01_home, 08_home_mobile_390, 02_input, 04_upload_cv_desktop, 06_upload_cv_with_file, 07_upload_image_only_error, 03_results, 13_copied_state ("Copied" flips, printed "copy txt after: ['Copied']"), 12_how_score_works_expanded, 10_upload_mobile_390, 11_results_mobile_390.
Uploader verified: upload icons render (Material Symbols not broken), "PDF up to 5MB" helper, 5MB limit, no overlap in 04/06/10. Image-only PDF shows amber "No text found in that PDF. It may be a scanned image. Please try pasting the text instead." and Analyze stays disabled (07). Low-word PDF guard remains in code (<50 words -> amber "Could not read enough text..." and no scoring).
Tests after Batch B fixes: 13/13 pass.
STATUS: GitHub push + Streamlit deploy PAUSED per user (04 Dec 05:17). User wants to see complete thing first. Sending fresh B/C/D screenshots to Claude for DESIGN-APPROVED.


## Round 6 — Batch C verdict + fixes (2026-12-04, orchestrated)
Batch C verdict (Claude chat 494c5627, jones13mark13, Message 23 of 24): uploader bug CLOSED, but Copied capture showed iframe regression, DESIGN-APPROVED still held. Must-fixes: (1) Copy card broke in iframe — keep card+text in page, only button in iframe. (2) Copy button shrinks 132→78px ~43px tall; same min-width both states, >=44px. (3) Alerts in default Streamlit font; scope Inter to alert container. (4) Error copy must name file + next step; short-text ~20-word guard proof refusing to score + pasted-text guard + test name. (5) Home Card 3 already fixed in Batch B (equal heights, short copy). Should-fixes: Start over full-width primary + centred link beneath; single size note / drop label / white dropzone; mobile title wrap; recapture 05; conditional Analyze helper.
Fixes applied (app.py):
- Copy card split: card+summary text via st.markdown .rolefit-card on page (Inter), only Copy button via streamlit.components.v1.html iframe height 56 width 720. iframe CSS height 56px.
- Copy button nowrap both page CSS + iframe styles; width fixed 168x44 both states (132px overflowed "Copy summary"; 168px verified: bounding box 168x44 before/after, text "Copy summary"→"Copied", desktop + 390).
- Alerts: [data-testid="stAlert"] Inter 16px scoped (computed style verified Inter).
- Error copy: "We couldn't read any text in the {label} PDF ({fname}). Use Paste text above instead." + enough-text + short-text filename variants; err condition matches "couldn't read".
- Uploader: label_visibility collapsed (drop redundant CV PDF/Job PDF label, single "PDF up to 5MB" note); dropzone white via [data-testid="stFileUploaderDropzone"] (fixed typo stFileUploadDropzone; computed rgb(255,255,255) desktop+390); Browse/Upload button 44px.
- Results layout: Try another job full-width primary, Start over centred beneath; screen-title overflow-wrap for 390; conditional Analyze helper per missing input.
- Helpers: [class*="st-key-res_start"] centred.
- 15_short_text_guard.png: pasted 20-word CV + 19-word job, Analyze clicked, st.error "That text is quite short (20)/(19 words). Please add at least 100 words..." both shown, no Overall fit (no scoring). Covers pasted-text guard; unit test test_short_text_error in tests/test_matcher.py.
- 14_input_390_long_filename_error.png: very-long-cv-filename...pdf on 390, amber error names full file + paste-instead, Analyze disabled.
- 05_upload_job_desktop.png recaptured (was older build). 01_home verified equal-height cards. Real-device clipboard needs live URL — user paused push, noted as limitation.
Tests after Round 6 (incl. nowrap 168px + dropzone spelling fix): 13 passed, 1 warning (fitz FutureWarning).
Fresh captures (port 8511, single-command server+capture): 01_home, 02_input, 03_results, 04_upload_cv_desktop, 05_upload_job_desktop, 06_upload_cv_with_file, 07_upload_image_only_error, 08_home_mobile_390, 10_upload_mobile_390, 11_results_mobile_390, 12_how_score_works_expanded, 13_copied_state, 14_input_390_long_filename_error, 15_short_text_guard. Note Streamlit deprecation: st.components.v1.html will be removed after 2026-06-01, replace with st.iframe later.
STATUS: GitHub push + Streamlit deploy PAUSED per user (no push, wants to see complete thing first). Complete-now = Claude DESIGN-APPROVED + local review package. Sending final batch (01, 03, 13, 14, 15) to Claude chat 494c5627 as jones13mark13 (auto-switch fallback emails if limits).

## Round 7 — 3 must-fixes (2026-12-04, orchestrated)
Claude Round 6 verdict: NOT signed off yet, 3 small must-fixes then approve. "Send just Results (desktop) and short-text capture, and he'll sign off without another full pass; non-blocking can ride along or follow after launch."
Must-fixes applied (app.py):
1. "Quick summary (copy this)" heading restored as first line inside summary card (600 weight, 8px below) — card now labelled again. Verified in 03_results.png.
2. Short-text errors amber, not red: Analyze errors now render via .amber-note div (was st.error red) — same treatment as PDF error. Also compute ValueError -> amber for consistency. .amber-note now explicitly Inter !important. Guard proof: 20w CV + 19w job both refused, no Overall fit (no scoring), 2 amber boxes, zero [data-testid=stAlert] red boxes. Computed at desktop AND 390: font Inter stack, bg rgb(253,243,225) #FDF3E1, color rgb(138,90,11) #8A5A0B — resolves "amber error font at 390px looks narrower" verify.
3. "Built by Israel Emoefe" 32px: .built-by { margin-top: 32px !important } + class on Home and Results lines. Computed marginTop 32px desktop + mobile, gap visually clear in 01_home.png.
Verify items:
- Start over: picked LEFT for all text links (Claude: either fine, pick one). Wrapper text-align:center removed, [st-key-res_start] justify-content flex-start. Measured: Start over left 296px = Try another job left 296px (desktop).
- Analyze colour: enabled normal bg rgb(59,76,202) = #3B4CCA indigo, white text. #2F3DA8 is hover only, #C9CEEE disabled. Disabled screenshot shows light grey as before (transparent computed under new Streamlit 1.68 DOM, visual correct).
Non-blocking deferred per Claude "can ride along or follow after launch": link 7-8px inset, double uploader borders, stray "+" chip at 390, mobile Input title wrap + tabs/Upload <44px, word floor 100 hard block (Wabi/owner call), error placement under own textarea, summary padding, PDF short-text same check.
Tests after Round 7: 13/13 pass (uv run --with scikit-learn --with PyMuPDF --with streamlit python -m unittest discover -s tests; 1 fitz FutureWarning).
Fresh captures (port 8511, streamlit 1.68, capture_round7b.py, press_sequentially for textarea commit): 01_home (32px Built by), 02_input, 03_results (heading restored, Start over left), 13_copied_state (Copy 168x44 both states, Copied flips), 15_short_text_guard (amber Inter, no scoring), 15_short_text_guard_390 (amber Inter computed), 08_home_mobile_390.
STATUS: GitHub push + Streamlit deploy PAUSED per user (no push, wants to see complete thing first). Sending 03 + 15 to Claude chat 494c5627 as jones13mark13 (auto-switch fallback emails if limits), loop to DESIGN-APPROVED, then build complete local review package. Real-device clipboard still needs live URL.

## DESIGN-APPROVED (2026-12-04, Claude chat 494c5627)
Verdict: "DESIGN-APPROVED for Part 3b. The three must-fixes are done, and nothing remaining blocks launch."
Confirmed in captures: Quick summary heading back/bold/labelled; short-text errors same amber as PDF error, no red, 20w/19w refused no score; Analyze dark navy = hover/pressed leftover, normal #3B4CCA / hover #2F3DA8 via computed values; Results settled (Try another job full-width primary, Start over text link).
Accepted on numbers not seen: Home footer 32px Built by (01_home not attached, will glance at live URL).
Launch gates (not design blockers): clipboard on real phone (iOS Safari + Android Chrome from live URL, keep write-failure fallback); sticky hover on touch (confirm returns to indigo); page title/favicon on live URL; Home at 390px on live URL.
Product call for Wabi/owner before publish: 100-word floor blocks legit 60-90 word ads — hard-block ~40-50, soft "rough match" note 50-100. NOT changed (owner call).
Post-launch polish in priority order: link inset ~7px (remove horizontal padding on anchor, keep vertical for 44px); "Show all 31" spacing ~46px below chips / ~80px above next heading -> ~12px below chips; error placement under own textarea + role="alert"; uploader outer border drop, stray "+" hide if single-file, mobile tabs/Upload 44px; Input title wrap balance ("post" alone line 2); summary card padding ~34px below vs 22px above.
Next: "Once the owner has reviewed the local package, go ahead with the 3b repo, README and deploy." — HELD per user (no push, user reviews complete thing first). Local review package built next; no GitHub/Streamlit action taken.
Account used: same session (jones13mark13 lineage, sidebar "Ryan · Free"), no limits, no fallback needed. Sent files: bf_019c21b06266ad75cf4fa0bf439a3df0 (03_results 92077b), bf_75ad2d1ca13463b40e63cb1fc666a172 (15_short_text_guard 75186b).

## AI addition — Streamlit + GitHub (2026-12-04, owner approved push)
- Owner reversed earlier "no push" hold: approved build server-side AI layer, push to israeldoug/rolefit, prepare Streamlit Cloud so owner only pastes Gemini key in Secrets.
- Widget (f6f037bbdbeec270daea0672 v7) untouched: blocked from Gemini by egress policy (generativelanguage.googleapis.com not allowed), stays offline. AI lives ONLY in Streamlit app.
- New file ai_analysis.py: get_api_key() from st.secrets["GEMINI_API_KEY"] else env GEMINI_API_KEY, never hardcoded/logged/committed. analyze_with_gemini(cv, job) POSTs v1beta generateContent model gemini-2.0-flash via stdlib urllib (no extra dep), requestMimeType JSON, returns {skills_required, matched, missing, overall_percent, summary, tailored_bullets}, friendly errors (400/401/403/429/network), truncates 8000 chars each.
- app.py Results: "Improve with AI (optional)" section with privacy note "Your CV and job text are sent to Google Gemini when you use AI. Offline mode sends nothing.", "Run AI check" button only when key configured, else subtle note "AI mode: add GEMINI_API_KEY in Streamlit Secrets to enable. Offline scoring works without it.", loading spinner, AI fit card + chips + bullets + "Run AI again", errors in amber note, offline score stays visible. Ai state cleared on sample/analyze/try-another/start-over. Expander note updated (no longer "No AI service is used").
- .gitignore: added .env, *secrets.toml (secrets.toml already covered). README updated with AI section + Secrets box steps + upload updated layout (ai_analysis.py).
- Tests: uv run --with scikit-learn --with PyMuPDF --with streamlit python -m unittest discover -s tests -> 13/13 pass, 1 fitz FutureWarning. Sample still 72% Strong, 31/32, missing ['Hardware Support']. py_compile app.py ai_analysis.py matcher.py OK. Streamlit smoke on 8511 starts (Uvicorn 8511), timeout-stopped.
- ai_configured without key: False, get_api_key None (correct offline default).
- GitHub: pending push (see below in same session). Streamlit Cloud deploy requires owner paste in Settings > Secrets: GEMINI_API_KEY = "your-key-here", then Reboot. No key in chat, no key in code.
- GitHub push done this session: repo https://github.com/israeldoug/rolefit (public, main), commit 3da2bc8 "RoleFit: DESIGN-APPROVED Quiet Ink offline scorer + optional Gemini AI (Secrets/env, no hardcoded key)", 12 files: app.py, ai_analysis.py, matcher.py, sample_data.py, requirements.txt, README.md, HANDOFF.md, LOCAL_REVIEW.md, .gitignore, .streamlit/config.toml, tests/test_matcher.py, tests/__init__.py. Capture/probe scripts + design-review/ left local (not pushed, lean repo). No .env or secrets.toml in repo (verified .streamlit/ only config.toml, .gitignore covers .env/*secrets.toml).
- Streamlit Cloud: NOT deployed yet by bot (requires owner GitHub OAuth at share.streamlit.io). Owner steps: share.streamlit.io > New app > israeldoug/rolefit, branch main, main file app.py > Deploy (live *.streamlit.app link, offline works immediately). Then in app Settings > Secrets add GEMINI_API_KEY = "your-key-here" and Reboot to enable AI. Optionally fix Claude launch gates after live (real-phone clipboard, sticky hover, title/favicon, Home 390).

## Atelier port to Streamlit (2026-12-04, owner approved live update)
- Ported Wabi widget v7 Atelier tokens to Streamlit app.py: ATELIER_CSS replaces Quiet Ink, --paper #F4EEE3, --card #FFFDF8, --ink #1B1713, --ink-2 #5A5246, --line #D8CDB8, --tape #EADFC6, --brand #8B1E3F (hibiscus), --brand-hover #741836, --brand-press #5E132C, green #1F6B45 / amber #A8700C sets. Fraunces (Google Fonts @import) for wordmark/headings/score numeral (Role<b>Fit</b>), Inter for body. Tape-strip / tape-divider / tape-scale (0/50/100) under score bars, stitched score cards, check/plus chips, numbered how-cards. .streamlit/config.toml updated to Atelier foreground/background/primary. Built-by removed to match widget v7. Tabs fixed for Streamlit 1.68: [data-testid="stTab"] selected ink-filled / unselected card-outlined, verified computed selected bg rgb(27,23,19)/color rgb(255,253,248).
- Functionality preserved: offline scorer, 100-word guard, Copy iframe fix (168x44 both states, Copied flips verified), PDF via PyMuPDF, short-text amber, AI layer in ai_analysis.py (key only from st.secrets/env GEMINI_API_KEY, never hardcoded/logged/committed, Results "Improve with AI" + privacy note + amber fallback, offline score stays visible). Sample still 72% Strong 31/32 missing ['Hardware Support']. Tests 13/13 pass (1 fitz FutureWarning). ai_configured without key False.
- Screenshots fresh on port 8511 (not pushed, kept local): design-review/atelier_home_desktop.png, atelier_home_mobile_390.png, atelier_input_desktop.png, atelier_results_desktop.png, atelier_results_copied.png. Verified computed bodyBg rgb(244,238,227), Fraunces headings, primary hibiscus rgb(139,30,63), no "Built by".
- Push: to https://github.com/israeldoug/rolefit main (see git log for hash). Only app.py + .streamlit/config.toml + HANDOFF.md tracked changes; capture/probe scripts + design-review/ left untracked. No secrets in repo: .streamlit/ only config.toml, .gitignore covers .env/*secrets.toml/.streamlit/secrets.toml.
- Owner step after push: share.streamlit.io app > Reboot (Secrets persist, no key re-paste).

## Atelier alignment fix — Streamlit vs widget (2026-12-04, owner reported mismatch)
Owner report: Streamlit live UI did not match widget, looked weird, and Try Sample Data jumped straight to Results.
Why Streamlit differed from widget:
- Streamlit still had old sample flow: _home Try sample computed match and _go("results") with spinner. Widget v3+ fills BOTH fields on Input, shows "Sample X/10 — Title", word counts, you hit Analyze yourself.
- Streamlit sample_data.py had single original pair only. Widget v5 has 10 random pairs, Match My CV opens empty, Start over clears empty, Built-by removed.
- UI: Streamlit results order was Skills first then Worth adding; widget is Worth adding first then Skills. Missing helper text, word counts, sample note, Input sample button. Tabs not segmented like widget. Max-width 720 vs widget 680 (.rf-wrap). How-cards layout differed.
Fixes applied to app.py / sample_data.py:
- sample_data.py: kept SAMPLE_CV_TEXT / SAMPLE_JOB_TEXT as pair 1, added SAMPLE_PAIRS 10 dicts ported from widget business-logic.ts (see scores below).
- app.py: imports count_words, random, SAMPLE_PAIRS. CSS max-width 680, added .helper, .lede, .count/.count.warn, .privacy with lock flex, .note-ok green sample note, .how-body/.how-row row mobile / column desktop min-width 640, segmented tabs [role=tablist] grid 1fr 1fr bordered 1.5px, selected black.
- _clear_inputs(clear_cv, clear_job) sets cv_paste/job_paste="", cv_text/job_text="", result/ai_result/ai_error/sample_title=None. _fill_sample() random idx never same as last, sets fields, clears result/ai, last_sample_index, sample_title f"Sample {idx+1}/10 — {title}".
- _home: Match my CV now _clear_inputs(True,True) then _go("input"), Try sample data now _fill_sample() then _go("input") with NO compute_match, NO spinner, NO results jump. Added helper text, privacy lock SVG.
- _input: privacy lock + helper, word counts (count_words, warn if <100), sample note green box clearing if user edits, Try sample data via on_click=_fill_sample (callback so keys set BEFORE widgets instantiate next run; if-button same-run set threw StreamlitWidgetAlreadyInstantiatedError). Analyze stays disabled until >=100w each.
- _results: Worth adding first ("Nothing missing — every skill the post lists is in your CV." when empty) then Skills you already have. Try another job _clear_inputs(clear_cv=False, clear_job=True) screen=input. Start over _clear_inputs(True,True) screen=home.
- Bug fixes during align: removed st.session_state["cv_file"]/["job_file"]=None (file_uploader read-only, StreamlitValueAssignmentNotAllowedError). Input sample fixed to on_click callback (above).
- Kept: matcher TF-IDF+91 unchanged, offline 72% Strong 31/32 missing Hardware Support, 100w guard, Copy 168x44, PDF, amber short-text, AI Improve with AI key from Secrets/env only, no hardcoded key. Widget untouched, owner Secrets untouched.
Scores verified (app.py matcher):
1 Junior Web Developer 72 Strong 31/32 missing Hardware Support
2 IT Support Assistant 97 Strong 19/19
3 Data Analyst 100 Strong 19/19
4 Document Control Officer 95 Strong 19/19
5 Frontend Developer 100 Strong 22/22
6 Customer Support 94 Strong 16/16
7 Admin Assistant 98 Strong 20/20
8 Network Trainee 85 Strong 16/16
9 QA Tester 86 Strong 20/20
10 General Office IT 97 Strong 16/16
Tests: uv run --with scikit-learn --with PyMuPDF --with streamlit python -m unittest discover -s tests -> 13/13 pass, 1 fitz FutureWarning.
Captures (port 8511, capture_atelier_fix.py): design-review/atelier_fix_home_desktop.png, atelier_fix_home_mobile_390.png, atelier_fix_input_empty_desktop.png, atelier_fix_input_filled_desktop.png, atelier_fix_input_filled_mobile_390.png, atelier_fix_input_sample2_desktop.png, atelier_fix_results_desktop.png, atelier_fix_results_mobile_390.png. Verified: Try sample from Home -> Input filled not Results, Sample note True, counts 109/113, Results Overall fit True, order worth_first True, Start over home True, Match My CV empty 0/0, Input Try sample 114/107 no error. Server stopped.
