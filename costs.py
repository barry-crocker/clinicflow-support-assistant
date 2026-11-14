"""Standard text-token estimates; never substitute missing usage with zero."""
from model_options import CHECKED_ON, MODEL_OPTIONS, PRICING_URL


def estimate_reply_cost(response):
    details = dict(usd=None, status="unavailable", pricing_checked=CHECKED_ON, pricing_source=PRICING_URL,
                   basis="Standard text-token rates; excludes taxes, hosting, cache-write fees and regional uplifts.")
    if response.get("model_error"):
        return dict(details, reason="The model request failed; billable usage was not reported.")
    if response.get("api_calls", 0) == 0:
        return dict(details, usd=0.0, status="no_model_call", reason="No model call was made for this reply.")
    model = MODEL_OPTIONS.get(response.get("model"))
    if not model:
        return dict(details, reason="No verified rate is configured for this model.")
    tier = response.get("service_tier")
    if tier not in (None, "default", "standard", "auto"):
        return dict(details, reason="This service tier is not covered by the Standard-rate estimate.")
    inputs, outputs = response.get("input_tokens"), response.get("output_tokens")
    valid = lambda x: type(x) is int and x >= 0
    if not valid(inputs) or not valid(outputs):
        return dict(details, reason="The model did not report complete token usage.")
    cached = response.get("cached_input_tokens")
    upper_bound = cached is None
    if upper_bound:
        cached = 0
    if not valid(cached) or cached > inputs:
        return dict(details, reason="The cached-token breakdown is invalid.")
    input_multiplier, output_multiplier = (2, 1.5) if inputs > 272_000 else (1, 1)
    input_rate = model["input_per_million_usd"] * input_multiplier
    cache_rate = model["cached_input_per_million_usd"] * input_multiplier
    output_rate = model["output_per_million_usd"] * output_multiplier
    # output_tokens already includes any reasoning tokens; charge it once.
    usd = ((inputs - cached) * input_rate + cached * cache_rate + outputs * output_rate) / 1_000_000
    return dict(details, usd=round(usd, 10), status="upper_bound" if upper_bound else "estimated",
                reason="Cache usage unavailable; all input priced as uncached." if upper_bound else "Based on reported input, cached input and total output usage.",
                rates_per_million=dict(input=input_rate, cached_input=cache_rate, output=output_rate),
                long_context=inputs > 272_000)


def cost_caption(estimate):
    if estimate["status"] == "no_model_call":
        return "Model cost: $0.000000 USD · no model call"
    if estimate["usd"] is None:
        return "Estimated model cost: unavailable"
    prefix = "up to " if estimate["status"] == "upper_bound" else ""
    return f'Estimated model cost: {prefix}${estimate["usd"]:.6f} USD'
