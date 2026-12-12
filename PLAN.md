# BFB SÜNİ İNTELLEKT TİCARƏT BOTU — YENİLƏNMİŞ YEKUN LAYİHƏ PLANI

## 1. LAYİHƏNİN MƏQSƏDİ VƏ İŞ PRİNSİPİ
Bakı Fond Birjasında (BFB) və müvafiq bazar kanallarında fasiləsiz, **tam avtonom** işləyən, bazarı real vaxtda skan edən, qiymət dinamikası və rəsmi xəbərlərə əsasən gələcək qrafik ssenarilərini simulyasiya edərək ən uyğun anda alış-satış qərarı verən süni intellekt treyder sistemi yaratmaq.

Layihə iki əsas hissədən ibarətdir:
1. **BFB AI Trading Engine (Python / FastAPI / Termux):** Bazarı fasiləsiz izləyən, ssenariləri simulyasiya edən, avtomatik ticarət edən və gündəlik hesabatlar hazırlayan əsas mühərrik.
2. **BFB AI Mobile (Flutter / Android APK):** Botun fəaliyyətini canlı göstərən, risk faizini dəyişməyə və sistemi idarə etməyə imkan verən Android tətbiqi.

> **Qızıl Qayda:** Heç bir mərhələ test edilmədən növbəti mərhələyə keçilməyəcək. Kapitalın qorunması (5% dinamik drawdown) bütün alqoritmlərdən üstündür.

---

## 2. ƏSAS TEXNİKİ PARAMETRLƏR
* **Layihənin adı:** BFB SÜNİ İNTELLEKT TİCARƏT BOTU (`BFB_AI_TRADING_BOT`)
* **Əsas bazar:** Bakı Fond Birjası (BFB)
* **Mühərrik / Backend:** Python 3, FastAPI, WebSocket, SQLite
* **İşləmə mühiti:** Windows (inkişaf/test) və Android Termux (24/7 işləmə)
* **Mobil tətbiq:** Flutter / Dart (Android APK)
* **İlkin virtual kapital:** 1 000 AZN
* **Bir səhmə maksimum ilkin yatırım:** 100 AZN (kapitalın 10%-i)
* **İlkin maksimum drawdown:** 5% (Dinamik — maksimum əldə edilmiş kapitala görə hesablanır)
* **Leverage / Kredit:** 0 (İstifadə edilməyəcək)
* **Demo sınaq müddəti:** 48 saat fasiləsiz (`Demo Loop`)
* **İdarəetmə və hesabat dili:** Azərbaycan dili

---

## 3. YENİ ƏLAVƏ OLUNMUŞ ƏSAS MODULLAR (CORE UPDATES)

### 3.1. Real Market Data (`data/real_market_data.py` & `data/news_collector.py`)
* **Canlı Bazar Axını:** BFB-nin rəsmi bülletenləri, əqd nəticələri, alış-satış sifariş kitabçası (bid/ask), ticarət həcmi və tarixi qiymət bazası avtomatik çəkiləcək.
* **Xəbər və Hesabat İnteqrasiyası:** Şirkətlərin maliyyə hesabatları, dividend elanları və rəsmi bazar xəbərləri real vaxtda toplanacaq.
* **Məlumat Təhlükəsizliyi (Data Validator):** Köhnəlmiş, natamam və ya uyğunsuz məlumat aşkarlandıqda bot əməliyyatı avtomatik bloklayacaq.

### 3.2. Qrafik Ssenari Simulyasiyası və Qərar Mühərriki (`intelligence/scenario_simulator.py` & `ai_engine.py`)
* **Çoxssenarili Proqnozlaşdırma (Monte Carlo / Trend Projection):** Bot hər səhm üçün cari texniki indikatorları (RSI, MACD, EMA, SMA, Bollinger Bands, ATR, Support/Resistance, Volume) və rəsmi xəbərlərin təsirini birləşdirərək qrafikin gedə biləcəyi **3 əsas ssenarini** simulyasiya edəcək:
  1. **Optimist ssenari (Bullish):** Müsbət xəbər + həcm artımı + müqavimətin qırılması ehtimalı.
  2. **Neytral ssenari (Sideways):** Qiymətin dəhliz daxilində qalması ehtimalı.
  3. **Pessimist ssenari (Bearish):** Mənfi xəbər/zəif likvidlik + dəstək səviyyəsinin qırılması ehtimalı.
* **Optimal Giriş-Çıxış Nöqtəsi:** Yalnız ehtimalı yüksək olan və Risk/Gəlir nisbəti minimum `1:2` şərtini ödəyən ssenaridə **BUY** qərarı veriləcək. Hədəf qiymətə (Take-Profit) və ya trend dönüşünə çatdıqda avtomatik **SELL** icra olunacaq. Hər qərarın səbəbi Azərbaycan dilində `decisions` cədvəlinə yazılacaq.

### 3.3. Tam Avtonom Döngü (`trading/demo_loop.py` & `main.py`)
* **24/7 Fasiləsiz İcra (Autonomous Loop):** Bot istifadəçi müdaxiləsi olmadan öz döngüsünü idarə edəcək:
  1. Bazar saatlarını və bağlantı statusunu yoxlayır.
  2. Bütün səhmləri skan edir (`scanner.py`), yeni xəbərləri oxuyur.
  3. Ssenari simulyasiyasını işə salır və mövcud açıq mövqeləri yenidən qiymətləndirir.
  4. Risk limitlərini (`risk_manager.py`) yoxlayaraq alış və ya satış sifarişlərini icra edir.
  5. Bütün nəticələri SQLite bazasına yazır və FastAPI/WebSocket vasitəsilə mobil tətbiqə ötürür.
* **Özünübərpa (Crash Recovery):** Termux və ya telefon yenidən başladıqda bot son vəziyyəti bazadan oxuyub yarımçıq sifarişləri yoxlayaraq döngünü avtomatik davam etdirəcək.

### 3.4. Gündəlik Avtomatik Hesabat (`reports/daily_report.py`)
* Hər gün bazar bağlandıqdan sonra (və ya təyin edilən saatda) bot avtomatik olaraq **Gündəlik Hesabat** generasiya edəcək:
  * Gün ərzində edilən alış və satışların sayı.
  * Reallaşdırılmış və reallaşdırılmamış mənfəət/zərər (AZN və % ilə).
  * Ən yaxşı və ən zəif performans göstərən səhmlər.
  * Günlük maksimum drawdown göstəricisi və komissiya xərcləri.
  * AI-nin verdiyi əsas qərarların qısa xülasəsi.
* Hesabat həm **BFB AI Mobile** tətbiqində PDF/ekran kimi görünəcək, həm də **Telegram** botuna (`/report`) göndəriləcək.

---

## 4. RİSK İDARƏETMƏ SİSTEMİ (`risk/risk_manager.py`)
* **Dinamik 5% Drawdown:** Maksimum əldə edilmiş portfel dəyərindən 5% aşağı düşüldükdə (məsələn: 1000 AZN → 950 AZN; 1200 AZN → 1140 AZN) **Risk Kilidi** dərhal aktivləşir.
* **Kilid zamanı:** Bütün yeni alışlar bloklanır, gözləyən alış sifarişləri ləğv edilir, mobil tətbiqə və Telegram-a təcili bildiriş göndərilir. Kilid yalnız istifadəçinin mobil tətbiqdən təsdiqi ilə açılır.
* **Mobil tətbiqdən tənzimləmə:** İstifadəçi tətbiqdən risk limitini (2%, 3%, 5%, 7%, 10%) təsdiqlə dəyişə bilər (kilid aktivdirsə, faizi artırmaq kilidi avtomatik açmır).

---

## 5. MƏLUMAT BAZASI STRUKTURU (`database/bot_data.db`)
SQLite bazasında aşağıdakı cədvəllər saxlanılacaq:
* `account_state` — ümumi balans, sərbəst nağd pul, pik kapital (high-water mark), risk kilidi statusu.
* `portfolio` & `positions` — açıq mövqelər, səhm sayı, orta alış qiyməti, cari bazar dəyəri.
* `trades` & `orders` — icra olunmuş və gözləyən əməliyyatlar, komissiyalar, nəticələr.
* `decisions` & `simulations` — AI-nin ssenari simulyasiya nəticələri və qərar izahları.
* `market_data` & `news` — tarixi qiymətlər və toplanmış rəsmi xəbərlər.
* `daily_reports` — gündəlik avtomatik hesabat arxivi.
* `risk_events`, `system_logs`, `settings` — təhlükəsizlik qeydləri və istifadəçi parametrləri.

---

## 6. LAYİHƏNİN YENİLƏNMİŞ FAYL STRUKTURU
```text
BFB_AI_TRADING_BOT/
├── main.py                      # Əsas giriş nöqtəsi və servislərin başladılması
├── config.py                    # Parametrlər (.env oxuyucusu, limitlər, vaxt intervalları)
├── PLAN.md                      # Yekun layihə planı
├── STATUS.md                    # Cari irəliləyiş və növbəti addım izləyicisi
│
├── data/
│   ├── real_market_data.py      # BFB real bazar məlumatlarının toplanması
│   ├── data_validator.py        # Məlumatların tamlıq və dəqiqlik yoxlanışı
│   └── news_collector.py        # Rəsmi xəbərlər və maliyyə hesabatları
│
├── intelligence/
│   ├── scanner.py               # Bütün səhmlərin fasiləsiz skan edilməsi
│   ├── technical_analysis.py    # RSI, MACD, EMA, SMA, BB, ATR, Support/Resistance
│   ├── fundamental_analysis.py  # Şirkət maliyyə və dividend analizi
│   ├── scenario_simulator.py    # Qiymət + Xəbər əsaslı 3-ssenarili simulyasiya
│   ├── ai_engine.py             # Yekun BUY / HOLD / SELL qərar mühərriki
│   └── decision_logger.py       # Qərar səbəblərinin Azərbaycan dilində qeydiyyatı
│
├── risk/
│   ├── risk_manager.py          # Dinamik 5% drawdown və mövqe ölçüsü nəzarəti
│   └── emergency_stop.py        # Təcili dayandırma və risk kilidi
│
├── trading/
│   ├── demo_loop.py             # 24/7 avtonom demo ticarət döngüsü
│   ├── auto_trade.py            # Alış-satış icra məntiqi
│   ├── real_engine.py           # Gələcək real broker ticarət mühərriki
│   ├── order_manager.py         # Sifarişlərin idarə edilməsi və komissiya hesabı
│   └── portfolio.py             # Portfel və balans yenilənməsi
│
├── broker/
│   └── broker_api.py            # Broker inteqrasiya interfeysi
│
├── database/
│   ├── db.py                    # SQLite əlaqəsi, cədvəllər və avtomatik backup
│   └── bot_data.db              # Əsas məlumat bazası
│
├── api/
│   ├── server.py                # FastAPI tətbiqi
│   ├── authentication.py        # Token/API təhlükəsizliyi
│   ├── routes.py                # Dashboard, Portfel, Tarixçə, Risk, Hesabat endpointləri
│   └── websocket.py             # Mobil tətbiq üçün canlı məlumat axını
│
├── notifications/
│   └── telegram_bot.py          # Telegram əmrləri (/status, /balance, /report, /stop)
│
├── reports/
│   └── daily_report.py          # Gündəlik avtomatik hesabat generatoru
│
├── tests/                       # Avtomatlaşdırılmış testlər (demo, risk, recovery, api)
├── logs/                        # Sistem və xəta jurnalları
└── mobile_app/
    └── BFB_AI_MOBILE/           # Flutter Android tətbiqi
    7. MƏRHƏLƏLİ İCRA ARDICILLIĞI (ROADMAP)
Mərhələ 1 — Texniki Audit: Qovluqdakı mövcud faylların (scanner.py, auto_trade.py, demo_loop.py və s.) yoxlanılması və strukturun uyğunlaşdırılması.
Mərhələ 2 — Baza və Bərpa Sistemi: SQLite cədvəllərinin qurulması və qəza/yenidənbaşlatma bərpa mexanizmi.
Mərhələ 3 — Portfel və Dinamik Risk Sistemi: 1 000 AZN ilkin kapital, 100 AZN limit və dinamik 5% drawdown kilidi.
Mərhələ 4 — Real Market Data və Xəbər Toplayıcı: BFB məlumat kanallarının və məlumat yoxlayıcısının (validator) qoşulması.
Mərhələ 5 — Analiz və Ssenari Simulyatoru: Texniki + Fundamental analiz və xəbər/qrafik ssenari simulyasiyası (scenario_simulator.py).
Mərhələ 6 — Avtonom Demo Loop və Auto Trade: 24/7 fasiləsiz skan, simulyasiya və avtomatik alış-satış döngüsü.
Mərhələ 7 — Daily Report və Telegram İnteqrasiyası: Gündəlik hesabat generatoru və Telegram bildirişləri.
Mərhələ 8 — FastAPI Backend: Mobil tətbiq üçün REST API və WebSocket serveri.
Mərhələ 9 — BFB AI Mobile (Flutter Android): Dashboard, Portfel, Analitika, Risk idarəetməsi və APK çıxarışı.
Mərhələ 10 — 48 Saatlıq Demo Sınağı: Fasiləsiz real-vaxt simulyasiya və yekun qiymətləndirmə hesabatı. İcra Termux-da eyni telefonda: `python main.py --loop` + `api/server.py` (127.0.0.1:8000); komissiya (round-trip, dərəcə + minimum haqq) və komissiyadan sonra Minimum Net R:R ≥ 2.0 filtri yoxlanılır.
Mərhələ 11 — Broker İnteqrasiyası və Real Ticarət: Təhlükəsizlik yoxlanışı, istifadəçi təsdiqi və kiçik məbləğlə real bazara keçid.