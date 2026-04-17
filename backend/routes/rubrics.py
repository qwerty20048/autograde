from flask import Blueprint, request, jsonify
from models.db import create_rubric, get_rubric, list_rubrics, delete_rubric, rubric_stats

rubrics_bp = Blueprint("rubrics", __name__)


@rubrics_bp.route("/", methods=["GET"])
def get_rubrics():
    return jsonify(list_rubrics())


@rubrics_bp.route("/", methods=["POST"])
def post_rubric():
    data = request.get_json(force=True)
    if not data.get("title") or not data.get("questions"):
        return jsonify({"error": "title and questions required"}), 422
    rubric = create_rubric(data["title"], data.get("description", ""), data["questions"])
    return jsonify(rubric), 201


@rubrics_bp.route("/<int:rubric_id>", methods=["GET"])
def get_one(rubric_id):
    rubric = get_rubric(rubric_id)
    if not rubric:
        return jsonify({"error": "Not found"}), 404
    rubric["stats"] = rubric_stats(rubric_id)
    return jsonify(rubric)


@rubrics_bp.route("/<int:rubric_id>", methods=["DELETE"])
def delete_one(rubric_id):
    delete_rubric(rubric_id)
    return jsonify({"deleted": rubric_id})
