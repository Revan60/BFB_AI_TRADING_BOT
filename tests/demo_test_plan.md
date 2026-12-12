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

### 3.2. Backend (FastAPI) hazırlığı
1. `api/server.py` işləyib, `http://localhost:8000` və `ws://localhost:8000/ws/live` endpointlərinin cavab verib-verilmədiyini yoxla.
2. Token təhlükəsizliyinin (`api/authentication.py`) mobil tətbiqin `api_service.dart` ilə uyğunluğunu yoxla.
3. WebSocket canlı axının (`api/websocket.py`) hər 5 saniyədə bir payload göndərib-göndərilməyini yoxla.

### 3.3. Mobil tətbiq hazırlığı
1. `mobile_app/BFB_AI_MOBILE/lib/services/api_service.dart`-də `baseUrl = 'http://10.0.2.2:8000'` (Android emulator üçün localhost) olub-olmadığını yoxla.
2. Dashboard / Portfel / Risk ekranlarının API-lərə qoşulup-verdi qiymətləri göstərə-göstərmədiyi test edilsin (emulator və ya fizik cihazda).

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

## 5. UĞUR KRITERİYALARI (PASS / FAIL)
* Kapital 48 saat sonunda **≥ 950 AZN** olmalıdır (drawdown < 5%).
* Heç bir işləmə zamanı **unhandled exception** yaranmamalıdır.
* `decisions` cədvəlində hər AI qərarı **Azərbaycan dilində** izahla yazılmış olmalıdır.
* Risk kilidi aktiv olduqda **yeni alışlar bloklanmalı** və mobil tətbiq/Telegram-a bildiriş chegarmalıdır.
* Crash recovery testində sistem **yarımçıq sifarişləri yoxlayaraq davam etməlidir**.

## 6. YEKUN HESABAT (SINAQ SONRA)
1. 48 saatlik `daily_report` arxivini yığın.
2. Ümumi PnL, uğur nisbəti, ən yaxşı/zəif səhmləri hesabla.
3. Mövcud kapitalı 1 000 AZN ilə müqayisə edin; drawdown % qaydırın.
4. Nəticəni STATUS.md-də qeyd edin və Mərhələ 10-u `[x]` et.

---
