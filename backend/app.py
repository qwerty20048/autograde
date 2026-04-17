"""
AutoGrade — Flask API
Run: python app.py  →  http://localhost:5001
"""

from flask import Flask
from flask_cors import CORS
from models.db import init_db
from routes.rubrics     import rubrics_bp
from routes.submissions import submissions_bp
from routes.grade       import grade_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(rubrics_bp,     url_prefix="/api/rubrics")
app.register_blueprint(submissions_bp, url_prefix="/api/submissions")
app.register_blueprint(grade_bp,       url_prefix="/api/grade")


@app.route("/health")
def health():
    return {"status": "ok", "service": "AutoGrade API"}


@app.errorhandler(404)
def not_found(e):
    return {"error": "Not found"}, 404


@app.errorhandler(500)
def server_error(e):
    return {"error": "Internal server error"}, 500


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5001)
