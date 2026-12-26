# Mission 1000 — Self-Directed, Self-Paced, Remediable Interactive Module

A world-class, offline-capable interactive learning module built from the *Meghalaya Chief Minister's Mission 1000 Days Facilitation Guidebook* (launched 31 March 2026).

> **Disclaimer:** For education of healthcare professionals and community health workers. Not a substitute for clinical judgment, local state protocols, or full prescribing information. Verify doses and thresholds against current state guidelines before use.
> **Privacy:** Because this project contains extracted text and figures from the source facilitation guidebook, keep the repository **private**.

## Key Features
- **3-Depth Learner Toggle:** Switch seamlessly between **Level 1 (Frontline Workers: ASHA/AWW/CGHA)**, **Level 2 (Master Trainers & Supervisors)**, and **Level 3 (Medical Officers & Pediatricians — WHO 2023 / MoHFW AMB evidence context & source audit)**.
- **Adaptive Diagnostic Pre-Test & Remediation Engine:** Pre-test maps weak units; every unit enforces an 80% mastery check with confidence calibration (flagging high-confidence errors), targeted missed-objective micro-remediation cards, and a separate fresh retry question bank.
- **Interactive Field & Clinical Simulators:**
  - **Escalation & Traffic-Light Triage Calculator** (Day 7, 10, 12, 14 & Penta Weeks 6, 10, 14 + Green/Yellow/Orange/Red routing)
  - **Role-Filtered 23-Checkpoint LAP Visit Planner** (Pregnancy to 24 Months, filterable by ASHA/AWW/CGHA/ANM/MLHP/Staff Nurse/Lady Supervisor/MO)
  - **3 INACSL Progressive Branching Home-Visit Cases** (Prebrief → Multi-Stage Decisions → Debrief)
  - **8-Food-Group Plate Builder**, **Age-Band Play Selector**, and **Cuedwell Offline-Mode Drill**
  - **56 3D Active-Recall Flashcards** (+ Anki TSV export)
  - **19-Figure Clinical & Field Visual Spotter** (Self-Test blurred-caption mode)
  - **14-Item Summative Post-Test**, **Printable Mastery Certificate**, and **JSON Learner Analytics Export/Import**
- **Accessibility & Localization Ready:** WCAG 2.2 AA contrast, full keyboard navigation, ARIA landmarks, alt text on all 19 figures, and externalized `data/i18n_en.js` for future Khasi/Garo localization.

## Quick Start
Open `index.html` (or `Mission_1000.html`) directly in any modern desktop or mobile browser — zero server required!

## Verification
```powershell
uv run python scripts/verify_mission_1000_days.py
```
