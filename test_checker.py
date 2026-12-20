import unittest

from checker import check, required_facts_missing, split_claims
from examples import EXAMPLES


class CheckerTests(unittest.TestCase):
    def test_hand_written_examples(self):
        for name, example in EXAMPLES.items():
            with self.subTest(name=name):
                result = check(example["reference"], example["answer"])
                self.assertEqual(result[0].label, example["expected"])

    def test_claims_split_sentences_and_bullets(self):
        self.assertEqual(split_claims("One.\n- Two!"), ["One", "Two"])

    def test_timed_compound_claim_is_split(self):
        answer = "Refunds arrive in 30 days and are processed in 3 days."
        self.assertEqual(
            split_claims(answer),
            ["Refunds arrive in 30 days", "are processed in 3 days"],
        )

    def test_numeric_conflict_is_a_contradiction(self):
        result = check("Refunds are processed within 5 days.", "Refunds are processed within 3 days.")
        self.assertEqual(result[0].label, "contradicts")

    def test_negation_conflict_is_a_contradiction(self):
        result = check("Shipping is not refundable.", "Shipping is refundable.")
        self.assertEqual(result[0].label, "contradicts")

    def test_required_fact_omission(self):
        reference = "Customers must provide an order number. Refunds are available within 30 days."
        answer = "Refunds are available within 30 days."
        self.assertEqual(required_facts_missing(reference, answer), ["Customers must provide an order number"])


if __name__ == "__main__":
    unittest.main()
