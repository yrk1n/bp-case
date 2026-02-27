# Portföy Rebalancing Aracı

INFINA fon günlük raporuna dayanarak GLDTR, ZGOLD ve AU995 için gerekli alım/satım tutarlarını hesaplar.



## Kurulum

Bilgisayarınızda Python 3.8 veya üzeri yüklü olmalıdır. 


**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows**
```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Hızlı Başlangıç

Proje zip olarak geldiyse kurulumdan hemen sonra çalıştırabilirsin:

**Linux / macOS**
```bash
source .venv/bin/activate
python3 main.py
```

**Windows**
```cmd
.venv\Scripts\activate
python main.py
```

Senaryo girdilerini değiştirmek için `src/config.py` dosyasını düzenleyin, ardından tekrar çalıştırın.

---

## Kullanım

1. Excel dosyasını `data/raw/` klasörüne koyun
2. `src/config.py` içinde dosya adını güncelle:
   ```python
   EXCEL_PATH = BASE_DIR / "data" / "raw" / "DOSYA_ADINIZ.xls"
   ```
3. Senaryo girdilerini `src/config.py` içinde ayarlayın:
   ```python
   CASH_FLOW = 10_000_000.0  # pozitif = para girişi, negatif = para çıkışı

   NEW_PRICES = {
       "GLDTR": 495.0,
       "ZGOLD": 650.0,
       "AU995": 5_800_000.0,
   }

   TARGET_RATIOS = {
       "GLDTR": 0.20,  # fon toplam değerinin %20'si
       "ZGOLD": 0.20,  # fon toplam değerinin %20'si
       "AU995": 0.52,  # fon toplam değerinin %52'si
   }
   ```
4. Sanal ortamı aktive et ve çalıştırın:

   **Linux / macOS**
   ```bash
   source .venv/bin/activate
   python3 main.py
   ```

   **Windows**
   ```cmd
   .venv\Scripts\activate
   python main.py
   ```

   > Programı çalıştırmadan önce sanal ortamın aktif olduğundan emin olun. Terminal satırının başında `(.venv)` görünmelidir.

## Girdiler

| Girdi | Açıklama |
|-------|----------|
| `CASH_FLOW` | Fona giren veya çıkan para miktarı (TL) |
| `NEW_PRICES` | 3 varlık için yeni birim fiyatlar |
| `TARGET_RATIOS` | Fon toplam değerine göre hedef oran (örn. 0.20 = %20) |

## Nasıl Çalışır

1. **Extractor** — Excel dosyasını okur, fon toplam değerini ve varlık miktarlarını/fiyatlarını çeker
2. **Finance Engine** — hesaplamaları yapar:
   - `other_assets` = fon toplam değeri − 3 varlığın mevcut değeri (PPK, KATILIM, nakit, borçlar — sabit kalır)
   - `new_fund_value` = (3 varlık yeni fiyatlarla) + diğer varlıklar + nakit akışı
   - `target_value` = yeni fon değeri × hedef oran (her varlık için)
   - `trade` = hedef değer − yeni varlık değeri → pozitif = AL, negatif = SAT

## Varsayımlar

- PPK, KATILIM HESABI, operasyonel nakit, alacaklar ve borçlar işlem görmez — `other_assets` içinde sabit kalır
- `CASH_FLOW` fona dışarıdan giren yeni paradır, mevcut nakit pozisyonuyla karıştırılmamalıdır
- Hedef oranlar şu şekilde tanımlanır: varlık değeri / fon toplam değeri
- Excel dosyası standart sütun düzenine sahip bir INFINA Fon Günlük Raporu olmalıdır
