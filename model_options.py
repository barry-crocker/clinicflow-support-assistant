"""Curated support-response shortlist; official sources checked November 12, 2026."""
CHECKED_ON = "2026-11-12"
PRICING_URL = "https://developers.openai.com/api/docs/pricing"
DEFAULT_MODEL = "gpt-6.1-terra"
MODEL_OPTIONS = {
    "gpt-6.1-terra": {
        "name": "GPT-6.1 Terra", "label": "GPT-6.1 Terra — Balanced · Recommended",
        "description": "My starting recommendation for natural support replies at a moderate cost.",
        "input_per_million_usd": 1.00, "cached_input_per_million_usd": 0.05, "output_per_million_usd": 5.00,
        "source": "https://developers.openai.com/api/docs/models/gpt-6.1-terra",
    },
    "gpt-6-luna": {
        "name": "GPT-6 Luna", "label": "GPT-6 Luna — Budget · Lowest cost",
        "description": "A low-cost option for straightforward, high-volume support questions.",
        "input_per_million_usd": 0.10, "cached_input_per_million_usd": 0.01, "output_per_million_usd": 0.50,
        "source": "https://developers.openai.com/api/docs/models/gpt-6-luna",
    },
    "gpt-6.1-sol": {
        "name": "GPT-6.1 Sol", "label": "GPT-6.1 Sol — Advanced · Complex questions",
        "description": "The stronger reasoning option in this shortlist, at a higher cost.",
        "input_per_million_usd": 2.00, "cached_input_per_million_usd": 0.10, "output_per_million_usd": 10.00,
        "source": "https://developers.openai.com/api/docs/models/gpt-6.1-sol",
    },
}


def initial_model(configured=None):
    return configured if configured in MODEL_OPTIONS else DEFAULT_MODEL
