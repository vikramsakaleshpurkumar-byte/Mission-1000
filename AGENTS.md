# AGENTS.md: Mission 1000 Days

> Project-local rules for the Mission 1000 Days self-directed, self-paced, remediable interactive module.
> Global rules live in `~/.gemini/GEMINI.md`; house principles in `vikkypaedia-principles/docs/`.

## Goal
Build a world-class, self-directed, self-paced, remediable, unit-wise interactive e-learning module (**Mission 1000 Days**) and companion LLM Wiki from the Meghalaya Chief Minister's Mission 1000 Days Facilitation Guidebook (40 pp.), serving Frontline Workers (Level 1: ASHA/AWW/CGHA), Trainers & Supervisors (Level 2: ANM/MLHP/Lady Supervisor/Cluster Coordinator/Master Trainer), and Medical Officers / Pediatricians (Level 3).

## Done when
- [ ] Verbatim PDF-to-Markdown extraction in `raw/` plus 19 high-resolution instructional figures in `figures/`
- [ ] Constructive Alignment Matrix (`wiki/alignment_matrix.md`) mapping all 7 units' measurable objectives across Bloom, Miller, content, visuals, interactive activities, mastery quizzes, and targeted remediation
- [ ] 7-unit interactive, responsive, WCAG 2.2 AA web app (`index.html` + `Vikkypaedia_Mission_1000_Days.html` + i18n-ready `data/*.js`) with 3-depth toggle, diagnostic pre-test, 80% mastery gating + adaptive remediation loop, Escalation & Traffic-Light Triage Simulator, Role-Filtered 23-visit LAP Planner, 3 INACSL progressive branching cases, 8-Food-Group Plate Builder, Age-Band Play Selector, Cuedwell Offline Drill, 3D Flashcards + Anki TSV, Visual Spotter, Summative Post-Test, and Printable Certificate / JSON Analytics
- [ ] `scripts/verify_mission_1000_days.py` passes (0 JS errors, 0 MCQ answer leakage, 0 mojibake, 100% alt text, 100% numeric traceability)
- [ ] Live browser UI verification passes with zero console errors
- [ ] `vikkypaedia-verify` report: PASS or PASS WITH FLAGS accepted by the author

## Primary reader
Multi-tier with 3-Depth Toggle: Level 1 Frontline Workers (ASHA, AWW, CGHA in Meghalaya/India); Level 2 Master Trainers & Supervisors; Level 3 Medical Officers & Pediatricians.

## Track
Technical / MedEd (US spelling in prose, preserving Indian programmatic & field terms such as ASHA, AWW, CGHA, VHSND, PMSMA, HBNC, dal, anganwadi; Vikkypaedia saffron `#FF9933` visual tokens).

## Privacy & Copyright
This project extracts verbatim text and figures from the source guidebook (`MECDM_Facilitation Guidebook_A4_Reduced Pages.pdf`). **Keep any repository private** and never publish or push publicly without explicit author approval.

## Layout
- `raw/`: source verbatim markdown (`MECDM_Facilitation Guidebook_A4_Reduced Pages.md` and `chapters/001.md..007.md`), never edited
- `figures/`: 19 extracted instructional JPEG visuals with full alt text
- `wiki/`: constructive alignment matrix, 7 enriched 3-depth study units, LAP schedule matrix, escalation reference, flashcards, MCQs
- `data/`: i18n-ready JavaScript data bundles (`i18n_en.js`, `units_data.js`, `tools_data.js`, `cases_data.js`, `assessments_data.js`)
- `scripts/`: asset extraction and automated verification scripts
- `index.html` & `Vikkypaedia_Mission_1000_Days.html`: self-contained 7-tab Desktop + Mobile interactive module
- `anki_mission_1000_days_deck.tsv`: Anki importable deck
- `log.md`: chronological build and verification log

## How to verify
`uv run python scripts/verify_mission_1000_days.py` + browser verification + `vikkypaedia-verify`

## Project-specific rules and lessons
- Preserve exact guidebook numbers and thresholds; explicitly flag the 2 source-PDF typographical discrepancies (p. 22 Deworming box repeating IFA text; p. 26 Day 3 "3 meals" text vs 2-meal icon) and explain Meghalaya's proactive Day 7/14 neonatal weight-gain cutoffs vs standard physiological regain in Level 3.
