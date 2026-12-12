# MƏRHƏLƏ 10 — 48 SAATLIQ DEMO SINAĞI — HAZIRLIQ VƏ YOXLAMA PLANI

## 1. MƏQSƏD
`main.py --loop` ilə avtonom demo ticarət döngüsünün 48 saat fasiləsiz işləməsini yoxlamaq, risk/idarəmə mekanizmalarının qararlı işləməsini və son mobil hesabatın doğruluğunu yoxlamaq.

## 2. ƏSAS TEST PARAMETRLƏRİ (PLAN §2-dən)
* İlkin virtual kapital: **1 000 AZN**
* Bir səhmə maksimum ilkin yatırım: **100 AZN**
* Dinamik drawdown limiti: **5%** (pik kapitaldan)
* Leverage: 0
* Test müddəti: **48 saat** (real-vaxta və ya simulyasiyada kəsilmədən)

## 3. HAZIRLIQ ADDIMLARI (ICRA ÖNCƏ)

### 3.1. Bazanın hazırlanması
1. `python main.py` (dövr modunda) ilə `database/bot_data.db` yaradılsın.
2. `init_database()` — bütün cədvəllərin (`account_state`, `settings`, `portfolio`, `trades`, `orders`, `decisions`, `simulations`, `daily_reports`, `risk_events` və s.) yaradılışını yoxla.
3. `account_state` cədvəlində ilkin balans **1 000 AZN**, `high_water_mark` **1 000 AZN**, `risk_locked = false`, `trading_mode = 'demo'` olub-olmadığını yoxla.
4. `settings` cədvəlində `risk_percent = 5`, `max_drawdown = 0.05`, `max_position_size = 100`, `telegram_notifications = true` olsun.
5. `settings` cədvəlində komissiya parametrləri yoxlanılsın: `commission_rate = 0.003` (0.3% beynəlxalq dərəcə), `min_commission_fee = 1.0` AZN (hər ayaq üçün minimum haqq), `min_net_rr = 2.0`. Bu dəyərlər `config.py`-dakı `COMMISSION_RATE` / `MIN_COMMISSION_FEE` / `MIN_NET_RR` ilə eyni olmalıdır; dəyişiklik yalnız `config.py` və ya mobil tətbiqdən (`PUT /api/settings`) edilə bilər.

### 3.2. Backend (FastAPI) hazırlığı — Termux (əsas rejim)
1. **Termux 48 saatlıq icra rejimi:** Bot eyni Android telefonunda iki proseslə işləyir:
   * `python main.py --loop` — avtonom demo döngüsü (48 saat fasiləsiz).
   * `api/server.py` (Uvicorn/FastAPI) — `http://127.0.0.1:8000` ünvanında.
   İki proses də Termux-da ayrıca sessiyalarda başladılsın (və ya `nohup` ilə); telefonun batareya optimallaşdırmasından azad edilməsi (Termux: `termux-wake-lock`) yoxlanılsın.
2. `api/server.py` işləyib, `http://127.0.0.1:8000/health`, `http://127.0.0.1:8000/api/dashboard` və `ws://127.0.0.1:8000/ws/live` endpointlərinin cavab verib-verilmədiyini yoxla. (PC/emulator rejimində eyni yoxlama `http://10.0.2.2:8000` ilə aparılır.)
3. Token təhlükəsizliyinin (`api/authentication.py`) mobil tətbiqin `api_service.dart` ilə uyğunluğunu yoxla.
4. WebSocket canlı axının (`api/websocket.py`) hər 5 saniyədə bir payload göndərib-göndərilməyini yoxla; payload-da `commission_rate`, `min_commission_fee`, `min_net_rr`, `total_commission` və hər mövqedə `commission` / `gross_rr` / `net_rr` sahələrinin olması yoxlanılsın.

### 3.3. Mobil tətbiq hazırlığı
1. `mobile_app/BFB_AI_MOBILE/lib/services/api_service.dart`-də varsayılan ünvanın Termux rejimi üçün `http://127.0.0.1:8000` (eyni telefon, localhost) olub-olmadığını yoxla. `10.0.2.2:8000` yalnız Android emulator üçün ehtiyat/fallback kimi saxlanılmalıdır (`ApiService.emulator()` / `emulatorBaseUrl` konstantı); lazım olduqda `--dart-define=BFB_API_BASE_URL=http://10.0.2.2:8000` ilə dəyişilə bilər.
2. Dashboard / Portfel / Risk ekranlarının API-lərə qoşulup-verdi qiymətləri göstərə-göstərmədiyi test edilsin (Termux-da fizik cihazda; emulator yalnız ehtiyat yoxlama kimi).
3. Dashboard modelinin (`dashboard_model.dart`, `portfolio_position.dart`, `risk_status.dart`) yeni sahələri oxuduğunu yoxla: `commission_rate`, `min_commission_fee`, `min_net_rr`, `total_commission` və mövqe səviyyəsində `commission`, `round_trip_commission`, `gross_rr`, `net_rr`.

### 3.4. Komissiya + Net R:R yoxlanışı (48 saatlıq sınaqdan əvvəl)
1. **Round-trip komissiya hesabı:** Hər alış+satış cütlüyündə iki ayaq da ayrıca hesablanır: `ayaq = max(məbləğ × commission_rate, min_commission_fee)`; `round_trip = alış_ayağı + satış_ayağı`. `trading/order_manager.py`-dakı `calculate_leg_commission()` / `calculate_round_trip_commission()` funksiyaları ilə əl hesabı müqayisə olunsun (məs.: 100 AZN alış: 0.3 AZN → minimum 1.0 AZN tətbiq olunur).
2. **Net R:R filtri:** `net_rr = (take_profit − entry − round_trip/quantity) / (entry − stop_loss + round_trip/quantity)`; `net_rr < min_net_rr` (2.0) olduqda alış bloklanmalıdır (`trading/auto_trade.py` → `risk/risk_manager.py:advanced_risk_check`). Gross R:R yoxlanışından keçməyən (gross < 2.0) alış da dərhal bloklanır.
3. **Qorunan qaydaların dəyişmədiyi təsdiqlənsin:** İlkin kapital 1 000 AZN, bir səhmə maksimum 100 AZN, leverage 0, dinamik 5% HWM drawdown kilidi (`risk_locked` ≤ 950 AZN-də alışları bloklayır) — komissiya/Net R:R filtri bu qaydaları əvəz etmir, yalnız əlavə şərtdir.
4. **Yazılma yoxlanışı:** Bir demo alış-satışdan sonra `trades` və `orders` cədvəllərində `commission`, `gross_rr`, `net_rr` sütunlarının dolu olduğunu, Telegram BUY/SELL bildirişlərində komissiya və Net R:R göstəricilərini, `/api/dashboard`, `/api/trades`, `/api/orders`, `/api/risk` və WebSocket payload-larında həmin sahələrin göründüyünü yoxla.

## 4. YOXLAMA / İCRA ADDIMLARI (48 SAAT DÖVRÜ)

| Addım | Əmsal | Təcrübə Nəticəsi |
|-------|--------|------------------|
| 4.1 | `python main.py --loop` ilə avtonom döngüyü başlat | Sistem xərənsiz işləyir |
| 4.2 | Hər saatda `print_dashboard()` çıxışını və `/dashboard` endpointini yoxla | Balans, portfel, PnL real-vaxta yenilenir |
| 4.3 | Risk limitini (5% drawdown) simulyasiya edib kilidin aktivləşməsini yoxla | Yeni alışlar bloklanır, mobil/Telegram bildirişi gedir |
| 4.4 | `run_demo_cycle()` 끝난ikdə `trades`, `orders`, `decisions`, `simulations` cədvəllərini yoxla | Hər qərar Azərbaycan dilində qeydlənir |
| 4.5 | WebSocket bağlantısının 48 saatdə kopmamasını yoxla (qeyd edilib) | `ConnectionManager` aktiv qalır |
| 4.6 | Mobil tətbiqda Dashboard, Portfel, Risk ekranlarının yeniləndiyini yoxla | Canlı axın işləyir |
| 4.7 | `run_crash_recovery()` — sistemi dayandırıp yenidən başlatmaq | Son vəziyyət bazadan geri yüklənir |
| 4.8 | Gündəlik hesabat (`reports/daily_report.py`) 2 dəfə (her gün üçün) yaradılsın | PDF/ekran + Telegram `/report` |
| 4.9 | **Komissiya + Net R:R yoxlanışı:** Hər BUY/SELL əməliyyatında `trades`/`orders` cədvəllərində `commission`, `gross_rr`, `net_rr` dolu olub-olmadığını, Telegram bildirişində round-trip komissiya və Net R:R göstərildiyini yoxla | Komissiya hər ayaqda `max(məbləğ×0.003, 1.0 AZN)`; Net R:R ≥ 2.0 olan alış icra olunur |
| 4.10 | **Net R:R blok testi:** Gross R:R ≥ 2.0 olsa da, komissiyadan sonra Net R:R < 2.0 olan əməliyyatın bloklandığını yoxla (kiçik mövqe/minimum komissiya ssenarisi) | Alış bloklanır, səbəb Azərbaycan dilində loglanır |
| 4.11 | **Termux icra yoxlanışı:** 48 saat ərzində Termux-da `python main.py --loop` + `api/server.py` (127.0.0.1:8000) iki prosesinin fasiləsiz işlədiyini, mobil tətbiqin `127.0.0.1:8000`-dən `/api/dashboard` və `/ws/live` axınını aldığını yoxla | Proseslər dayandırılmadan; emulator ehtiyatı (10.0.2.2) yalnız PC rejimində |

## 5. UĞUR KRITERİYALARI (PASS / FAIL)
* Kapital 48 saat sonunda **≥ 950 AZN** olmalıdır (drawdown < 5%).
* Heç bir işləmə zamanı **unhandled exception** yaranmamalıdır.
* `decisions` cədvəlində hər AI qərarı **Azərbaycan dilində** izahla yazılmış olmalıdır.
* Risk kilidi aktiv olduqda **yeni alışlar bloklanmalı** və mobil tətbiq/Telegram-a bildiriş chegarmalıdır.
* Crash recovery testində sistem **yarımçıq sifarişləri yoxlayaraq davam etməlidir**.
* **Komissiya + Net R:R:** Hər əməliyyatda beynəlxalq round-trip komissiya (`max(məbləğ × commission_rate, min_commission_fee)`, hər ayaq) hesablanmalı və `commission`/`net_rr` olaraq SQLite-də (`trades`, `orders`), Telegram bildirişində, `/api/dashboard` və WebSocket payload-larında görünməlidir. Komissiyadan sonra Net R:R **< 2.0** olan alış bloklanmalıdır; Net R:R ≥ 2.0, kapital ≤ 950 AZN olduqda risk kilidi və bir səhmə ≤ 100 AZN qaydaları əvvəlki kimi qüvvədə qalır.
* **Termux 48 saat:** `python main.py --loop` + `api/server.py` eyni telefonda `127.0.0.1:8000` üzərindən fasiləsiz işləməli; mobil tətbiq Termux rejimində `127.0.0.1:8000`-ə qoşulmalı (`10.0.2.2:8000` yalnız emulator ehtiyatı).

## 6. YEKUN HESABAT (SINAQ SONRA)
1. 48 saatlik `daily_report` arxivini yığın.
2. Ümumi PnL, uğur nisbəti, ən yaxşı/zəif səhmləri hesabla.
3. Mövcud kapitalı 1 000 AZN ilə müqayisə edin; drawdown % qaydırın.
4. Nəticəni STATUS.md-də qeyd edin və Mərhələ 10-u `[x]` et.

---
