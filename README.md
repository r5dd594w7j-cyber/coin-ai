# Crypto Analysis Bot

Profesyonel düzeyde, tamamen otomatik, yapay zekâ destekli kripto para teknik analiz botu. Bu bot gerçek zamanlı olarak veri toplar, gelişmiş teknik göstergeler hesaplar, formasyonları tanır, yapay zekâ ile kısa vadeli tahmin üretir, otomatik sinyaller ve uyarılar gönderir, duyarlılık analizi yapar ve raporlar oluşturur.

## Özellikler

- **Gerçek zamanlı veri toplama**: Binance gibi borsalardan CCXT aracılığıyla OHLCV verisi çeker, kullanıcı tanımlı zaman dilimlerini destekler.
- **İleri teknik analiz**: RSI, MACD, EMA/SMA (20/50/100/200), Bollinger Bands, Fibonacci seviyeleri, Stochastic RSI, VWAP, ADX, ATR ve daha fazlası.
- **Formasyon tanıma**: Üçgen, flama, çift tepe/dip, çanak-kulp, OBO gibi klasik formasyonları otomatik tespit eder ve hedef seviyeler üretir.
- **AI tahmin motoru**: Prophet ve Random Forest tabanlı karma modelle kısa vadeli fiyat tahminleri ve olası fiyat aralıkları sunar.
- **Otomatik sinyal üretimi**: Göstergeleri birleştirerek AL/SAT/BEKLE sinyalleri oluşturur, risk/ödül ve stop-loss/take-profit seviyeleri hesaplar.
- **Canlı alarm sistemi**: Fiyat %5 hareketi, RSI aşırı bölgeye girişleri ve EMA kesişimlerinde Telegram/Discord/e-posta ile bildirim gönderir.
- **Duyarlılık analizi**: Sosyal medya ve haber kaynaklarını değerlendirip pozitif/nötr/negatif dağılım raporlar.
- **Raporlama ve görselleştirme**: Tüm analiz çıktısını HTML/PDF raporuna dönüştürür, grafik üzerinde göstergeler ve sinyalleri işaretler.
- **Pump & Dump algılama**: Ani fiyat/hacim sıçramalarını belirler, manipülasyon olasılığı sunar.
- **Performans ölçümü**: Sinyal geçmişini kaydeder, başarı oranı ve ortalama kazanç istatistikleri üretir.
- **Arayüzler**: Typer tabanlı CLI ve FastAPI servisi ile entegrasyon kolaylığı sağlar.

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Gerekli ortam değişkenlerini `.env` dosyasında tanımlayın:

```
BINANCE__API_KEY=...
BINANCE__API_SECRET=...
NOTIFICATIONS__TELEGRAM_TOKEN=...
NOTIFICATIONS__TELEGRAM_CHAT_ID=...
```

## Kullanım

### Komut satırı

```bash
python -m crypto_bot.interface.cli run --symbol BTC/USDT --timeframe 1h
```

Tek seferlik analiz:

```bash
python -m crypto_bot.interface.cli analyze BTC/USDT --timeframe 4h
```

### API Servisi

```bash
uvicorn crypto_bot.interface.api:app --reload
```

`GET /analyze?symbol=BTC/USDT&timeframe=4h` ile analiz sonucuna ulaşabilirsiniz.

## Mimari

- `config`: Pydantic tabanlı yapılandırma yönetimi.
- `data`: CCXT veri sağlayıcısı ve yeniden bağlanma politikaları.
- `analysis`: Göstergeler, destek/direnç, formasyon ve pump/dump tespit modülleri.
- `forecasting`: Prophet/RandomForest karma tahmin motoru.
- `signals`: Sinyal üretimi ve risk yönetimi araçları.
- `sentiment`: VADER tabanlı duyarlılık analizi.
- `alerts`: Telegram/Discord/e-posta bildirimcileri.
- `reporting`: Plotly + Jinja2 ile HTML/PDF raporları.
- `storage`: SQLAlchemy ile sinyal geçmişi ve performans takibi.
- `interface`: CLI ve FastAPI katmanları.

## Notlar

- Bazı özellikler üçüncü parti hizmetlere erişim gerektirir (haber API'ları, sosyal medya vb.).
- PDF üretimi için sistemde `weasyprint` bağımlılıkları (cairo, pango) kurulu olmalıdır.
- Prophet ve ileri seviye modeller ilk çalıştırmada derleme süresi gerektirebilir.