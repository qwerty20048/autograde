from flask import Blueprint, jsonify, request
from models.db import list_submissions, get_submission
import csv, io
from flask import Response

submissions_bp = Blueprint("submissions", __name__)


@submissions_bp.route("/", methods=["GET"])
def get_all():
    rubric_id = request.args.get("rubric_id", type=int)
    return jsonify(list_submissions(rubric_id))


@submissions_bp.route("/<int:sub_id>", methods=["GET"])
def get_one(sub_id):
    sub = get_submission(sub_id)
    if not sub:
        return jsonify({"error": "Not found"}), 404
    return jsonify(sub)


@submissions_bp.route("/export", methods=["GET"])
def export_csv():
    """Export all submissions as a CSV grade book."""
    rubric_id = request.args.get("rubric_id", type=int)
    subs = list_submissions(rubric_id)

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Student", "Total Score", "Max Score", "Percentage", "Grade", "Graded At"])
    for s in subs:
        writer.writerow([
            s["id"], s["student_name"],
            s["total_score"], s["max_score"],
            s["percentage"], s["letter_grade"], s["graded_at"]
        ])

    buf.seek(0)
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=grades.csv"}
    )
