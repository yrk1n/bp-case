from src.config import CASH_FLOW, EPSILON, NEW_PRICES, TARGET_ASSETS, TARGET_RATIOS
from src.extractor import extract


def _validate_inputs(assets, new_prices, target_ratios):
    missing_price_assets = [a for a in TARGET_ASSETS if a not in new_prices]
    if missing_price_assets:
        raise ValueError(f"Missing new prices for: {missing_price_assets}")

    missing_ratio_assets = [a for a in TARGET_ASSETS if a not in target_ratios]
    if missing_ratio_assets:
        raise ValueError(f"Missing target ratios for: {missing_ratio_assets}")

    for asset in TARGET_ASSETS:
        if asset not in assets:
            raise ValueError(f"Missing extracted asset: {asset}")

        price = float(new_prices[asset])
        if price <= 0:
            raise ValueError(
                f"Invalid new price for {asset}: {price}. "
                "Set positive values in config.NEW_PRICES."
            )

        ratio = float(target_ratios[asset])
        if ratio < 0 or ratio > 1:
            raise ValueError(
                f"Invalid target ratio for {asset}: {ratio}. Must be in [0, 1]."
            )

    total_ratio = sum(float(target_ratios[a]) for a in TARGET_ASSETS)
    if total_ratio > 1 + EPSILON:
        raise ValueError(
            f"Sum of target ratios exceeds 1.0: {total_ratio:.6f}. "
            "Ratios are defined as asset value / total fund value."
        )


def calculate_rebalance(extracted, cash_flow, new_prices, target_ratios):
    assets = extracted["assets"]
    fund_total = float(extracted["fund_summary"]["fund_total"])
    full_portfolio_value = float(extracted["fund_summary"]["portfolio_value"])

    _validate_inputs(assets, new_prices, target_ratios)

    # 3 hedef varlığın eski fiyatlarla mevcut değeri
    current_3_assets_value = sum(
        float(assets[a]["qty"]) * float(assets[a]["current_price"]) for a in TARGET_ASSETS
    )
    
    other_assets = fund_total - current_3_assets_value

    # 3 varlığı yeni fiyatlarla yeniden değerle
    new_values = {
        a: float(assets[a]["qty"]) * float(new_prices[a])
        for a in TARGET_ASSETS
    }
    new_3_assets_value = sum(new_values.values())

    new_total_fund_value = new_3_assets_value + other_assets + float(cash_flow)

    target_values = {
        a: new_total_fund_value * float(target_ratios[a])
        for a in TARGET_ASSETS
    }

    trades = {a: target_values[a] - new_values[a] for a in TARGET_ASSETS}
    trade_units = {a: trades[a] / float(new_prices[a]) for a in TARGET_ASSETS}
    old_values = {a: float(assets[a]["current_value"]) for a in TARGET_ASSETS}

    return {
        "fund_total": fund_total,
        "full_portfolio_value": full_portfolio_value,
        "current_3_assets_value": current_3_assets_value,
        "other_assets": other_assets,
        "cash_flow": float(cash_flow),
        "new_3_assets_value": new_3_assets_value,
        "new_total_fund_value": new_total_fund_value,
        "old_values": old_values,
        "new_values": new_values,
        "target_values": target_values,
        "trades": trades,
        "trade_units": trade_units,
    }


def _trade_action(amount):
    if amount > EPSILON:
        return "AL"
    if amount < -EPSILON:
        return "SAT"
    return "BEKLE"


def print_report(result):
    print("=== MEVCUT DURUM ===")
    print(f"Fon Toplam Değeri                        : {result['fund_total']:>20,.2f} TL")
    print(f"Fon Portföy Değeri (tüm varlıklar)       : {result['full_portfolio_value']:>20,.2f} TL")
    print(f"3 Hedef Varlık Değeri (GLDTR+ZGOLD+AU995): {result['current_3_assets_value']:>20,.2f} TL")
    print(f"Diğer Varlıklar (PPK+KATILIM+nakit+borç) : {result['other_assets']:>20,.2f} TL")
    print()
    print("=== YENİDEN DENGELEME SONRASI ===")
    print(f"Nakit Akışı                              : {result['cash_flow']:>20,.2f} TL")
    print(f"3 Varlığın Yeni Fiyatlarla Değeri        : {result['new_3_assets_value']:>20,.2f} TL")
    print(f"Diğer Varlıklar (değişmedi)              : {result['other_assets']:>20,.2f} TL")
    print(f"Yeni Fon Toplam Değeri                   : {result['new_total_fund_value']:>20,.2f} TL")
    print()
    print("=== İŞLEMLER ===")
    print("Varlık  Mevcut Değer   Yeni Değer     Hedef Değer    İşlem (TL)      İşlem (Adet)    Karar")
    print("------  ------------   ------------   ------------   ------------    -------------   -----")

    for asset in TARGET_ASSETS:
        trade_tl = result["trades"][asset]
        trade_units = result["trade_units"][asset]
        print(
            f"{asset:<6}  "
            f"{result['old_values'][asset]:>12,.2f}   "
            f"{result['new_values'][asset]:>12,.2f}   "
            f"{result['target_values'][asset]:>12,.2f}   "
            f"{trade_tl:>12,.2f}    "
            f"{trade_units:>13,.6f}   "
            f"{_trade_action(trade_tl)}"
        )

    print()
    print("=== ÖZET ===")
    for asset in TARGET_ASSETS:
        trade_tl = result["trades"][asset]
        action = _trade_action(trade_tl)
        print(f"{asset}: {abs(trade_tl):,.2f} TL {action}")


def run():
    extracted = extract()
    result = calculate_rebalance(
        extracted=extracted,
        cash_flow=CASH_FLOW,
        new_prices=NEW_PRICES,
        target_ratios=TARGET_RATIOS,
    )
    print_report(result)
    return result


if __name__ == "__main__":
    run()
