# /// script
# requires-python = ">=3.9"
# dependencies = ["pymupdf"]
# ///
"""Extract clean visual figures (page & cropped infographic panels) and verbatim
chapter-segmented Markdown files from MECDM_Facilitation Guidebook_A4_Reduced Pages.pdf.
"""
import os
import sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")

PDF_PATH = r"e:\Facilitation Guidebook\English\MECDM_Facilitation Guidebook_A4_Reduced Pages.pdf"
PROJ = r"C:\Users\India\.gemini\antigravity\scratch\mission-1000-days"
FIG_DIR = os.path.join(PROJ, "figures")
RAW_CH_DIR = os.path.join(PROJ, "raw", "chapters")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(RAW_CH_DIR, exist_ok=True)

# Curated instructional figure crops (page_1indexed, clip_frac=(x0,y0,x1,y1) or None, filename, title)
FIGURES = [
    (5, (0.04, 0.56, 0.96, 0.95), "fig_u1_1000_days_window.jpg", "Interventions During the Critical 1,000 Days (p. 5)"),
    (7, (0.04, 0.05, 0.96, 0.95), "fig_u1_five_pillars.jpg", "The 5 Pillars of Mission 1000 Days: BUILD, EMPOWER, NOURISH, SUSTAIN, RESCUE (p. 7)"),
    (9, (0.04, 0.05, 0.96, 0.95), "fig_u2_lap_timeline.jpg", "LAP Timeline: Pregnancy to 24 Months (p. 9)"),
    (17, (0.04, 0.04, 0.96, 0.36), "fig_u2_five_visit_steps.jpg", "The 5 Steps in Every Home Visit: Ask & Listen, Measure, Observe BF, Counsel, Record & Act (p. 17)"),
    (19, (0.05, 0.16, 0.95, 0.93), "fig_u3_when_to_escalate.jpg", "When to Escalate / Refer: Day 7, 10, 12, 14 and Penta Visit Cutoffs (p. 19)"),
    (20, (0.04, 0.05, 0.96, 0.83), "fig_u3_traffic_light.jpg", "Traffic Light Escalation Protocol: Green, Yellow, Orange, Red (p. 20)"),
    (22, (0.04, 0.12, 0.96, 0.95), "fig_u4_pregnancy_nutrition.jpg", "Essential Nutrition Actions & 10 Food Groups During Pregnancy (p. 22 — includes flagged Deworming box typo)"),
    (24, (0.04, 0.07, 0.96, 0.93), "fig_u4_bf_1_6_24.jpg", "Breastfeeding 1-6-24 Rule and Do's & Don'ts (p. 24)"),
    (25, (0.05, 0.06, 0.95, 0.54), "fig_u4_five_latch_points.jpg", "5 Critical Points for Effective Breastfeeding Latching (p. 25)"),
    (26, (0.04, 0.09, 0.96, 0.36), "fig_u4_eight_food_groups.jpg", "8 Food Groups for Complementary Feeding (6-24 Months) (p. 26)"),
    (26, (0.04, 0.36, 0.96, 0.68), "fig_u4_cf_13day_intro.jpg", "13-Day Introduction to Complementary Feeding After 6 Months (p. 26)"),
    (26, (0.04, 0.67, 0.96, 0.94), "fig_u4_cf_progression.jpg", "Feeding Progression by Age: 6 to 12+ Months (p. 26)"),
    (29, (0.04, 0.07, 0.96, 0.92), "fig_u4_love_talk_play.jpg", "Early Stimulation: Caregiver's 3 Acts — Love, Talk, Play (p. 29)"),
    (30, (0.04, 0.04, 0.96, 0.65), "fig_u4_stimulation_games.jpg", "Age-Band Early Stimulation Games: 0-3m, 3-6m, 6-12m, 1-2y (p. 30)"),
    (32, (0.05, 0.36, 0.95, 0.90), "fig_u5_weighing_scale.jpg", "Digital Weighing Scale Technique & WHO Growth Chart Target (p. 32)"),
    (33, (0.05, 0.06, 0.95, 0.55), "fig_u5_infantometer.jpg", "Measuring Length Correctly Using an Infantometer (p. 33)"),
    (35, (0.04, 0.56, 0.96, 0.85), "fig_u6_cuedwell_offline.jpg", "Cuedwell App: 3-Step Offline Mode Workflow (p. 35)"),
    (36, (0.04, 0.06, 0.96, 0.93), "fig_u6_key_forms.jpg", "Newborn Growth Monitoring Forms (Boys & Girls) and Breastfeeding Assessment Score Card (p. 36)"),
    (38, (0.04, 0.06, 0.96, 0.90), "fig_u7_lap_card_iec.jpg", "The Paper LAP Card & 20 Picture-Based IEC Posters (p. 38)"),
]

CHAPTERS = [
    (1, "What Is Mission 1000 Days?", range(4, 8)),
    (2, "Your Role Under the LAP (Learning Action Protocol)", range(8, 18)),
    (3, "Escalation Protocol: Early Action for Child Growth", range(18, 21)),
    (4, "Counselling: The Core Messages", range(21, 31)),
    (5, "Growth Monitoring Done Right", range(31, 34)),
    (6, "The Cuedwell App", range(34, 37)),
    (7, "The LAP Card and IEC Materials", range(37, 41)),
]

def main():
    doc = pymupdf.open(PDF_PATH)
    print(f"Opened PDF: {len(doc)} pages")

    # 1. Render crisp instructional figures at 2.2x zoom (~158 DPI)
    for pno, clip_frac, fname, title in FIGURES:
        page = doc[pno - 1]
        rect = page.rect
        if clip_frac:
            x0, y0, x1, y1 = clip_frac
            clip = pymupdf.Rect(
                rect.x0 + x0 * rect.width,
                rect.y0 + y0 * rect.height,
                rect.x0 + x1 * rect.width,
                rect.y0 + y1 * rect.height,
            )
        else:
            clip = rect
        mat = pymupdf.Matrix(2.2, 2.2)
        pix = page.get_pixmap(matrix=mat, clip=clip, alpha=False)
        out_path = os.path.join(FIG_DIR, fname)
        pix.save(out_path, jpg_quality=84)
        print(f"  Saved {fname} ({pix.width}x{pix.height}px, {os.path.getsize(out_path)//1024} KB)")

    # 2. Extract verbatim chapter-segmented markdown files
    index_lines = ["# Raw Verbatim Chapters — Mission 1000 Days Facilitation Guidebook\n"]
    for ch_num, ch_title, pages in CHAPTERS:
        out_md = os.path.join(RAW_CH_DIR, f"{ch_num:03d}.md")
        lines = [
            f"# Chapter {ch_num}: {ch_title}",
            f"> Source: *MECDM_Facilitation Guidebook_A4_Reduced Pages.pdf*, pages {pages.start}–{pages.stop - 1} (verbatim text layer extraction).\n",
        ]
        for pno in pages:
            txt = doc[pno - 1].get_text("text").strip()
            # Note custom-font garble on p.30 explicitly without altering silently
            if pno == 30:
                lines.append(f"## Page {pno}\n")
                lines.append("<!-- Note: The PDF text layer for the 8 age-band boxes on p. 30 uses a non-Unicode custom font encoding; see figures/fig_u4_stimulation_games.jpg and wiki/units/unit_04.md for visually transcribed text. -->\n")
                # Keep only clean UTF-8 readable bullet lines from p. 30
                clean_lines = [ln for ln in txt.splitlines() if ln.strip() and not any(ord(c) < 32 and c not in "\t\n\r" for c in ln) and "\ufffd" not in ln and "€" not in ln and "ƒ" not in ln and "‹" not in ln]
                lines.append("\n".join(clean_lines) + "\n")
            else:
                lines.append(f"## Page {pno}\n\n{txt}\n")
        with open(out_md, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        index_lines.append(f"- [Chapter {ch_num}: {ch_title}]({ch_num:03d}.md) (pp. {pages.start}–{pages.stop - 1})")

    with open(os.path.join(RAW_CH_DIR, "00_INDEX.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(index_lines) + "\n")
    print(f"Extracted {len(CHAPTERS)} raw chapters and {len(FIGURES)} figures.")

if __name__ == "__main__":
    main()
