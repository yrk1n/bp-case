from pathlib import Path
from openpyxl.utils import column_index_from_string


BASE_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = BASE_DIR / "data" / "raw" / "123_ZON.xls"
SHEET_NAME = "Fon Günlük Raporu"
DATA_PROCESSED = BASE_DIR / "data" / "processed"

def col(col_letter):
    return column_index_from_string(col_letter) - 1

def cell(row_excel, col_letter):
    return {"row": row_excel - 1, "col": col(col_letter)}

FUND_TOTAL = cell(6, "AC") # Fon Toplam Degeri
PORTFOLIO_VALUE = cell(7, "F") # Portföy Degeri


# Portföy detay tablosundaki sütun konumları 
PORTFOLIO_COLS = {
    "asset_name": col("B"),
    "qty": col("O"),
    "current_price": col("AA")
}

TARGET_ASSETS = ["GLDTR", "ZGOLD", "AU995"]

# Rebalance için hedefler ve degerler
CASH_FLOW = 10_000_000.0  # orn 10M TL giris 


NEW_PRICES = {
    "GLDTR": 495.0,
    "ZGOLD": 650.0,
    "AU995": 5_800_000.0,
}

# Oranlar fon toplam degerine göre hesaplanir (orn 0.20 = 20%)	
TARGET_RATIOS = {
    "GLDTR": 0.20,
    "ZGOLD": 0.20,
    "AU995": 0.52,
}

EPSILON = 1e-9
