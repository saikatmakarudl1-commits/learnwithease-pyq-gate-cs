#!/usr/bin/env python3
"""Rebuilds gate/cs/shards/subjects/*.json and gate/cs/manifest.json (2011–2026 · 26 shifts) automatically on push."""
import json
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


def main():
    years_dir = ROOT / "gate/cs/shards/years"
    subjects_dir = ROOT / "gate/cs/shards/subjects"
    years_dir.mkdir(parents=True, exist_ok=True)
    subjects_dir.mkdir(parents=True, exist_ok=True)
    (ROOT / "gate/cs/pdfs").mkdir(parents=True, exist_ok=True)
    (ROOT / "gate/cs/assets").mkdir(parents=True, exist_ok=True)

    all_questions = []
    parsed_counts = {}
    for f in sorted(years_dir.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        qs = data.get("questions", []) if isinstance(data, dict) else data
        all_questions.extend(qs)
        parsed_counts[f.stem.lower()] = len(qs)

    unique_qs = list({q["id"]: q for q in all_questions}.values())
    all_yrs = [q["year"] for q in unique_qs]
    min_yr = min(2011, min(all_yrs)) if all_yrs else 2011
    max_yr = max(2026, max(all_yrs)) if all_yrs else 2026

    subjects_meta = []
    for sid, sname in GATE_CS_SUBJECTS:
        sq = sorted(
            [q for q in unique_qs if q.get("subjectId") == sid],
            key=lambda x: (-x.get("year", 0), x.get("questionNumber", 0)),
        )
        rel = f"gate/cs/shards/subjects/{sid}.json"
        (ROOT / rel).write_text(json.dumps({"subjectId": sid, "subjectName": sname, "questions": sq}, indent=2, ensure_ascii=False), encoding="utf-8")
        yrs = [q["year"] for q in sq] or [min_yr, max_yr]
        subjects_meta.append({
            "subjectId": sid,
            "subjectName": sname,
            "shardPath": rel,
            "questionCount": len(sq),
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
            q_cnt = parsed_counts.get(f"{yr}_{sc}", 0)
            entry = {
                "id": f"gate-cs-{yr}-{sc}",
                "year": yr,
                "shift": sh,
                "title": f"GATE {yr} CS & IT ({sh})",
                "organizingInstitute": GATE_ORGANIZERS.get(yr, "IIT"),
                "pdfPath": pdf_rel,
                "answerKeyPdfPath": key_rel if (ROOT / key_rel).exists() else None,
                "shardPath": shard_rel,
                "questionCount": q_cnt if q_cnt > 0 else 65,
                "pdfSizeKb": round(pdf_abs.stat().st_size / 1024) if has_pdf else None,
                "hasPdf": has_pdf,
                "hasParsedQuestions": q_cnt > 0,
            }
            years_list.append({k: v for k, v in entry.items() if v is not None})

    span = f"{min_yr}–{max_yr}"
    manifest = {
        "schemaVersion": 2,
        "exam": "GATE",
        "paper": "CS",
        "paperName": "Computer Science & Information Technology",
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "totalQuestions": len(unique_qs),
        "totalPdfs": total_pdfs,
        "yearRange": [min_yr, max_yr],
        "years": years_list,
        "subjects": subjects_meta,
        "readyMadeFullMocks": [
            {
                "id": f"gate-cs-full-mock-{i}",
                "title": f"GATE CS Full-Length Mock Test #{i}",
                "description": f"Authentic 65-Question / 100-Mark / 180-Minute GATE CS paper pooled across the {span} PYQ bank (26 shifts).",
                "kind": "FULL_EXAM",
                "questionCount": 65,
                "totalMarks": 100,
                "durationMinutes": 180,
                "seed": 202600 + i,
                "yearRangeLabel": f"{span} PYQ Bank",
            }
            for i in range(1, 7)
        ],
        "readyMadeSubjectSets": [
            {
                "id": f"gate-cs-subj-{sid}-set-{set_no}",
                "title": f"{sname} — PYQ Set #{set_no}",
                "description": f"25 curated GATE CS PYQs in {sname} ({span}) with MCQ, MSQ, NAT & MTA grading.",
                "kind": "SUBJECT_TEST",
                "subjectId": sid,
                "subjectName": sname,
                "questionCount": 25,
                "totalMarks": 39,
                "durationMinutes": 65,
                "seed": 300100 + idx * 10 + set_no,
                "yearRangeLabel": span,
            }
            for idx, (sid, sname) in enumerate(GATE_CS_SUBJECTS)
            for set_no in (1, 2)
        ],
    }

    (ROOT / "gate/cs/manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Manifest rebuilt ({span}, 26 shifts): {len(unique_qs)} questions, {total_pdfs} PDFs.")


if __name__ == "__main__":
    main()
