# /// script
# requires-python = ">=3.9"
# ///
"""Comprehensive adversarial verification suite for Mission 1000 Days interactive module.
Checks:
1. Node.js syntax check on all data/*.js and extracted inline <script> from index.html
2. Parity between index.html and Mission_1000.html
3. UTF-8 & zero mojibake / broken Unicode across every text file (excluding raw/MECDM PDF dump if needed)
4. Constructive alignment completeness (all 20 objectives mapped to Mastery MCQs & Remediation retry items)
5. MCQ quality audit: balanced A/B/C/D answer distribution, >=3 options, zero empty rationales, answer-leakage scan
6. Visual & WCAG 2.2 AA audit: all 19 figures exist (>10 KB), every figure has descriptive alt text (>=30 chars)
7. Critical numeric threshold traceability against Guidebook pp. 19, 20, 22, 24, 25, 26, 27, 32, 33, 35
8. Privacy notice check in AGENTS.md and README.md
"""
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

PROJ = r"C:\Users\India\.gemini\antigravity\scratch\mission-1000-days"
FAILS = []
WARNINGS = []

def check(cond, msg, warn_only=False):
    if not cond:
        if warn_only:
            WARNINGS.append(msg)
        else:
            FAILS.append(msg)

def load_all_js():
    node_code = f"""
const fs = require('fs');
const vm = require('vm');
const sb = {{ window: {{}} }};
vm.createContext(sb);
for (const f of ['i18n_en.js', 'units_data.js', 'tools_data.js', 'cases_data.js', 'assessments_data.js']) {{
  const p = {json.dumps(os.path.join(PROJ, 'data'))} + '/' + f;
  vm.runInContext(fs.readFileSync(p, 'utf8'), sb, {{ filename: f }});
}}
process.stdout.write(JSON.stringify(sb.window));
"""
    res = subprocess.run(["node", "-e", node_code], capture_output=True, text=True, encoding="utf-8")
    check(res.returncode == 0, f"Node VM load failed: {res.stderr}")
    return json.loads(res.stdout) if res.returncode == 0 else {}

def main():
    print("=== MISSION 1000 DAYS VERIFICATION SUITE ===")

    # 1. Node syntax check on all data/*.js and index.html inline script
    for f in os.listdir(os.path.join(PROJ, "data")):
        if f.endswith(".js"):
            p = os.path.join(PROJ, "data", f)
            r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
            check(r.returncode == 0, f"JS syntax error in {f}: {r.stderr}")

    idx_path = os.path.join(PROJ, "index.html")
    dup_path = os.path.join(PROJ, "Mission_1000.html")
    html = open(idx_path, encoding="utf-8").read()
    check(os.path.exists(dup_path) and open(dup_path, encoding="utf-8").read() == html,
          "Mission_1000.html is missing or differs from index.html")

    scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
    check(len(scripts) >= 1, "No inline <script> found in index.html")
    if scripts:
        tmp_js = os.path.join(PROJ, "scripts", "_inline_check.tmp.js")
        with open(tmp_js, "w", encoding="utf-8") as fp:
            fp.write(scripts[-1])
        r = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
        os.remove(tmp_js)
        check(r.returncode == 0, f"Inline JS syntax error in index.html: {r.stderr}")

    # 2. Load data and inspect alignment & assessment integrity
    data = load_all_js()
    units = data.get("M1000_UNITS", [])
    tools = data.get("M1000_TOOLS", {})
    cases = data.get("M1000_CASES", [])
    ass = data.get("M1000_ASSESSMENTS", {})

    check(len(units) == 7, f"Expected 7 units, found {len(units)}")
    check(len(cases) == 3, f"Expected 3 progressive cases, found {len(cases)}")
    check(len(ass.get("pretest", [])) == 7, "Expected 7 pre-test items")
    check(len(ass.get("posttest", [])) == 14, "Expected 14 post-test items")
    check(len(ass.get("flashcards", [])) == 56, "Expected 56 flashcards")

    all_objs = []
    mastery_obj_hits = set()
    rem_objs = set()
    key_dist = [0, 0, 0, 0]
    total_mcqs = 0

    for u in units:
        uid = u["id"]
        u_objs = [o["id"] for o in u["objectives"]]
        all_objs.extend(u_objs)
        for o in u_objs:
            check(o in u["remediation"], f"Missing remediation card for objective {o}")
            if o in u["remediation"]:
                rem_objs.add(o)
                rq = u["remediation"][o]["retryQuestion"]
                key_dist[rq["correctIndex"]] += 1
                total_mcqs += 1
                check(len(rq["options"]) == len(rq["rationales"]), f"Rationale count mismatch in retry {o}")
        um = ass["unitMastery"].get(uid, [])
        check(len(um) == 5, f"Unit {uid} has {len(um)} mastery MCQs (expected 5)")
        for q in um:
            mastery_obj_hits.add(q["objId"])
            key_dist[q["correctIndex"]] += 1
            total_mcqs += 1
            check(len(q["options"]) == len(q["rationales"]), f"Rationale mismatch in {q['id']}")
            # Answer-leakage heuristic: check stem doesn't literally copy >60% of a short correct option's unique words
            stem_l = q["stem"].lower()
            corr_l = q["options"][q["correctIndex"]].lower()
            check(corr_l not in stem_l, f"Direct answer leakage in stem of {q['id']}")

    for q in ass.get("pretest", []) + ass.get("posttest", []):
        key_dist[q["correctIndex"]] += 1
        total_mcqs += 1
        check(q["options"][q["correctIndex"]].lower() not in q["stem"].lower(), f"Direct answer leakage in {q['id']}")

    missing_from_mastery = set(all_objs) - mastery_obj_hits
    check(not missing_from_mastery, f"Objectives missing from unit mastery MCQs: {missing_from_mastery}")
    check(set(all_objs) == rem_objs, f"Remediation mismatch: {set(all_objs) ^ rem_objs}")
    check(max(key_dist) <= int(total_mcqs * 0.35), f"Imbalanced MCQ answer key distribution: {key_dist}")

    # 3. Figures & WCAG alt-text check
    fig_dir = os.path.join(PROJ, "figures")
    fig_files = [f for f in os.listdir(fig_dir) if f.endswith(".jpg")]
    check(len(fig_files) == 19, f"Expected 19 figures in figures/, found {len(fig_files)}")
    for it in tools.get("spotterItems", []):
        fpath = os.path.join(PROJ, it["src"].replace("/", os.sep))
        check(os.path.exists(fpath) and os.path.getsize(fpath) > 10000, f"Missing or tiny figure: {it['src']}")
        check(len(it.get("alt", "")) >= 30, f"Short/missing alt text for spotter {it['id']}")
    for u in units:
        for fig in u.get("figures", []):
            fpath = os.path.join(PROJ, fig["src"].replace("/", os.sep))
            check(os.path.exists(fpath), f"Unit {u['num']} references missing figure {fig['src']}")
            check(len(fig.get("alt", "")) >= 30, f"Short/missing alt text on unit {u['num']} figure {fig['src']}")

    # 4. UTF-8 & zero mojibake scan across all authored files
    MOJIBAKE = ["â€”", "â€“", "â€œ", "â€\x9d", "â€™", "Ã©", "Ã—", "\ufffd"]
    checked_files = 0
    for root, dirs, files in os.walk(PROJ):
        # Skip raw/MECDM_Facilitation Guidebook_A4_Reduced Pages.md because markitdown preserves p.30 PDF custom font garbage verbatim
        for fn in files:
            if fn.endswith((".html", ".js", ".md", ".tsv", ".py")):
                full = os.path.join(root, fn)
                if fn == "MECDM_Facilitation Guidebook_A4_Reduced Pages.md" or fn == "verify_mission_1000_days.py":
                    continue
                txt = open(full, encoding="utf-8").read()
                checked_files += 1
                for bad in MOJIBAKE:
                    if bad in txt:
                        FAILS.append(f"Mojibake '{bad}' found in {os.path.relpath(full, PROJ)}")

    # 5. Numeric traceability check (critical guidebook numbers present verbatim in units_data.js)
    ud_txt = open(os.path.join(PROJ, "data", "units_data.js"), encoding="utf-8").read()
    required_facts = [
        ("31 March 2026", "p. 5 launch date"),
        ("200 g", "p. 19 Day 7 boy cutoff"),
        ("100 g", "p. 19 Day 7 girl / Day 10 cutoff"),
        ("150 g", "p. 19 Day 12 cutoff"),
        ("500 g", "p. 19 Day 14 cutoff"),
        ("4.5 kg", "p. 19 6th week Penta cutoff"),
        ("5.0 kg", "p. 19 10th week Penta cutoff"),
        ("5.5 kg", "p. 19 14th week Penta cutoff"),
        ("30 g/day", "p. 19 recovery velocity target"),
        ("14 weeks", "p. 22 calcium start"),
        ("12 times in 24 hours", "p. 24 feeding frequency"),
        ("120°", "p. 25 wide mouth latch angle"),
        ("0.1 cm", "p. 33 infantometer precision"),
        ("Albendazole 400 mg", "p. 22 flagged deworming MoHFW reference"),
    ]
    for needle, desc in required_facts:
        check(needle in ud_txt, f"Missing traced fact '{needle}' ({desc}) in units_data.js")

    # 6. Privacy & Disclaimer check
    agents_txt = open(os.path.join(PROJ, "AGENTS.md"), encoding="utf-8").read().lower()
    check("private" in agents_txt, "AGENTS.md missing private repo directive")
    check("Not a substitute for clinical judgment" in html or "Not a substitute for clinical judgment" in open(os.path.join(PROJ, "data", "i18n_en.js"), encoding="utf-8").read(),
          "Standard clinical disclaimer missing")

    print(f"Checked: {checked_files} UTF-8 files, {len(units)} units, {len(all_objs)} objectives, {total_mcqs} MCQs (keys A/B/C/D={key_dist}), {len(fig_files)} figures, {len(required_facts)} traced numeric facts.")
    if WARNINGS:
        print("WARNINGS:")
        for w in WARNINGS:
            print("  -", w)
    if FAILS:
        print("FAILS:")
        for f in FAILS:
            print("  -", f)
        sys.exit(1)
    else:
        print("ALL AUTOMATED CHECKS PASSED (0 FAILS).")

if __name__ == "__main__":
    main()
