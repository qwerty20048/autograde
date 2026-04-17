"""Tests for AutoGrade NLP grading engine."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../backend"))

from services.grader import (
    grade, preprocess, tfidf_similarity, keyword_coverage, _letter
)


class TestPreprocess:
    def test_removes_stopwords(self):
        tokens = preprocess("the cat is on the mat")
        assert "the" not in tokens
        assert "is" not in tokens

    def test_returns_tokens(self):
        tokens = preprocess("gradient descent optimization")
        assert "gradient" in tokens


class TestTfidfSimilarity:
    def test_identical_texts_score_one(self):
        s = tfidf_similarity("gradient descent optimization", "gradient descent optimization")
        assert s > 0.99

    def test_empty_answer_scores_zero(self):
        s = tfidf_similarity("", "gradient descent optimization")
        assert s == 0.0

    def test_unrelated_texts_score_low(self):
        s = tfidf_similarity("pizza pasta tomato", "gradient descent optimization algorithm")
        assert s < 0.2


class TestKeywordCoverage:
    def test_all_keywords_present(self):
        result = keyword_coverage("gradient descent optimization loss function", ["gradient", "loss"])
        assert result["coverage"] == 1.0
        assert len(result["misses"]) == 0

    def test_missing_keywords(self):
        result = keyword_coverage("unrelated answer text here", ["gradient", "optimization"])
        assert result["coverage"] == 0.0
        assert len(result["hits"]) == 0


class TestGrade:
    def test_strong_answer_gets_high_score(self):
        result = grade(
            student_answer="Gradient descent is an optimization algorithm that minimizes the loss function using the negative gradient and a learning rate.",
            rubric_answer ="Gradient descent minimizes a loss function iteratively using the negative gradient direction scaled by a learning rate.",
            keywords=["gradient", "loss function", "learning rate", "optimization"],
            max_points=10,
        )
        assert result["score"] >= 7.0
        assert result["letter_grade"] in ("A", "B")

    def test_empty_answer_scores_zero(self):
        result = grade("", "Some model answer.", ["keyword"], max_points=10)
        assert result["score"] == 0
        assert result["letter_grade"] == "F"

    def test_score_within_bounds(self):
        result = grade("some answer", "some reference", ["some"], max_points=10)
        assert 0 <= result["score"] <= 10

    def test_feedback_is_list(self):
        result = grade("answer text", "reference text", ["text"])
        assert isinstance(result["feedback"], list)
        assert len(result["feedback"]) > 0


class TestLetterGrade:
    def test_grades(self):
        assert _letter(95) == "A"
        assert _letter(85) == "B"
        assert _letter(75) == "C"
        assert _letter(65) == "D"
        assert _letter(50) == "F"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
