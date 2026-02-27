import pandas as pd
from src.config import (
    EXCEL_PATH, SHEET_NAME,
    FUND_TOTAL, PORTFOLIO_VALUE,
    PORTFOLIO_COLS, TARGET_ASSETS
)


def _to_float(value, field_name):
    """Excel hücresini float'a çevirir. Türkçe format (1.234,56) desteklenir."""
    if pd.isna(value):
        raise ValueError(f"Missing numeric value for {field_name}.")
    if isinstance(value, str):
        value = value.replace(".", "").replace(",", ".").strip()
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric value for {field_name}: {value!r}") from exc


def extract():
    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME, header=None)

    fund_summary = {
        "fund_total": _to_float(
            df.iloc[FUND_TOTAL["row"], FUND_TOTAL["col"]], "fund_total"
        ),
        "portfolio_value": _to_float(
            df.iloc[PORTFOLIO_VALUE["row"], PORTFOLIO_VALUE["col"]], "portfolio_value"
        ),
    }

    
    assets = {}
    for i in range(len(df)):
        name = df.iloc[i, PORTFOLIO_COLS["asset_name"]]
        normalized_name = str(name).strip().upper() if not pd.isna(name) else None
        if normalized_name in TARGET_ASSETS:
            qty = _to_float(df.iloc[i, PORTFOLIO_COLS["qty"]], f"{normalized_name}.qty")
            price = _to_float(
                df.iloc[i, PORTFOLIO_COLS["current_price"]],
                f"{normalized_name}.current_price",
            )
            if normalized_name in assets:
                assets[normalized_name]["qty"] += qty
                assets[normalized_name]["current_value"] += qty * price
            else:
                assets[normalized_name] = {
                    "qty": qty,
                    "current_value": qty * price,
                }

    for asset in TARGET_ASSETS:
        if asset not in assets:
            raise ValueError(f"Asset {asset} not found in Excel sheet.")
        qty = assets[asset]["qty"]
        if qty <= 0:
            raise ValueError(f"Asset {asset} has non-positive quantity: {qty}.")
        assets[asset]["current_price"] = assets[asset]["current_value"] / qty

    return {"fund_summary": fund_summary, "assets": assets}