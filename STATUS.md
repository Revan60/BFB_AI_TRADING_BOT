# BFB SÜNİ İNTELLEKT TİCARƏT BOTU — STATUS VƏ İRƏLİLƏYİŞ İZLƏYİCİSİ

* **Yenilənmə Tarixi:** 12/12/2026
* **Cari Mərhələ:** Mərhələ 10 — 48 Saatlıq Demo Sınağı (Hazırlanma — Plan Hazır)
* **Ümumi Tamamlanma:** 92%

---

## 1. MƏRHƏLƏ 7 NƏTİCƏLƏRİ (Daily Report və Telegram İnteqrasiyası)

### 1.1. Yenilənən Fayllar
* **`reports/daily_report.py`**: Azərbaycan dilində tam Gündəlik Hesabat generatoru yaradıldı (BUY/SELL sayı, Reallaşmış və Reallaşmamış PnL, Komissiya, Ən yaxşı/zəif səhmlər, Drawdown %, AI qərar xülasəsi) və nəticələr `daily_reports` cədvəlinə arxivləşdirilir.
* **`notifications/telegram_bot.py`**: İnteraktiv Telegram əmrləri (`/status`, `/balance`, `/report`, `/stop`) və `getUpdates` izləyicisi əlavə edildi.

---

## 2. YOL XƏRİTƏSİ (ROADMAP) STATUSU

- [x] **Mərhələ 1 — Texniki Audit**
- [x] **Mərhələ 2 — Baza və Bərpa Sistemi**
- [x] **Mərhələ 3 — Portfel və Dinamik Risk Sistemi**
- [x] **Mərhələ 4 — Real Market Data və Xəbər Toplayıcı**
- [x] **Mərhələ 5 — Analiz və Ssenari Simulyatoru**
- [x] **Mərhələ 6 — Avtonom Demo Loop və Auto Trade**
- [x] **Mərhələ 7 — Daily Report və Telegram İnteqrasiyası:** Azərbaycan dilində hesabat arxivi və Telegram əmrləri.
- [x] **Mərhələ 8 — FastAPI Backend:** Mobil tətbiq üçün REST API və WebSocket serveri (`api/server.py`, `api/authentication.py`, `api/routes.py`, `api/websocket.py`, `database/settings.py`).
- [x] **Mərhələ 9 — BFB AI Mobile (Flutter)**
- [~] **Mərhələ 10 — 48 Saatlıq Demo Sınağı** (Hazırlanma — plan hazır, hələ başlanılmayıb)
  - **Plan Faylı:** `tests/demo_test_plan.md` yaradıldı.
  - **Hazırlıq:** Baza (1 000 AZN, HWM=1 000, risk_locked=false), FastAPI (`api/server.py`), WebSocket (`api/websocket.py`, hər 5 san.), Mobil (`mobile_app/BFB_AI_MOBILE/lib/services/api_service.dart`, `10.0.2.2:8000`) yoxlanılaçaq.
  - **İcra:** `python main.py --loop` (48 saat fasiləsiz), hər saatda `/dashboard` yoxlanılır, risk kilidi simulyasiyası, crash recovery testi.
  - **Uğur Kriteriyası:** Kapital ≥ 950 AZN (dd < 5%), unhandled exception yox, decisions Azərbaycan dilində, kilid zamanı alış bloklanır.
  - **Başlanğıc Növbəti Addım:** Bazada 1 000 AZN ilkin vəziyyəti təsdiqləyib `python main.py --loop`-i başlatmaq.

- [ ] **Mərhələ 11 — Broker İnteqrasiyası və Real Ticarət**

---

## 3. NÖVBƏTİ ADDIM (MƏRHƏLƏ 8)
Mərhələ 8 çərçivəsində BFB AI Mobile Android tətbiqi üçün FastAPI serveri, token təhlükəsizliyi, Dashboard/Portfel/Risk/Hesabat endpointləri və WebSocket canlı axını qurulacaq.



## 3. NÖVBƏTİ ADDIM (MƏRHƏLƏ 8)
Mərhələ 8 çərçivəsində BFB AI Mobile Android tətbiqi üçün FastAPI serveri, token təhlükəsizliyi, Dashboard/Portfel/Risk/Hesabat endpointləri və WebSocket canlı axını qurulacaq.

### YENILƏNMƏ İSTALAR LIŞASИ:
- **api/server.py** — FastAPI aplikasyonu, CORS middleware, root & health endpoints.
- **api/routes.py** — REST API router (`@router.get(...)`) endpointləri: `/dashboard`, `/account`, `/portfolio`, `/trades`, `/orders`, `/decisions`, `/simulations`, `/performance`, `/risk`, `/settings`, `/risk/unlock`, `/risk/emergency-stop`, `/reports/daily`, `/reports/daily/history`, `/market/prices`, `/news`.
- **api/websocket.py** — mövcud WebSocket (`/ws/live`), ConnectionManager classı.
- **api/authentication.py** — token təhlükəsizliği (`verify_api_token`).
- **database/settings.py** — ayarlar getter/setterleri (`get_settings()`, `update_settings()`).
- **main.py** — sistem başlatılması (run_demo_loop / run_demo_cycle).

---

## 4. RİSK İDARƏETMƏ SİSTEMİ
- Dinamik 5% drawdown kilidi (`risk_manager.py`, `db.run_crash_recovery`).
- Mobil təsdiq risk limitleri (2%, 3%, 5%, 7%, 10%) — client-only açılmasında.

---

## 5. MƐLUMAT BAZASI STRUKTURU
SQLite bazasında saxlanılacak cədvəllər:
* `account_state` — balans, nağd pul, pik kapital, high_water_mark, risk_locked.
* `settings` — risk_percent, max_drawdown, max_position_size, telegram_notifications.
* `portfolio`, `positions` — açıq mövqelər, səhm sayısı, orta alış qiyməti.
* `trades`, `orders` — əməliyyatler, komissiyalar, nəticələr.
* `decisions`, `simulations` — AI qərar qeydiyyatı, ssenari simulyasiyası.
* `market_data`, `news` — tarixi qiymətlər, rəsmi xəbərlər.
* `daily_reports` — gündəlik hesabat arxivi.
* `risk_events`, `system_logs` — təhlükəsizlik qeydləri.

---

## 6. LAYİHƏNİN YENİLƏNMİSH FAYL STRUKTURU
(ayrıca `api/server.py` — FastAPI backend'i mobiltripeynin vasitəsilə qoşdur.)


