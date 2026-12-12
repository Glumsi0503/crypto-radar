"""Experimental macro features, not validated predictors or trade signals."""
import math

MARKETS = ("gold", "brent", "wti", "dollar", "nasdaq", "vix", "yield10y", "btc", "eth")

def features(observations, decision_ms):
    """Each record must supply observed_ms, available_ms, source and change_pct.
    Never substitute retrieval time for historical publication availability.
    Changes must use a consistent documented horizon per series.
    """
    result = {}
    for market in MARKETS:
        eligible = []
        for row in observations.get(market, []):
            try:
                observed = int(row["observed_ms"])
                available = int(row["available_ms"])
                change = float(row["change_pct"])
                if (row["source"] and 0 < observed <= available <= decision_ms
                    and math.isfinite(change)):
                    eligible.append((observed, available, change, row["source"]))
            except (KeyError, ValueError, TypeError, OverflowError):
                continue
        if not eligible:
            result[market] = {"status": "MISSING"}
            continue
        observed, available, change, source = max(eligible)
        age = decision_ms - observed
        result[market] = {"status": "FRESH_RESEARCH" if age <= 2400000 else "HISTORICAL_RESEARCH_ONLY",
                          "change_pct": change, "observed_ms": observed,
                          "available_ms": available, "age_ms": age, "source": source}
    return result

def hypotheses():
    return {"research_only": True, "automatic_promotion": False,
            "tests": ["relative strength plus volume before breakout",
                      "reversal after selloff with recovering BTC and ETH",
                      "incremental predictive value of gold, oil, dollar, Nasdaq, VIX and yields"],
            "horizons_hours": [1, 4, 12, 24, 72],
            "execution_delays_minutes": [15, 60, 120],
            "roundtrip_cost_scenarios_pct": [0.7, 1.0, 1.5],
            "control": "same timestamp, liquidity and market regime; coin-only baseline",
            "policy": "No macro direction assumed; fit only on training, validate chronologically, preserve holdout."}
