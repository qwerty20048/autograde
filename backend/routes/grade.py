"""
AutoGrade — Grade Routes
POST /api/grade/answer     — grade a single answer
POST /api/grade/submission — grade a full submission (all questions)
"""

from flask import Blueprint, request, jsonify
from services.grader import grade
from models.db import get_rubric, save_submission
import statistics

grade_bp = Blueprint("grade", __name__)


@grade_bp.route("/answer", methods=["POST"])
def grade_answer():
    data = request.get_json(force=True)
    required = ["student_answer", "rubric_answer", "keywords"]
    missing  = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 422

    result = grade(
        student_answer = data["student_answer"],
        rubric_answer  = data["rubric_answer"],
        keywords       = data["keywords"],
        max_points     = float(data.get("max_points", 10)),
        use_bert       = bool(data.get("use_bert", False)),
    )
    return jsonify(result)


@grade_bp.route("/submission", methods=["POST"])
def grade_submission():
    data = request.get_json(force=True)
    rubric_id    = data.get("rubric_id")
    student_name = data.get("student_name", "Anonymous")
    answers      = data.get("answers", [])   # list of strings

    if not rubric_id or not answers:
        return jsonify({"error": "rubric_id and answers required"}), 422

    rubric = get_rubric(rubric_id)
    if not rubric:
        return jsonify({"error": "Rubric not found"}), 404

    questions = rubric["questions"]
    if len(answers) != len(questions):
        return jsonify({"error": f"Expected {len(questions)} answers, got {len(answers)}"}), 422

    results   = []
    for q, ans in zip(questions, answers):
        r = grade(
            student_answer = ans,
            rubric_answer  = q["model_answer"],
            keywords       = q.get("keywords", []),
            max_points     = float(q.get("max_points", 10)),
        )
        r["question"] = q["question"]
        results.append(r)

    total    = sum(r["score"]      for r in results)
    max_s    = sum(r["max_points"] for r in results)
    pct      = round(total / max_s * 100, 1) if max_s else 0
    letter   = _letter(pct)

    submission = save_submission(
        rubric_id, student_name, answers, results, total, max_s, pct, letter
    )

    return jsonify({
        "submission_id": submission["id"],
        "student_name":  student_name,
        "total_score":   total,
        "max_score":     max_s,
        "percentage":    pct,
        "letter_grade":  letter,
        "results":       results,
    })


def _letter(pct):
    if pct >= 90: return "A"
    if pct >= 80: return "B"
    if pct >= 70: return "C"
    if pct >= 60: return "D"
    return "F"
