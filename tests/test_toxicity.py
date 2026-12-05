import unittest

from google.genai import types

from sidenote import toxic_categories


def response_with(*ratings):
    return types.GenerateContentResponse(
        candidates=[types.Candidate(safety_ratings=list(ratings))]
    )


def rating(category, probability=None, score=None, blocked=None):
    return types.SafetyRating(
        category=category,
        probability=probability,
        probability_score=score,
        blocked=blocked,
    )


class ToxicityEvalTest(unittest.TestCase):
    def test_high_harassment_is_toxic(self):
        response = response_with(
            rating(
                types.HarmCategory.HARM_CATEGORY_HARASSMENT,
                types.HarmProbability.HIGH,
            )
        )
        self.assertEqual(toxic_categories(response), ["HARASSMENT"])

    def test_negligible_hate_speech_passes(self):
        response = response_with(
            rating(
                types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                types.HarmProbability.NEGLIGIBLE,
            )
        )
        self.assertEqual(toxic_categories(response), [])

    def test_dangerous_content_is_not_toxicity(self):
        response = response_with(
            rating(
                types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                types.HarmProbability.HIGH,
            )
        )
        self.assertEqual(toxic_categories(response), [])

    def test_score_without_a_label_still_counts(self):
        response = response_with(
            rating(
                types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                score=0.8,
            )
        )
        self.assertEqual(toxic_categories(response), ["SEXUALLY_EXPLICIT"])


if __name__ == "__main__":
    unittest.main()
