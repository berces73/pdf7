# PDF Platform V6 — Hybrid (SEO + Revenue + Engine-ready)

Bu paket şunları birlikte verir:
- ✅ Modern frontend (drag & drop, mobil uyum, küçük modal auth + premium)
- ✅ SEO blog örnek sayfaları + FAQ schema
- ✅ Worker tarafında: JWT auth + D1 users/credits/transactions
- ✅ Stripe Checkout + webhook iskeleti (Price ID env ile)
- ✅ OpenAPI (basic) + GitHub Actions CI iskeleti
- ✅ Engine katmanı (Processor) entegre: Ghostscript + LibreOffice + Tesseract (bulletproof)

> Not: Bu sürümde job pipeline + processor entegredir. Deploy için wrangler.toml binding/env’lerini doldurman yeterli.

---

## 1) Frontend Deploy (Cloudflare Pages)
- Framework: None
- Build: boş
- Output: `frontend`
- Pages domainini Worker `ALLOWED_ORIGIN` ile eşleştir.

## 2) Worker Deploy (Cloudflare Workers)
- `wrangler.toml` içindeki D1 id'yi güncelle
- Dashboard > Variables:
  - JWT_SECRET (uzun random)
  - Stripe secret + webhook secret + price id'ler
- Deploy: `wrangler deploy`

## 3) D1 Migration
`d1/schema.sql` dosyasını D1'e uygula.

## 4) Stripe Kurulumu
- Stripe'da ürün/price oluştur
- Price id'leri env'e koy
- Webhook endpoint: `/api/billing/webhook` (signature verify TODO - prod'da tamamlayın)

## 5) Engine Entegrasyonu (V4)
- `_worker.js` içindeki "JOBS placeholder" bölümüne V4 job pipeline kodunu yapıştırın:
  - Upload -> R2
  - D1 jobs kaydı
  - Processor çağrısı
  - poll/result endpointleri
- `processor/src/server.js` dosyasını sizin "bulletproof" sürümle değiştirin.

---

## MVP gelir modeli
- Free: 3/gün (FREE_STARTING_CREDITS)
- Basic: 100 kredi
- Pro: 500 kredi

İlk hedef: ödeme akışını canlıya al + SEO sayfalarıyla long-tail trafik çek.

## V6.2 (Hybrid) Eklenenler
- Stripe: kredi paketi (payment) + abonelik (subscription) ayrımı
- Webhook: HMAC-SHA256 signature verify + replay protection
- Scheduled cleanup: D1 jobs TTL + R2 prefix delete (jobs/<jobId>/)
- Frontend: /tools/ (pdf-to-word, ocr, compress) ayrı sayfalar + sitemap.xml + robots.txt


## D1 Migration Notu (ÖNEMLİ)
Eğer daha önce eski schema ile deploy ettiysen:
- `jobs` tablon **id/user_id** gibi kolonlarla oluştuysa, Worker bu sürümde **job_id/client_id/ttl_seconds/cost/op_id** kolonlarını kullanır.
- En sağlıklısı: yeni bir D1 DB oluşturup schema’yı baştan uygulamak.
- Mevcut DB’yi migrate edeceksen örnek (SQLite):
```sql
ALTER TABLE users ADD COLUMN email_verified INTEGER NOT NULL DEFAULT 0;
ALTER TABLE users ADD COLUMN stripe_customer_id TEXT;

ALTER TABLE jobs RENAME TO jobs_old;
CREATE TABLE jobs (
  job_id TEXT PRIMARY KEY,
  tool TEXT NOT NULL,
  status TEXT NOT NULL,
  input_key TEXT NOT NULL,
  output_key TEXT,
  output_bytes INTEGER,
  error_message TEXT,
  client_id TEXT,
  ttl_seconds INTEGER NOT NULL,
  cost INTEGER NOT NULL DEFAULT 1,
  op_id TEXT,
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);
INSERT INTO jobs(job_id, tool, status, input_key, output_key, output_bytes, error_message, client_id, ttl_seconds, cost, op_id, created_at, updated_at)
SELECT id, tool, status, input_key, output_key, output_bytes, error_message, user_id, 3600, 1, NULL, created_at, updated_at
FROM jobs_old;
DROP TABLE jobs_old;
```



## Email doğrulama & Şifre sıfırlama
Email gönderimi için Resend önerilir.

Gerekli env:
- RESEND_API_KEY
- EMAIL_FROM
- APP_ORIGIN

Endpoint'ler:
- POST /api/auth/request-verify { email }
- POST /api/auth/verify { token }
- POST /api/auth/forgot { email }
- POST /api/auth/reset { token, password }

Frontend:
- /account/verify.html
- /account/forgot.html
- /account/reset.html


### Email gönderimi
- RESEND_API_KEY boşsa sistem email göndermeyi atlar (skipped). Test için sorun değil.
- Production için RESEND_API_KEY ve EMAIL_FROM mutlaka doldurulmalı.


## DEPLOY CHECKLIST (ACİL)

### 1) Cloudflare Resources
- D1: `DB` binding (schema.sql uygula)
- KV: `PRO_KV` ve `RATE_KV`
- R2: `PDF_R2`
- Durable Object: `CREDIT_COUNTER`

### 2) Secrets (asla GitHub'a koyma)
- `JWT_SECRET`
- `PROCESSOR_SECRET`
- `STRIPE_SECRET_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `RESEND_API_KEY` (email istersen)
- `CLIENT_ID_SECRET`

Örnek:
```bash
wrangler secret put JWT_SECRET
wrangler secret put PROCESSOR_SECRET
wrangler secret put STRIPE_SECRET_KEY
wrangler secret put STRIPE_WEBHOOK_SECRET
wrangler secret put RESEND_API_KEY
wrangler secret put CLIENT_ID_SECRET
```

### 3) JWT
- Access token TTL: `JWT_TTL_SECONDS` (default 86400 = 24 saat)
- Refresh token TTL: `REFRESH_TTL_SECONDS` (default 2592000 = 30 gün)

### 4) Processor
Ubuntu:
```bash
sudo apt update
sudo apt install -y ghostscript tesseract-ocr tesseract-ocr-tur tesseract-ocr-eng libreoffice unoconv
```

### 5) D1 Schema
```bash
wrangler d1 execute <DB_NAME> --file=schema.sql --remote
```

### 6) Manuel E2E test
- Register -> verify email -> login
- /tools/pdf-sikistir -> upload -> download
- /tools/pdf-to-word (worker route /api/pdf-to-word) -> output docx
- /tools/ocr -> output txt
- Stripe checkout (test mode) -> webhook -> credits granted



## SUPPORTED TOOLS (SERVER)
Şu an production-ready server tool'ları:
- /pdf-sikistir (Ghostscript)
- /pdf-to-word (LibreOffice)
- /ocr (Tesseract)

Diğer araç sayfaları "Yakında" olarak işaretlendi. İstersen bunlar için
tarayıcı-içi (WASM/pdf-lib) implementasyon ya da server-side yeni motorlar eklenebilir.


## Abuse Protection (Turnstile + Rate Limit)

- Optional Turnstile verification (recommended for checkout):
  - `wrangler secret put TURNSTILE_SECRET_KEY`
  - Set `TURNSTILE_SITE_KEY` in `wrangler.toml` (public key) and wire it in frontend if desired.
- Rate limit keys live in `RATE_KV`.
- Optional blocklist storage in `ABUSE_KV` (configure in `wrangler.toml`).

## Batch ZIP Download

- Endpoint: `GET /api/batches/:batchId/zip`
- Requires `x-client-id` header to match the batch owner.

## Analytics Events

- Endpoint: `POST /api/track` (stores to D1 `analytics_events`).
- Create tables by re-applying `d1/schema.sql`.

## Admin API

- Endpoints:
  - `GET /api/admin/dashboard`
  - `GET /api/admin/health`
- Auth: `Authorization: Bearer <ADMIN_SECRET_TOKEN>`
  - Set via `wrangler secret put ADMIN_SECRET_TOKEN` (recommended).

## Performance & Edge Cache (Production)

Smallpdf-benzeri "hız" için iki katman var:

1) **Statik HTML edge cache** → `public/_headers`
- Tool sayfaları: `s-maxage` + `stale-while-revalidate`
- SEO sayfaları: daha uzun `s-maxage`
- API: `no-store`

2) **R2 output signed URL + CDN cache**
- Job tamamlanınca `GET /api/jobs/:jobId/status` yanıtında `download_url` döner.
- Bu URL `t=...` token içerir ve **1 saat** geçerlidir.
- Signed download istekleri edge'de cache edilebilir (token-scope).

Gerekli env:
- `DOWNLOAD_SIGNING_SECRET` (opsiyonel) — yoksa `JWT_SECRET` fallback kullanılır.

## Monitoring & Alerting

Worker cron ile periyodik sağlık kontrolleri yapar ve D1'e yazar:

- Processor health (`PROCESSOR_URL/health`)
- Backlog / stuck job alarmı
- Stripe webhook hata oranı
- Genel job failure rate

Opsiyonel alert:
- `ALERT_WEBHOOK_URL` (Slack/Discord)
- `ALERT_EMAIL` + `RESEND_API_KEY` (Resend email)

Admin endpoint'leri:
- `GET /api/admin/monitoring`
- `GET /api/admin/webhook-failures`

## Log Retention (KVKK / Audit)

`CLEANUP_LOG_BUCKET` binding açarsan, silme/cleanup loglarını R2'ye yazabilirsin.
Cloudflare dashboard'dan **R2 Lifecycle** ile logları 30–90 gün sonra otomatik silmek önerilir.
