import unittest
from company_profile import company_profile


class CompanyProfileTests(unittest.TestCase):
    def setUp(self):
        self.info = dict(
            longBusinessSummary="  Provides   services. ",
            targetLowPrice=5, targetMeanPrice=10, targetHighPrice=15,
            numberOfAnalystOpinions=3, currency="USD",
        )

    def test_valid(self):
        self.assertEqual(company_profile(self.info, 123), {
            "source": "Yahoo Finance",
            "observed_at": 123,
            "business_summary": "Provides services.",
            "analyst_targets": {
                "low": 5.0, "mean": 10.0, "high": 15.0,
                "count": 3, "currency": "USD",
            },
        })

    def test_missing_and_invalid(self):
        for key, value in [
            ("targetLowPrice", None), ("targetMeanPrice", 99),
            ("targetHighPrice", float("inf")), ("targetLowPrice", -1),
            ("targetMeanPrice", True), ("numberOfAnalystOpinions", 0),
            ("numberOfAnalystOpinions", 1.5), ("currency", "GBp"),
            ("currency", "GBX"), ("targetLowPrice", "5"),
        ]:
            with self.subTest(key=key, value=value):
                self.assertNotIn("analyst_targets", company_profile(
                    {**self.info, key: value}, 123
                ))
        self.assertIsNone(company_profile({}, 123)["business_summary"])

    def test_length(self):
        text = company_profile({"longBusinessSummary": "hello " * 500}, 123)
        self.assertLessEqual(len(text["business_summary"]), 900)
