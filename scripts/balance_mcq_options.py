# /// script
# requires-python = ">=3.9"
# ///
"""Deterministically permute MCQ option orders across data/*.js so correct answers
are evenly distributed across A/B/C/D (never all 'A'), preserving rationales & indices.
"""
import hashlib
import json
import os
import random
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

PROJ = r"C:\Users\India\.gemini\antigravity\scratch\mission-1000-days"
DATA_DIR = os.path.join(PROJ, "data")

def load_var(filename, varname):
    path = os.path.join(DATA_DIR, filename)
    node_code = f"""
const fs = require('fs');
const vm = require('vm');
const sb = {{ window: {{}} }};
vm.createContext(sb);
vm.runInContext(fs.readFileSync({json.dumps(path)}, 'utf8'), sb);
process.stdout.write(JSON.stringify(sb.window[{json.dumps(varname)}]));
"""
    res = subprocess.run(["node", "-e", node_code], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(res.stdout)

def save_var(filename, varname, header_comment, obj):
    path = os.path.join(DATA_DIR, filename)
    content = f"{header_comment}\nwindow.{varname} = {json.dumps(obj, ensure_ascii=False, indent=2)};\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def shuffle_q(q, seed_key, target_pos=None):
    opts = q["options"]
    n = len(opts)
    old_c = q["correctIndex"]
    rats = q.get("rationales")
    h = int(hashlib.sha256(seed_key.encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(h)
    order = list(range(n))
    rng.shuffle(order)
    if target_pos is not None and target_pos < n:
        cur_pos = order.index(old_c)
        order[cur_pos], order[target_pos] = order[target_pos], order[cur_pos]
    q["options"] = [opts[i] for i in order]
    q["correctIndex"] = order.index(old_c)
    if rats and len(rats) == n:
        q["rationales"] = [rats[i] for i in order]

def main():
    # 1. Balance assessments_data.js
    ass = load_var("assessments_data.js", "M1000_ASSESSMENTS")
    counts = [0, 0, 0, 0]
    for idx, q in enumerate(ass["pretest"]):
        shuffle_q(q, f"pre_{q['id']}", target_pos=idx % len(q["options"]))
        counts[q["correctIndex"]] += 1
    k = 0
    for uid in sorted(ass["unitMastery"].keys()):
        for q in ass["unitMastery"][uid]:
            shuffle_q(q, f"um_{q['id']}", target_pos=k % len(q["options"]))
            counts[q["correctIndex"]] += 1
            k += 1
    for idx, q in enumerate(ass["posttest"]):
        shuffle_q(q, f"post_{q['id']}", target_pos=(idx + 1) % len(q["options"]))
        counts[q["correctIndex"]] += 1
    save_var(
        "assessments_data.js",
        "M1000_ASSESSMENTS",
        "// Mission 1000 Days — Assessments & Active Recall Data (Balanced A/B/C/D Keys)",
        ass,
    )

    # 2. Balance units_data.js (inlineChecks + remediation retryQuestions)
    units = load_var("units_data.js", "M1000_UNITS")
    rc = 0
    for ui, u in enumerate(units):
        ic = u["inlineCheck"]
        shuffle_q(ic, f"ic_{u['id']}", target_pos=(ui + 2) % len(ic["options"]))
        counts[ic["correctIndex"]] += 1
        for oid, rem in u["remediation"].items():
            rq = rem["retryQuestion"]
            shuffle_q(rq, f"rem_{oid}", target_pos=rc % len(rq["options"]))
            counts[rq["correctIndex"]] += 1
            rc += 1
    save_var(
        "units_data.js",
        "M1000_UNITS",
        "// Mission 1000 Days — All 7 Three-Depth Self-Paced Remediable Units (Balanced Keys)",
        units,
    )

    # 3. Balance tools_data.js (cuedwellDrill)
    tools = load_var("tools_data.js", "M1000_TOOLS")
    for idx, cd in enumerate(tools["cuedwellDrill"]):
        shuffle_q(cd, f"cd_{cd['id']}", target_pos=(idx + 1) % len(cd["options"]))
        counts[cd["correctIndex"]] += 1
    save_var(
        "tools_data.js",
        "M1000_TOOLS",
        "// Mission 1000 Days — Interactive Field Tools Data (Balanced Drill Keys)",
        tools,
    )

    # 4. Balance cases_data.js (stage options)
    cases = load_var("cases_data.js", "M1000_CASES")
    si = 0
    for c in cases:
        for st in c["stages"]:
            opts = st["options"]
            n = len(opts)
            best_i = max(range(n), key=lambda i: opts[i]["score"])
            h = int(hashlib.sha256(f"{c['id']}_s{st['stageNum']}".encode("utf-8")).hexdigest()[:8], 16)
            rng = random.Random(h)
            order = list(range(n))
            rng.shuffle(order)
            target = si % n
            cur_pos = order.index(best_i)
            order[cur_pos], order[target] = order[target], order[cur_pos]
            st["options"] = [opts[i] for i in order]
            si += 1
    save_var(
        "cases_data.js",
        "M1000_CASES",
        "// Mission 1000 Days — 3 INACSL-Standard Progressive Branching Cases (Balanced Keys)",
        cases,
    )

    print("Balanced MCQ key distribution [A, B, C, D]:", counts)

if __name__ == "__main__":
    main()
