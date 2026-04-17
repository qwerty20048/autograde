"""
AutoGrade — NLP Grading Engine
Uses TF-IDF cosine similarity as primary scorer with a BERT-based
semantic similarity fallback for short answers.

Grading pipeline:
  1. Preprocess both answer and rubric
  2. Compute TF-IDF cosine similarity
  3. Extract keyword coverage from rubric
  4. Compute weighted final score
  5. Generate per-dimension feedback
"""

import re
import math
import numpy as np
from collections import Counter
from functools import lru_cache

#  Text preprocessing 

STOPWORDS = {
    "a","an","the","is","are","was","were","be","been","being","have","has",
    "had","do","does","did","will","would","could","should","may","might",
    "shall","can","need","dare","ought","used","to","of","in","for","on","with",
    "at","by","from","as","into","through","during","before","after","above",
    "below","between","out","off","over","under","again","further","then",
    "once","here","there","when","where","why","how","all","both","each",
    "few","more","most","other","some","such","no","nor","not","only","own",
    "same","so","than","too","very","just","but","and","or","if","that","this",
    "it","its","i","you","he","she","we","they","what","which","who","whom",
}


def preprocess(text: str) -> list[str]:
    text   = text.lower()
    text   = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = text.split()
    return [t for t in tokens if t not in STOPWORDS and len(t) > 2]


def stem(word: str) -> str:
    """Lightweight Porter-like stemmer."""
    suffixes = ["ing", "tion", "ness", "ment", "ize", "ise", "ed", "er", "ly", "es", "s"]
    for s in suffixes:
        if word.endswith(s) and len(word) - len(s) >= 3:
            return word[: -len(s)]
    return word


def normalise_tokens(tokens: list[str]) -> list[str]:
    return [stem(t) for t in tokens]

#  TF-IDF 

def tf(tokens: list[str]) -> dict:
    counts = Counter(tokens)
    total  = len(tokens) or 1
    return {w: c / total for w, c in counts.items()}


def cosine_similarity(vec_a: dict, vec_b: dict) -> float:
    keys  = set(vec_a) | set(vec_b)
    dot   = sum(vec_a.get(k, 0) * vec_b.get(k, 0) for k in keys)
    mag_a = math.sqrt(sum(v ** 2 for v in vec_a.values())) or 1e-9
    mag_b = math.sqrt(sum(v ** 2 for v in vec_b.values())) or 1e-9
    return dot / (mag_a * mag_b)


def tfidf_similarity(answer: str, reference: str) -> float:
    tok_a = normalise_tokens(preprocess(answer))
    tok_r = normalise_tokens(preprocess(reference))
    if not tok_a or not tok_r:
        return 0.0
    return cosine_similarity(tf(tok_a), tf(tok_r))

#  Keyword coverage 

def keyword_coverage(answer: str, keywords: list[str]) -> dict:
    """Check what fraction of rubric keywords appear in the answer."""
    tok = set(normalise_tokens(preprocess(answer)))
    hits   = []
    misses = []
    for kw in keywords:
        kw_tok = stem(kw.lower().strip())
        if kw_tok in tok or any(kw_tok in t or t in kw_tok for t in tok):
            hits.append(kw)
        else:
            misses.append(kw)
    coverage = len(hits) / len(keywords) if keywords else 1.0
    return {"coverage": coverage, "hits": hits, "misses": misses}

#  BERT semantic similarity (optional, lazy-loaded) 

@lru_cache(maxsize=1)
def _load_bert():
    try:
        from transformers import pipeline
        return pipeline(
            "feature-extraction",
            model="distilbert-base-uncased",
            truncation=True,
        )
    except Exception:
        return None


def bert_similarity(answer: str, reference: str) -> float | None:
    """Compute cosine similarity of mean-pooled BERT embeddings."""
    model = _load_bert()
    if model is None:
        return None
    try:
        def embed(text):
            out = model(text[:512], return_tensors="pt")
            # mean pool over tokens
            arr = np.array(out[0])          # (seq_len, hidden)
            return arr.mean(axis=0)         # (hidden,)

        a, b = embed(answer), embed(reference)
        sim  = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
        return max(0.0, min(1.0, sim))
    except Exception:
        return None

#  Main grading function 

def grade(
    student_answer: str,
    rubric_answer:  str,
    keywords:       list[str],
    max_points:     float = 10.0,
    use_bert:       bool  = False,
) -> dict:
    """
    Grade a short-answer response.

    Returns:
        {
            score:           float (0–max_points),
            percentage:      float (0–100),
            letter_grade:    str,
            similarity:      float,
            keyword_coverage: dict,
            feedback:        list[str],
            breakdown:       dict,
        }
    """
    if not student_answer.strip():
        return _zero_result(max_points, "No answer provided.")

    # Similarity
    tfidf_sim = tfidf_similarity(student_answer, rubric_answer)
    bert_sim  = bert_similarity(student_answer, rubric_answer) if use_bert else None
    similarity = (0.6 * tfidf_sim + 0.4 * bert_sim) if bert_sim is not None else tfidf_sim

    # Keyword coverage
    kw_result  = keyword_coverage(student_answer, keywords)

    # Length penalty / bonus
    answer_len = len(student_answer.split())
    rubric_len = len(rubric_answer.split())
    length_ratio = min(answer_len / max(rubric_len, 1), 1.5)
    length_score = min(length_ratio, 1.0)  # cap at 1.0

    # Weighted score
    weights = {"similarity": 0.55, "keywords": 0.35, "length": 0.10}
    raw = (
        weights["similarity"] * similarity +
        weights["keywords"]   * kw_result["coverage"] +
        weights["length"]     * length_score
    )
    score = round(raw * max_points, 2)

    # Feedback
    feedback = _generate_feedback(similarity, kw_result, length_ratio)

    return {
        "score":            score,
        "max_points":       max_points,
        "percentage":       round(raw * 100, 1),
        "letter_grade":     _letter(raw * 100),
        "similarity":       round(similarity, 4),
        "keyword_coverage": kw_result,
        "feedback":         feedback,
        "breakdown": {
            "similarity_score":  round(similarity * weights["similarity"] * max_points, 2),
            "keyword_score":     round(kw_result["coverage"] * weights["keywords"] * max_points, 2),
            "length_score":      round(length_score * weights["length"] * max_points, 2),
        },
    }


def _letter(pct: float) -> str:
    if pct >= 90: return "A"
    if pct >= 80: return "B"
    if pct >= 70: return "C"
    if pct >= 60: return "D"
    return "F"


def _generate_feedback(similarity: float, kw: dict, length_ratio: float) -> list[str]:
    fb = []
    if similarity >= 0.75:
        fb.append(" Strong conceptual alignment with the model answer.")
    elif similarity >= 0.50:
        fb.append(" Partial alignment — some key concepts are present but the explanation could be deeper.")
    else:
        fb.append(" Low alignment with the expected answer. Review the core concepts.")

    if kw["hits"]:
        fb.append(f" Key terms covered: {', '.join(kw['hits'][:5])}.")
    if kw["misses"]:
        fb.append(f" Missing key terms: {', '.join(kw['misses'][:5])}.")

    if length_ratio < 0.4:
        fb.append(" Answer is very brief — consider expanding your explanation.")
    elif length_ratio > 1.4:
        fb.append(" Answer is longer than expected — ensure you are staying on topic.")
    else:
        fb.append(" Answer length is appropriate.")

    return fb


def _zero_result(max_points, reason):
    return {
        "score": 0, "max_points": max_points, "percentage": 0,
        "letter_grade": "F", "similarity": 0,
        "keyword_coverage": {"coverage": 0, "hits": [], "misses": []},
        "feedback": [f" {reason}"], "breakdown": {},
    }
