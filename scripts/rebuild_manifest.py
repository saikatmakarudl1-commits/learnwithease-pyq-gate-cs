#!/usr/bin/env python3
"""
LearnWithEase v4.1 — Rebuilds ALL 11 Subject Shards, `manifest.json` (1991–2026 · 46 Papers ·
85 Ready-Made GATE 2027 Test Series), and `pattern_2027.json` automatically on push!
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GATE_CS_SUBJECTS = [
    ("general-aptitude", "General Aptitude (GA)"),
    ("cs-eng-math", "Engineering Mathematics"),
    ("cs-digital-logic", "Digital Logic"),
    ("cs-coa", "Computer Organization & Architecture"),
    ("cs-pds", "Programming & Data Structures"),
    ("cs-algorithms", "Algorithms"),
    ("cs-toc", "Theory of Computation"),
    ("cs-compiler", "Compiler Design"),
    ("cs-os", "Operating System"),
    ("cs-dbms", "Databases"),
    ("cs-cn", "Computer Networks"),
]

GATE_ORGANIZERS = {
    2026: "IIT Guwahati", 2025: "IIT Roorkee", 2024: "IISc Bengaluru", 2023: "IIT Kanpur",
    2022: "IIT Kharagpur", 2021: "IIT Bombay", 2020: "IIT Delhi", 2019: "IIT Madras",
    2018: "IIT Guwahati", 2017: "IIT Roorkee", 2016: "IISc Bengaluru", 2015: "IIT Kanpur",
    2014: "IIT Kharagpur", 2013: "IIT Bombay", 2012: "IIT Delhi", 2011: "IIT Madras",
    2010: "IIT Guwahati", 2009: "IIT Roorkee", 2008: "IISc Bengaluru", 2007: "IIT Kanpur",
    2006: "IIT Kharagpur", 2005: "IIT Bombay", 2004: "IIT Delhi", 2003: "IIT Madras",
    2002: "IISc Bengaluru", 2001: "IIT Kanpur", 2000: "IIT Kharagpur", 1999: "IIT Bombay",
    1998: "IIT Delhi", 1997: "IIT Madras", 1996: "IISc Bengaluru", 1995: "IIT Kanpur",
    1994: "IIT Kharagpur", 1993: "IIT Bombay", 1992: "IIT Delhi", 1991: "IIT Madras",
}

SHIFTS_BY_YEAR = {
    2014: ["Set 1", "Set 2", "Set 3"],
    2015: ["Set 1", "Set 2", "Set 3"],
    2016: ["Set 1", "Set 2"],
    2017: ["Set 1", "Set 2"],
    2021: ["Set 1", "Set 2"],
    2024: ["Set 1", "Set 2"],
    2025: ["Set 1", "Set 2"],
    2026: ["Set 1", "Set 2"],
}

FULL_MOCK_TIERS = [
    ("Foundation Series", 1, 5, "Balanced 36-year GATE 2027 syllabus pool (1991–2026) calibrated to modern MCQ/MSQ/NAT ratios."),
    ("Modern CBT Series", 6, 10, "High-MSQ & NAT focus modeled on 2021–2026 IIT shifts under strict GATE 2027 syllabus norms."),
    ("Rank Booster Series", 11, 15, "High-rigor 2-mark numerical & conceptual selection including remade classic GATE gems."),
    ("Grand Final Series", 16, 20, "Full-dress IIT Madras GATE 2027 simulation (65 Qs · 100 Marks · 180 Mins · −1/3 & −2/3)."),
]

COMBO_SERIES = [
    ("combo-systems-1", "Systems Core Combo #1 (OS + COA + Digital Logic)", ["cs-os", "cs-coa", "cs-digital-logic"], 30, 75, 401001),
    ("combo-systems-2", "Systems Core Combo #2 (OS + COA + Digital Logic)", ["cs-os", "cs-coa", "cs-digital-logic"], 30, 75, 401002),
    ("combo-algo-pds-1", "Programming & Algorithms Sprint #1 (PDS + Algorithms)", ["cs-pds", "cs-algorithms"], 30, 75, 402001),
    ("combo-algo-pds-2", "Programming & Algorithms Sprint #2 (PDS + Algorithms)", ["cs-pds", "cs-algorithms"], 30, 75, 402002),
    ("combo-theory-1", "Theory & Languages Combo #1 (TOC + Compiler + Discrete Math)", ["cs-toc", "cs-compiler", "cs-eng-math"], 30, 75, 403001),
    ("combo-theory-2", "Theory & Languages Combo #2 (TOC + Compiler + Discrete Math)", ["cs-toc", "cs-compiler", "cs-eng-math"], 30, 75, 403002),
    ("combo-data-net-1", "Data & Networks Combo #1 (DBMS + Computer Networks)", ["cs-dbms", "cs-cn"], 30, 75, 404001),
    ("combo-data-net-2", "Data & Networks Combo #2 (DBMS + Computer Networks)", ["cs-dbms", "cs-cn"], 30, 75, 404002),
    ("combo-math-ga-1", "Scoring Boost Combo #1 (Eng Math + General Aptitude)", ["cs-eng-math", "general-aptitude"], 30, 70, 405001),
    ("combo-math-ga-2", "Scoring Boost Combo #2 (Eng Math + General Aptitude)", ["cs-eng-math", "general-aptitude"], 30, 70, 405002),
]


def main():
    years_dir = ROOT / "gate/cs/shards/years"
    subjects_dir = ROOT / "gate/cs/shards/subjects"
    years_dir.mkdir(parents=True, exist_ok=True)
    subjects_dir.mkdir(parents=True, exist_ok=True)
    (ROOT / "gate/cs/pdfs").mkdir(parents=True, exist_ok=True)
    (ROOT / "gate/cs/assets").mkdir(parents=True, exist_ok=True)

    all_questions = []
    parsed_stats = {}
    for f in sorted(years_dir.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        qs = data.get("questions", []) if isinstance(data, dict) else data
        all_questions.extend(qs)
        eligible = sum(1 for q in qs if q.get("gate2027InSyllabus", True) is not False)
        remade = sum(1 for q in qs if q.get("convertedFromLegacy") is True)
        parsed_stats[f.stem.lower()] = {
            "count": len(qs),
            "eligible": eligible,
            "remade": remade,
        }

    unique_qs = list({q["id"]: q for q in all_questions}.values())
    all_yrs = [q["year"] for q in unique_qs]
    min_yr = min(1991, min(all_yrs)) if all_yrs else 1991
    max_yr = max(2026, max(all_yrs)) if all_yrs else 2026

    subjects_meta = []
    for sid, sname in GATE_CS_SUBJECTS:
        sq = sorted(
            [q for q in unique_qs if q.get("subjectId") == sid],
            key=lambda x: (-x.get("year", 0), int(re.sub(r"\D", "", str(x.get("questionNumber", 0))) or 0)),
        )
        rel = f"gate/cs/shards/subjects/{sid}.json"
        (ROOT / rel).write_text(
            json.dumps({"subjectId": sid, "subjectName": sname, "questions": sq}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        yrs = [q["year"] for q in sq] or [min_yr, max_yr]
        elig_cnt = sum(1 for q in sq if q.get("gate2027InSyllabus", True) is not False)
        subjects_meta.append({
            "subjectId": sid,
            "subjectName": sname,
            "shardPath": rel,
            "questionCount": len(sq),
            "gate2027EligibleCount": elig_cnt,
            "yearSpan": [min(yrs), max(yrs)],
        })

    years_list = []
    total_pdfs = 0
    for yr in range(max_yr, min_yr - 1, -1):
        shifts = SHIFTS_BY_YEAR.get(yr, ["Single Shift"])
        for idx, sh in enumerate(shifts, 1):
            sc = f"s{idx}"
            pdf_rel = f"gate/cs/pdfs/GATE_CS_{yr}_{sc.upper()}.pdf"
            key_rel = f"gate/cs/pdfs/GATE_CS_{yr}_{sc.upper()}_Key.pdf"
            shard_rel = f"gate/cs/shards/years/{yr}_{sc}.json"
            pdf_abs = ROOT / pdf_rel
            has_pdf = pdf_abs.exists()
            if has_pdf:
                total_pdfs += 1
            st = parsed_stats.get(f"{yr}_{sc}", {"count": 0, "eligible": 0, "remade": 0})
            entry = {
                "id": f"gate-cs-{yr}-{sc}",
                "year": yr,
                "shift": sh,
                "title": f"GATE {yr} CS & IT ({sh})",
                "organizingInstitute": GATE_ORGANIZERS.get(yr, "IIT"),
                "pdfPath": pdf_rel,
                "answerKeyPdfPath": key_rel if (ROOT / key_rel).exists() else None,
                "shardPath": shard_rel,
                "questionCount": st["count"] if st["count"] > 0 else (65 if yr >= 2010 else 70),
                "gate2027EligibleCount": st["eligible"],
                "remadeDescriptiveCount": st["remade"],
                "pdfSizeKb": round(pdf_abs.stat().st_size / 1024) if has_pdf else None,
                "hasPdf": has_pdf,
                "hasParsedQuestions": st["count"] > 0,
            }
            years_list.append({k: v for k, v in entry.items() if v is not None})

    total_eligible = sum(1 for q in unique_qs if q.get("gate2027InSyllabus", True) is not False)
    total_remade = sum(1 for q in unique_qs if q.get("convertedFromLegacy") is True)
    span = f"{min_yr}–{max_yr}"

    # 20 Full-Length GATE 2027 Ready-Made Mocks (4 Tiers x 5 Tests)
    ready_full_mocks = []
    for tier_name, start_n, end_n, desc in FULL_MOCK_TIERS:
        for i in range(start_n, end_n + 1):
            ready_full_mocks.append({
                "id": f"gate-cs-2027-mock-{i}",
                "title": f"GATE 2027 Full Mock #{i:02d} — {tier_name}",
                "description": desc,
                "seriesTier": tier_name,
                "kind": "FULL_EXAM",
                "questionCount": 65,
                "totalMarks": 100,
                "durationMinutes": 180,
                "seed": 202700 + i,
                "yearRangeLabel": f"{span} · Strict GATE 2027 Syllabus",
            })

    # 55 Subject-Wise Ready-Made Sets (5 Sets x 11 Subjects = 1,375 curated slots!)
    ready_subject_sets = []
    for idx, (sid, sname) in enumerate(GATE_CS_SUBJECTS):
        for set_no in range(1, 6):
            ready_subject_sets.append({
                "id": f"gate-cs-subj-{sid}-set-{set_no}",
                "title": f"{sname} — GATE 2027 Set #{set_no}",
                "description": f"25 GATE-2027-syllabus questions in {sname} pooled across {span} with modern MCQ (−1/3, −2/3), MSQ & NAT marking.",
                "seriesTier": f"Set {set_no} of 5",
                "kind": "SUBJECT_TEST",
                "subjectId": sid,
                "subjectName": sname,
                "questionCount": 25,
                "totalMarks": 39,
                "durationMinutes": 65,
                "seed": 302700 + idx * 10 + set_no,
                "yearRangeLabel": f"{span} · GATE 2027 Norms",
            })

    # 10 Multi-Subject Sectional Combo Tests (All strictly GATE 2027 norms)
    ready_combo_series = [
        {
            "id": cid,
            "title": ctitle,
            "description": "30-question multi-subject GATE 2027 sectional test enforcing official IIT Madras syllabus & last-5-year MCQ/MSQ/NAT distribution.",
            "seriesTier": "Multi-Subject Combo",
            "kind": "COMBO_SECTIONAL",
            "subjectIds": sids,
            "subjectName": ctitle,
            "questionCount": qcnt,
            "totalMarks": 47,
            "durationMinutes": dur,
            "seed": seed,
            "yearRangeLabel": f"{span} · GATE 2027 Norms",
        }
        for cid, ctitle, sids, qcnt, dur, seed in COMBO_SERIES
    ]

    manifest = {
        "schemaVersion": 4,
        "exam": "GATE",
        "paper": "CS",
        "paperName": "Computer Science & Information Technology",
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "totalQuestions": len(unique_qs),
        "totalGate2027Eligible": total_eligible,
        "totalRemadeLegacy": total_remade,
        "totalPdfs": total_pdfs,
        "yearRange": [min_yr, max_yr],
        "years": years_list,
        "subjects": subjects_meta,
        "readyMadeFullMocks": ready_full_mocks,
        "readyMadeSubjectSets": ready_subject_sets,
        "readyMadeComboSeries": ready_combo_series,
    }

    (ROOT / "gate/cs/manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Rolling 5-year empirical pattern summary (`gate/cs/pattern_2027.json`)
    recent_5y = [q for q in unique_qs if q.get("year", 0) >= max_yr - 4 and q.get("gate2027InSyllabus", True) is not False]
    shifts_5y = sorted({f"{q['year']}_{q.get('shift', 's1')}" for q in recent_5y})
    pattern_doc = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "windowYears": [max_yr - 4, max_yr],
        "shiftCount": len(shifts_5y),
        "sampleQuestions": len(recent_5y),
        "typeCounts": {t: sum(1 for q in recent_5y if q.get("type") == t) for t in ("MCQ", "MSQ", "NAT")},
        "subjectMarksAvg": {
            sid: round(sum(q.get("marks", 1) for q in recent_5y if q.get("subjectId") == sid) / max(1, len(shifts_5y)), 2)
            for sid, _ in GATE_CS_SUBJECTS
        },
    }
    (ROOT / "gate/cs/pattern_2027.json").write_text(json.dumps(pattern_doc, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[OK] Rebuilt manifest.json ({span} · {len(years_list)} papers · "
        f"{len(ready_full_mocks)} Full Mocks + {len(ready_subject_sets)} Subject Sets + {len(ready_combo_series)} Combo Tests = 85 Ready-Made Tests): "
        f"{len(unique_qs)} Qs ({total_eligible} GATE 2027 eligible, {total_remade} legacy remakes), {total_pdfs} PDFs."
    )


if __name__ == "__main__":
    main()
