from src.finance_engine import calculate_rebalance


def test_rebalance_math():
    extracted = {
        "fund_summary": {
            "fund_total": 1_000_000.0,
            "portfolio_value": 900_000.0,
        },
        "assets": {
            "GLDTR": {"qty": 100, "current_price": 500.0, "current_value": 50_000.0},
            "ZGOLD": {"qty": 200, "current_price": 300.0, "current_value": 60_000.0},
            "AU995": {"qty": 10, "current_price": 5000.0, "current_value": 50_000.0},
        },
    }

    result = calculate_rebalance(
        extracted=extracted,
        cash_flow=50_000,
        new_prices={"GLDTR": 400.0, "ZGOLD": 250.0, "AU995": 4500.0},
        target_ratios={"GLDTR": 0.20, "ZGOLD": 0.15, "AU995": 0.50},
    )

    assert result["new_total_fund_value"] == 1_025_000.0
    assert result["target_values"]["GLDTR"] == 1_025_000 * 0.20
    assert result["target_values"]["ZGOLD"] == 1_025_000 * 0.15
    assert result["target_values"]["AU995"] == 1_025_000 * 0.50
    assert result["trades"]["GLDTR"] == (1_025_000 * 0.20) - 40_000
    assert result["trades"]["ZGOLD"] == (1_025_000 * 0.15) - 50_000
    assert result["trades"]["AU995"] == (1_025_000 * 0.50) - 45_000
