import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from costs import estimate_reply_cost, cost_caption


class CostTests(unittest.TestCase):
    def response(self, **extra):
        return dict(model="gpt-6.1-terra", api_calls=1, input_tokens=1000, output_tokens=200,
                    cached_input_tokens=0, **extra)

    def test_reported_usage(self):
        estimate = estimate_reply_cost(self.response())
        self.assertAlmostEqual(estimate["usd"], .002)
        self.assertEqual(estimate["status"], "estimated")

    def test_cached_input_discount(self):
        response = self.response(); response["cached_input_tokens"] = 800
        self.assertAlmostEqual(estimate_reply_cost(response)["usd"], .00124)

    def test_missing_cache_counts_are_labeled(self):
        response = self.response(); response.pop("cached_input_tokens")
        estimate = estimate_reply_cost(response)
        self.assertEqual(estimate["status"], "upper_bound")
        self.assertIn("up to", cost_caption(estimate))

    def test_reasoning_tokens_not_charged_twice(self):
        self.assertEqual(estimate_reply_cost(self.response())["usd"],
                         estimate_reply_cost(self.response(reasoning_tokens=150))["usd"])

    def test_zero_only_when_no_call(self):
        self.assertEqual(estimate_reply_cost(dict(api_calls=0))["usd"], 0)
        self.assertIsNone(estimate_reply_cost(dict(api_calls=0, model_error="model_request_failed"))["usd"])

    def test_unavailable_usage_or_model(self):
        for update in [{"input_tokens": None}, {"output_tokens": None}, {"model": "unpriced"},
                       {"cached_input_tokens": 1200}, {"input_tokens": -1}, {"service_tier": "priority"}]:
            response = self.response(); response.update(update)
            self.assertIsNone(estimate_reply_cost(response)["usd"])

    def test_all_dropdown_models(self):
        for model, expected in [("gpt-6-luna", .0002), ("gpt-6.1-terra", .002), ("gpt-6.1-sol", .004)]:
            response = self.response(); response["model"] = model
            self.assertAlmostEqual(estimate_reply_cost(response)["usd"], expected)

    def test_long_context_rates(self):
        response = self.response(); response["input_tokens"] = 300000
        self.assertAlmostEqual(estimate_reply_cost(response)["usd"], .6015)


if __name__ == "__main__":
    unittest.main()
