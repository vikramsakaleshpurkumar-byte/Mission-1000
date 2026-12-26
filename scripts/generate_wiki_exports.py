# /// script
# requires-python = ">=3.9"
# ///
"""Generate synchronized LLM Wiki Markdown files (7 units, flashcards, MCQs)
and Anki TSV deck directly from data/*.js using Node.js JSON serialization.
"""
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

PROJ = r"C:\Users\India\.gemini\antigravity\scratch\mission-1000-days"

def load_js_data():
    node_code = f"""
const fs = require('fs');
const vm = require('vm');
const sandbox = {{ window: {{}} }};
vm.createContext(sandbox);
for (const f of ['i18n_en.js', 'units_data.js', 'tools_data.js', 'cases_data.js', 'assessments_data.js']) {{
  const src = fs.readFileSync({json.dumps(os.path.join(PROJ, 'data'))} + '/' + f, 'utf8');
  vm.runInContext(src, sandbox, {{ filename: f }});
}}
process.stdout.write(JSON.stringify(sandbox.window));
"""
    res = subprocess.run(["node", "-e", node_code], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(res.stdout)

def main():
    data = load_js_data()
    units = data["M1000_UNITS"]
    ass = data["M1000_ASSESSMENTS"]

    # 1. Generate wiki/units/unit_01.md .. unit_07.md
    for u in units:
        lines = [
            f"# Unit {u['num']}: {u['title']}",
            f"*{u['subtitle']}*  ",
            f"**Source Guidebook:** {u['sourcePages']} · **Estimated Time:** {u['estMinutes']} min\n",
            "## Field Hook",
            u["hook"],
            "",
            "## Why This Matters",
            u["whyMatters"],
            "",
            "## Measurable Learning Objectives",
            "| Objective ID | Learning Objective | Bloom Level | Miller Level |",
            "|---|---|---|---|",
        ]
        for o in u["objectives"]:
            lines.append(f"| `{o['id']}` | {o['text']} | {o['bloom']} | {o['miller']} |")
        lines.append("")

        for c in u["concepts"]:
            lines.append(f"## {c['title']} ({c['sourcePage']})")
            lines.append("### Level 1 · Frontline Essentials (ASHA / AWW / CGHA)")
            for b in c["level1"]:
                lines.append(f"- {b}")
            lines.append("\n### Level 2 · Master Trainer & Supervisor Facilitation")
            for b in c["level2"]:
                lines.append(f"- {b}")
            lines.append("\n### Level 3 · Medical Officer & Evidence Deep Dive")
            for b in c["level3"]:
                lines.append(f"- {b}")
            if "table" in c and c["table"]:
                lines.append("")
                hdrs = c["table"]["headers"]
                lines.append("| " + " | ".join(hdrs) + " |")
                lines.append("| " + " | ".join(["---"] * len(hdrs)) + " |")
                for row in c["table"]["rows"]:
                    lines.append("| " + " | ".join(row) + " |")
            lines.append("")

        if u.get("figures"):
            lines.append("## Instructional Visuals (Active Observation)")
            for fig in u["figures"]:
                lines.append(f"![{fig['alt']}](../../{fig['src']})")
                lines.append(f"*{fig['caption']}*\n")
                lines.append(f"- **Observe:** {fig['observePrompt']}")
                lines.append(f"- **Interpret:** {fig['interpretAnswer']}")
                lines.append(f"- **Clinical/Field Significance:** {fig['clinicalSignificance']}\n")

        lines.append(f"> **Clinical/Field Pearl:** {u['pearl']}\n")
        lines.append(f"> **Common Pitfall:** {u['pitfall']}\n")
        lines.append(f"> **Evidence & Source Audit:** {u['evidenceBox']}\n")

        lines.append("## Take-Home Messages")
        for th in u["takeHome"]:
            lines.append(f"- {th}")
        lines.append("")

        lines.append("## Targeted Remediation Micro-Cards")
        for oid, rem in u["remediation"].items():
            lines.append(f"### `{oid}` — {rem['title']}")
            lines.append(f"- **Key Fix:** {rem['keyFix']}")
            lines.append(f"- **Worked Example:** {rem['workedExample']}")
            lines.append("")

        out_path = os.path.join(PROJ, "wiki", "units", f"unit_{u['num']:02d}.md")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    # 2. Generate wiki/flashcards/mission_1000_days_flashcards.md & Anki TSV
    fc_md = ["# Mission 1000 Days — Active-Recall Flashcards (56 Cards)\n"]
    anki_rows = []
    for fc in ass["flashcards"]:
        fc_md.append(f"### [{fc['id'].upper()}] Unit {fc['unit']} · Level {fc['depth']} · {fc['category']} (p. {fc['page']})")
        fc_md.append(f"**Q:** {fc['front']}\n")
        fc_md.append("<details><summary>Reveal Answer</summary>\n")
        fc_md.append(fc["back"].replace("\n", "  \n"))
        fc_md.append("\n</details>\n")

        front_tsv = fc["front"].replace("\t", " ").replace("\n", "<br>")
        back_tsv = (fc["back"] + f"<br><br><small>Source: Mission 1000 Days Guidebook p. {fc['page']}</small>").replace("\t", " ").replace("\n", "<br>")
        tag = f"Mission1000Days::Unit_{fc['unit']:02d}::L{fc['depth']}::{fc['category'].replace(' ', '_')}"
        anki_rows.append(f"{front_tsv}\t{back_tsv}\t{tag}")

    with open(os.path.join(PROJ, "wiki", "flashcards", "mission_1000_days_flashcards.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(fc_md))
    with open(os.path.join(PROJ, "anki_mission_1000_days_deck.tsv"), "w", encoding="utf-8") as f:
        f.write("\n".join(anki_rows) + "\n")

    # 3. Generate wiki/mcqs/mission_1000_days_mcqs.md
    mcq_md = ["# Mission 1000 Days — Master Blind MCQ & Remediation Bank\n"]
    mcq_md.append("## Part A: Diagnostic Pre-Test (7 Items)\n")
    for idx, q in enumerate(ass["pretest"], 1):
        mcq_md.append(f"### Pre-Q{idx} (`{q['objId']}`, {q['sourcePage']})")
        mcq_md.append(q["stem"] + "\n")
        for oi, opt in enumerate(q["options"]):
            mcq_md.append(f"- **{chr(65+oi)}.** {opt}")
        mcq_md.append(f"\n<details><summary>Answer & Explanation</summary>\n\n**Correct:** {chr(65+q['correctIndex'])}  \n{q['explanation']}\n</details>\n")

    mcq_md.append("## Part B: Unit Mastery Assessments (35 Items — 5 per Unit)\n")
    for u in units:
        mcq_md.append(f"### Unit {u['num']}: {u['title']}\n")
        for qi, q in enumerate(ass["unitMastery"][u["id"]], 1):
            mcq_md.append(f"#### U{u['num']}-Q{qi} (`{q['objId']}` · {q['bloom']} · {q['miller']} · {q['sourcePage']})")
            mcq_md.append(q["stem"] + "\n")
            for oi, opt in enumerate(q["options"]):
                mcq_md.append(f"- **{chr(65+oi)}.** {opt}")
            mcq_md.append(f"\n<details><summary>Answer & Option-by-Option Rationales</summary>\n\n**Correct:** {chr(65+q['correctIndex'])}\n")
            for oi, rat in enumerate(q["rationales"]):
                mcq_md.append(f"- **{chr(65+oi)}:** {rat}")
            mcq_md.append("\n</details>\n")

    mcq_md.append("## Part C: Targeted Remediation Retry Pool (20 Fresh Items)\n")
    for u in units:
        for oid, rem in u["remediation"].items():
            rq = rem["retryQuestion"]
            mcq_md.append(f"### Retry `{oid}` ({rq['sourcePage']})")
            mcq_md.append(rq["stem"] + "\n")
            for oi, opt in enumerate(rq["options"]):
                mcq_md.append(f"- **{chr(65+oi)}.** {opt}")
            mcq_md.append(f"\n<details><summary>Answer & Rationales</summary>\n\n**Correct:** {chr(65+rq['correctIndex'])}\n")
            for oi, rat in enumerate(rq["rationales"]):
                mcq_md.append(f"- **{chr(65+oi)}:** {rat}")
            mcq_md.append("\n</details>\n")

    mcq_md.append("## Part D: Summative Post-Test (14 Items — 2 per Unit)\n")
    for idx, q in enumerate(ass["posttest"], 1):
        mcq_md.append(f"### Post-Q{idx} (`{q['objId']}` · {q['bloom']} · {q['miller']} · {q['sourcePage']})")
        mcq_md.append(q["stem"] + "\n")
        for oi, opt in enumerate(q["options"]):
            mcq_md.append(f"- **{chr(65+oi)}.** {opt}")
        mcq_md.append(f"\n<details><summary>Answer & Option-by-Option Rationales</summary>\n\n**Correct:** {chr(65+q['correctIndex'])}\n")
        for oi, rat in enumerate(q["rationales"]):
            mcq_md.append(f"- **{chr(65+oi)}:** {rat}")
        mcq_md.append("\n</details>\n")

    with open(os.path.join(PROJ, "wiki", "mcqs", "mission_1000_days_mcqs.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(mcq_md))

    print(f"Generated {len(units)} unit markdowns, {len(ass['flashcards'])} flashcards + Anki TSV, and 76 total MCQs.")

if __name__ == "__main__":
    main()
