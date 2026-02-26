# VPS (Ubuntu) Kurulum Paketi — Processor + Nginx + Systemd + Temizlik

Bu klasör, **processor**'ı bir VPS üzerinde güvenli ve stabil şekilde çalıştırmak için gerekli dosyaları içerir.

## 0) Gereksinim
- Ubuntu 22.04/24.04
- Domain: `processor.senin-domain.com` (A kaydı VPS IP)

## 1) Sunucu paketleri

```bash
sudo apt update
sudo apt install -y nginx certbot python3-certbot-nginx git curl unzip ca-certificates \
  ghostscript tesseract-ocr tesseract-ocr-tur tesseract-ocr-eng \
  libreoffice

# Node.js 20 LTS (NodeSource)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs
node -v
npm -v
```

## 2) Projeyi kopyala

```bash
sudo mkdir -p /opt/pdf-platform
sudo chown -R $USER:$USER /opt/pdf-platform
cd /opt/pdf-platform
# repo/zip içeriğini buraya koy
```

Processor bağımlılıkları:

```bash
cd /opt/pdf-platform/processor
npm ci
```

## 3) Environment (en kritik kısım)

`/opt/pdf-platform/processor/.env` oluştur:

```ini
PORT=3000
WORKER_URL=https://<SENIN_WORKER_DOMAININ>
PROCESSOR_SECRET=<UZUN_RANDOM_SECRET>

# İsteğe bağlı
MAX_FILE_BYTES=52428800
TMP_DIR=/tmp
```

> `PROCESSOR_SECRET` ile Worker ↔ Processor yetkilendirme yapılır.

Cloudflare Worker tarafında **aynı secret**:
- `PROCESSOR_URL=https://processor.senin-domain.com`
- `PROCESSOR_SECRET=<UZUN_RANDOM_SECRET>`

## 4) Systemd servis

```bash
sudo cp /opt/pdf-platform/vps/pdf-processor.service /etc/systemd/system/pdf-processor.service
sudo systemctl daemon-reload
sudo systemctl enable --now pdf-processor
sudo systemctl status pdf-processor --no-pager
```

Log takip:

```bash
journalctl -u pdf-processor -f
```

## 5) Nginx reverse proxy + HTTPS

```bash
sudo cp /opt/pdf-platform/vps/nginx-processor.conf /etc/nginx/sites-available/processor.conf
sudo ln -sf /etc/nginx/sites-available/processor.conf /etc/nginx/sites-enabled/processor.conf
sudo nginx -t
sudo systemctl reload nginx

# HTTPS
sudo certbot --nginx -d processor.senin-domain.com
```

## 6) Temizlik Cron (tmp)

```bash
sudo cp /opt/pdf-platform/vps/tmp-cleanup.sh /usr/local/bin/pdf-tmp-cleanup.sh
sudo chmod +x /usr/local/bin/pdf-tmp-cleanup.sh

# Günde 1 kez (03:20)
( sudo crontab -l 2>/dev/null; echo "20 3 * * * /usr/local/bin/pdf-tmp-cleanup.sh" ) | sudo crontab -
```

## 7) Monitoring

- Health URL: `https://processor.senin-domain.com/health`
- UptimeRobot/BetterStack ile 5 dakikada bir kontrol + alarm.

## 8) Basit güvenlik notları
- `PROCESSOR_SECRET` olmadan `/process` ve Worker geçici R2 endpoint'leri çağrılamaz.
- Nginx üzerinden **rate limit** ve **body size limit** uygulanır.
- OS firewall (UFW) önerilir:

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
sudo ufw status
```
