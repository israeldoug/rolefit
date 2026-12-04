import os
import sys
import unittest

# Make rolefit/ importable when running from repo root or tests/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from matcher import (  # noqa: E402
    band_for_score,
    compute_match,
    count_words,
    extract_skills,
    validate_file_size,
    validate_word_count,
)
from sample_data import SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT  # noqa: E402


class TestSkillExtraction(unittest.TestCase):
    def test_finds_obvious_skills(self):
        text = "I build apps with JavaScript and React, using HTML and CSS. I also use Microsoft Excel daily."
        skills = extract_skills(text)
        for expected in ["JavaScript", "React", "HTML", "CSS", "Microsoft Excel"]:
            self.assertIn(expected, skills, f"missing {expected}, got {skills}")

    def test_empty_text(self):
        self.assertEqual(extract_skills(""), set())
        self.assertEqual(extract_skills("hello world"), set())

    def test_multiword_skill(self):
        text = "Experience with IT support and troubleshooting for customers."
        skills = extract_skills(text)
        self.assertIn("IT Support", skills)
        self.assertIn("Troubleshooting", skills)


class TestValidation(unittest.TestCase):
    def test_word_count(self):
        self.assertEqual(count_words("hello world test"), 3)
        self.assertEqual(count_words(""), 0)

    def test_short_text_error(self):
        err = validate_word_count("too short", minimum=100)
        self.assertIsNotNone(err)
        self.assertIn("100", err or "")

    def test_long_text_ok(self):
        err = validate_word_count(SAMPLE_CV_TEXT, minimum=100)
        self.assertIsNone(err)

    def test_file_size(self):
        self.assertIsNone(validate_file_size(1024))
        self.assertIsNotNone(validate_file_size(6 * 1024 * 1024))


class TestScoring(unittest.TestCase):
    def test_sample_scores_strong(self):
        r = compute_match(SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT)
        # Calibration should put the decent sample in 55-85, and specifically >60
        self.assertGreater(r["score"], 60, f"sample score was {r['score']}: {r}")
        self.assertLessEqual(r["score"], 100)
        self.assertGreater(r["matched_count"], 5, f"matched: {r['matched_skills']}")
        self.assertIn("JavaScript", r["matched_skills"])
        self.assertIn("React", r["matched_skills"])

    def test_band_labels(self):
        self.assertEqual(band_for_score(85), "Strong match")
        self.assertEqual(band_for_score(70), "Strong match")
        self.assertEqual(band_for_score(55), "Good potential")
        self.assertEqual(band_for_score(40), "Good potential")
        self.assertEqual(band_for_score(20), "Early match")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            compute_match("", SAMPLE_JOB_TEXT)
        with self.assertRaises(ValueError):
            compute_match(SAMPLE_CV_TEXT, "")

    def test_identical_text_scores_high(self):
        text = SAMPLE_CV_TEXT
        r = compute_match(text, text)
        # Identical texts: raw cosine 1.0, skill overlap 1.0 -> should be near 100
        self.assertGreater(r["score"], 85, f"identical score was {r['score']}")

    def test_unrelated_scores_lower(self):
        cv = "I cook jollof rice and play football. " * 30
        job = SAMPLE_JOB_TEXT
        r = compute_match(cv, job)
        self.assertLess(r["score"], 60, f"unrelated score was {r['score']}")

    def test_pdf_extraction_missing_dep_graceful(self):
        from matcher import extract_text_from_pdf_bytes
        # Invalid PDF bytes should raise (RuntimeError if dep missing, else FileDataError) - not return silently
        with self.assertRaises(Exception):
            extract_text_from_pdf_bytes(b"%PDF-1.4 fake")


if __name__ == "__main__":
    unittest.main()
