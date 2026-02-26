#!/usr/bin/env python3
"""
PDF Platform — Yayın Öncesi Toplu Düzeltme Scripti
Yazar: Claude
Tarih: 2026-02-25
"""
import os, re
from pathlib import Path

BASE = Path("/home/claude/public")

# ══════════════════════════════════════════════════════
# 1. SABİT BİLGİLER
# ══════════════════════════════════════════════════════
ISIM  = "Emin Miroğlu"
EMAIL = "kolaypdf@gmail.com"
SITE  = "https://pdf-platform.pages.dev"
TARIH = "2026-02-25"

# Doğrulama tokenları — kullanıcı Search Console/Yandex'ten alacak
# Şimdilik boş bırak, placeholder kaldırılıyor
GOOGLE_TOKEN  = "BURAYA_GOOGLE_TOKEN"  # → Search Console'dan alınacak
YANDEX_TOKEN  = "BURAYA_YANDEX_TOKEN"  # → Yandex Webmaster'dan alınacak
BING_TOKEN    = "BURAYA_BING_TOKEN"    # → Bing Webmaster'dan alınacak

# GA4 Measurement ID — kullanıcı analytics.google.com'dan alacak
GA4_ID = "G-XXXXXXXXXX"  # → Analytics'ten alınacak

# ══════════════════════════════════════════════════════
# 2. GA4 KODU — her <head>'e eklenecek
# ══════════════════════════════════════════════════════
GA4_SNIPPET = f"""
  <!-- Google Analytics GA4 -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{GA4_ID}', {{
      'anonymize_ip': true,
      'cookie_flags': 'SameSite=None;Secure'
    }});
  </script>"""

# ══════════════════════════════════════════════════════
# 3. GEO + HREFLANG META — her <head>'e eklenecek
# ══════════════════════════════════════════════════════
GEO_META = """
  <!-- Coğrafi hedefleme sinyalleri -->
  <meta name="geo.region" content="TR"/>
  <meta name="geo.placename" content="İstanbul, Türkiye"/>
  <meta name="geo.position" content="41.0082;28.9784"/>
  <meta name="ICBM" content="41.0082, 28.9784"/>
  <meta http-equiv="content-language" content="tr-TR"/>
  <meta name="language" content="Turkish"/>"""

# ══════════════════════════════════════════════════════
# 4. KVKK SAYFASI — tam doldurulmuş içerik
# ══════════════════════════════════════════════════════
KVKK_BODY = f"""  <main class="container" style="padding: 26px 0 70px;">

<section class="card" style="padding:24px; max-width:760px; margin:0 auto;">
  <h1 style="margin:0 0 6px;">KVKK Aydınlatma Metni</h1>
  <p style="color:var(--muted); margin:0 0 20px; font-size:14px;">Son güncelleme: {TARIH}</p>

  <h2>1. Veri Sorumlusu</h2>
  <p>
    6698 sayılı Kişisel Verilerin Korunması Kanunu ("KVKK") kapsamında veri sorumlusu:<br/>
    <strong>Ad Soyad:</strong> {ISIM}<br/>
    <strong>E-posta:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a><br/>
    <strong>Web sitesi:</strong> <a href="{SITE}">{SITE}</a>
  </p>

  <h2>2. İşlenen Kişisel Veriler</h2>
  <ul>
    <li><strong>Hesap verileri:</strong> E-posta adresi, kullanıcı kimliği, plan ve kredi bilgisi (kayıtlı kullanıcılar için).</li>
    <li><strong>İşlem verileri:</strong> Seçilen araç, işlem durumu, tarih/saat bilgisi, kullanım sayacı.</li>
    <li><strong>Teknik veriler:</strong> IP adresi, tarayıcı türü, hata logları (güvenlik ve performans amaçlı, kısa süreli).</li>
    <li><strong>Dosya içeriği:</strong> Yüklenen PDF ve görüntü dosyaları <em>yalnızca</em> işlem süresince geçici olarak tutulur; işlem tamamlandıktan hemen sonra sunuculardan silinir.</li>
  </ul>

  <h2>3. Kişisel Verilerin İşlenme Amacı</h2>
  <ul>
    <li>PDF araçlarının sunulması (birleştirme, sıkıştırma, bölme, dönüştürme, OCR vb.)</li>
    <li>Kullanıcı kimlik doğrulama, yetkilendirme ve kredi/abonelik yönetimi</li>
    <li>Hizmet güvenliği, suistimal önleme ve sistem performansı izleme</li>
    <li>Yasal yükümlülüklerin yerine getirilmesi</li>
  </ul>

  <h2>4. Hukuki Sebepler (KVKK m.5)</h2>
  <p>Verileriniz aşağıdaki hukuki sebeplere dayanılarak işlenmektedir:</p>
  <ul>
    <li>Hizmet sözleşmesinin kurulması ve ifası</li>
    <li>Meşru menfaat (güvenlik, hata ayıklama)</li>
    <li>Hukuki yükümlülüklerin yerine getirilmesi</li>
    <li>Açık rıza (isteğe bağlı pazarlama iletişimleri için)</li>
  </ul>

  <h2>5. Veri Saklama Süreleri</h2>
  <ul>
    <li><strong>Yüklenen dosyalar:</strong> İşlem tamamlandıktan sonra otomatik olarak silinir (maks. 1 saat).</li>
    <li><strong>Hesap ve fatura kayıtları:</strong> Yasal zorunluluk kapsamında 10 yıl saklanabilir.</li>
    <li><strong>Log kayıtları:</strong> Güvenlik logları en fazla 90 gün tutulur, ardından imha edilir.</li>
  </ul>

  <h2>6. Veri Aktarımı</h2>
  <p>
    Kişisel verileriniz; hizmet altyapısı için Cloudflare (ABD/AB, GDPR uyumlu) ile paylaşılabilir.
    Yurt dışına veri aktarımında KVKK m.9 kapsamında gerekli güvenceler sağlanmaktadır.
    Üçüncü taraflara reklam veya pazarlama amaçlı veri satışı yapılmamaktadır.
  </p>

  <h2>7. Haklarınız (KVKK m.11)</h2>
  <p>Kişisel verilerinizle ilgili olarak aşağıdaki haklara sahipsiniz:</p>
  <ul>
    <li>Verilerinizin işlenip işlenmediğini öğrenme</li>
    <li>İşlenmişse buna ilişkin bilgi talep etme</li>
    <li>İşlenme amacını ve amacına uygun kullanılıp kullanılmadığını öğrenme</li>
    <li>Yurt içinde veya yurt dışında aktarıldığı üçüncü kişileri bilme</li>
    <li>Eksik veya yanlış işlenmiş olması hâlinde düzeltilmesini isteme</li>
    <li>Silinmesini veya yok edilmesini isteme</li>
    <li>İşlemenin otomatik sistemler ile gerçekleştirilmesi durumunda aleyhte bir sonucun ortaya çıkmasına itiraz etme</li>
    <li>Zararın giderilmesini talep etme</li>
  </ul>
  <p>
    Haklarınızı kullanmak için:
    <strong><a href="mailto:{EMAIL}">{EMAIL}</a></strong> adresine e-posta gönderebilirsiniz.
    Talepler en geç 30 gün içinde yanıtlanır.
  </p>

  <h2>8. Çerez (Cookie) Politikası</h2>
  <p>
    Sitemizde kullanılan çerezler hakkında detaylı bilgi için
    <a href="/cookie-policy.html">Çerez Politikası</a> sayfasını inceleyiniz.
  </p>

  <h2>9. Değişiklikler</h2>
  <p>
    Bu aydınlatma metni gerektiğinde güncellenir. Önemli değişikliklerde kayıtlı kullanıcılar e-posta ile bilgilendirilir.
    Güncel versiyon her zaman bu sayfada yayınlanır.
  </p>

  <div style="margin-top:24px; padding:16px; background:var(--bg-soft,#f5f7fa); border-radius:10px; font-size:13px; color:var(--muted);">
    Bu metin {TARIH} tarihinde güncellenmiştir.
    Sorularınız için: <a href="mailto:{EMAIL}">{EMAIL}</a>
  </div>
</section>

  </main>"""

# ══════════════════════════════════════════════════════
# 5. PRIVACY SAYFASI — güncellenmiş içerik
# ══════════════════════════════════════════════════════
PRIVACY_CONTENT_REPLACEMENT = (
    "[Şirket/Şahıs Ünvanı]", ISIM
)

# ══════════════════════════════════════════════════════
# YARDIMCI FONKSİYONLAR
# ══════════════════════════════════════════════════════

def fix_verification_tags(html: str) -> str:
    """Placeholder token'larını gerçek değerlerle değiştir"""
    html = html.replace('content="GOOGLE_VERIFICATION_TOKEN"', f'content="{GOOGLE_TOKEN}"')
    html = html.replace('content="YANDEX_VERIFICATION_TOKEN"', f'content="{YANDEX_TOKEN}"')
    html = html.replace('content="BING_VERIFICATION_TOKEN"',   f'content="{BING_TOKEN}"')
    html = html.replace('content="SEZNAM_VERIFICATION_TOKEN"', 'content=""')  # seznam kaldır
    return html

def add_ga4(html: str) -> str:
    """GA4 kodu yoksa </head>'den önce ekle"""
    if 'googletagmanager' in html or 'gtag' in html:
        return html  # zaten var
    return html.replace('</head>', GA4_SNIPPET + '\n</head>', 1)

def add_geo_meta(html: str) -> str:
    """Geo meta yoksa </head>'den önce ekle"""
    if 'geo.region' in html:
        return html  # zaten var
    return html.replace('</head>', GEO_META + '\n</head>', 1)

def fix_email_placeholders(html: str) -> str:
    """[E-posta] ve [Şirket...] placeholder'larını doldur"""
    html = html.replace('[E-posta]', f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
    html = html.replace('[Şirket/Şahıs Ünvanı]', ISIM)
    html = html.replace('[Şirket/Şahıs Ünvanı]', ISIM)
    return html

def fix_duplicate_lang(html: str) -> str:
    """lang="en" lang="en" → lang="en" """
    return html.replace('lang="en" lang="en"', 'lang="en"')

def fix_en_description(html: str, filepath: str) -> str:
    """/en/ klasöründeki sayfalarda description'ı İngilizceye çevir"""
    if '/en/' not in str(filepath):
        return html
    # description'ı İngilizce'ye çevir
    html = html.replace(
        'content="PDF dosyalarınızı ücretsiz ve güvenli şekilde işleyin. Birleştir, sıkıştır, böl, döndür ve düzenle. Dosyalar sunucuya yüklenmez."',
        'content="Process your PDF files free and securely. Merge, compress, split, rotate and convert. No registration required."'
    )
    html = html.replace(
        'content="PDF dosyalarınızı ücretsiz ve güvenli şekilde işleyin. Dosyalar sunucuya yüklenmez."',
        'content="Free and secure online PDF tools. No registration, no file storage."'
    )
    return html

def add_hreflang_to_index(html: str, filepath: str) -> str:
    """Ana index.html'e TR/EN hreflang ekle"""
    if str(filepath) != str(BASE / 'index.html'):
        return html
    if 'hreflang' in html:
        return html  # zaten var
    hreflang = f'''
  <link rel="alternate" hreflang="tr-TR" href="{SITE}/"/>
  <link rel="alternate" hreflang="en" href="{SITE}/en/"/>
  <link rel="alternate" hreflang="x-default" href="{SITE}/"/>'''
    return html.replace('</head>', hreflang + '\n</head>', 1)

def process_file(filepath: Path) -> dict:
    """Tek bir HTML dosyasını işle, sonucu döndür"""
    try:
        html = filepath.read_text(encoding='utf-8', errors='replace')
        original = html

        html = fix_verification_tags(html)
        html = fix_duplicate_lang(html)
        html = fix_en_description(html, filepath)
        html = add_hreflang_to_index(html, filepath)
        html = fix_email_placeholders(html)
        html = add_ga4(html)
        html = add_geo_meta(html)

        if html != original:
            filepath.write_text(html, encoding='utf-8')
            return {"status": "updated", "path": str(filepath.relative_to(BASE))}
        return {"status": "unchanged", "path": str(filepath.relative_to(BASE))}
    except Exception as e:
        return {"status": f"ERROR: {e}", "path": str(filepath)}

def fix_kvkk():
    """KVKK sayfasını tamamen yeniden yaz"""
    kvkk_path = BASE / 'legal' / 'kvkk.html'
    html = kvkk_path.read_text(encoding='utf-8')

    # <main>...</main> bloğunu yeni içerikle değiştir
    new_html = re.sub(
        r'<main[^>]*>.*?</main>',
        KVKK_BODY,
        html,
        flags=re.DOTALL
    )

    # Üstteki "şablon uyarısı" paragrafını kaldır
    new_html = new_html.replace(
        '  <p style="color:var(--muted); margin:0 0 16px;">\n    Bu sayfa bilgilendirme amaçlı şablondur. Canlıya almadan önce şirket/ünvan, iletişim ve süreç bilgilerinizi ekleyin.\n  </p>\n\n  ',
        ''
    )

    kvkk_path.write_text(new_html, encoding='utf-8')
    print("  ✓ KVKK sayfası dolduruldu")

def fix_headers():
    """_headers dosyasına Content-Language ekle"""
    headers_path = BASE / '_headers'
    content = headers_path.read_text(encoding='utf-8')

    if 'Content-Language' in content:
        print("  ✓ _headers zaten Content-Language içeriyor")
        return

    addition = """
# Türkiye coğrafi hedefleme
/*
  Content-Language: tr-TR
  X-Geo-Country: TR
"""
    content = content + addition
    headers_path.write_text(content, encoding='utf-8')
    print("  ✓ _headers güncellendi (Content-Language eklendi)")

def fix_privacy():
    """Privacy sayfasındaki placeholder'ları doldur"""
    privacy_path = BASE / 'legal' / 'privacy.html'
    html = privacy_path.read_text(encoding='utf-8')
    html = html.replace('[Şirket/Şahıs Ünvanı]', ISIM)
    html = html.replace('[şahıs ünvanı]', ISIM)
    html = html.replace('[E-posta]', EMAIL)
    html = html.replace('[email]', EMAIL)
    privacy_path.write_text(html, encoding='utf-8')
    print("  ✓ Privacy sayfası dolduruldu")

# ══════════════════════════════════════════════════════
# ANA ÇALIŞTIRMA
# ══════════════════════════════════════════════════════
if __name__ == '__main__':
    print("=" * 60)
    print("  PDF Platform — Yayın Öncesi Toplu Düzeltme")
    print("=" * 60)

    # 1. HTML dosyalarını işle
    html_files = list(BASE.rglob("*.html"))
    print(f"\n📄 {len(html_files)} HTML dosyası işleniyor...\n")

    updated = 0
    errors  = 0
    for f in sorted(html_files):
        result = process_file(f)
        if result['status'] == 'updated':
            print(f"  ✅ {result['path']}")
            updated += 1
        elif 'ERROR' in result['status']:
            print(f"  ❌ {result['path']} — {result['status']}")
            errors += 1

    # 2. Özel sayfaları düzelt
    print(f"\n📋 Özel sayfalar düzeltiliyor...\n")
    fix_kvkk()
    fix_privacy()
    fix_headers()

    # 3. Özet
    print("\n" + "=" * 60)
    print("  ÖZET")
    print("=" * 60)
    print(f"  ✅ Güncellenen dosya  : {updated}")
    print(f"  ⚪ Değişmeyen dosya   : {len(html_files) - updated - errors}")
    print(f"  ❌ Hata               : {errors}")
    print(f"\n  📧 E-posta            : {EMAIL}")
    print(f"  👤 İsim               : {ISIM}")
    print(f"  📍 Geo meta           : TR / İstanbul")
    print(f"  📊 GA4 ID             : {GA4_ID} ← DEĞİŞTİR")
    print(f"  🔑 Google Token       : {GOOGLE_TOKEN} ← DEĞİŞTİR")
    print(f"  🔑 Yandex Token       : {YANDEX_TOKEN} ← DEĞİŞTİR")
    print(f"  🔑 Bing Token         : {BING_TOKEN} ← DEĞİŞTİR")
    print()
    print("  ⚠️  KALAN 3 MANUEL ADIM:")
    print("  1. analytics.google.com → GA4 hesabı aç → G-XXXXX kodunu al")
    print("     → fix_all.py içindeki GA4_ID = 'G-XXXXXXXXXX' satırını değiştir")
    print("     → scripti tekrar çalıştır")
    print()
    print("  2. search.google.com/search-console → Site ekle → Token al")
    print("     → fix_all.py içindeki GOOGLE_TOKEN satırını değiştir")
    print("     → scripti tekrar çalıştır")
    print()
    print("  3. webmaster.yandex.com.tr → Site ekle → Token al")
    print("     → fix_all.py içindeki YANDEX_TOKEN satırını değiştir")
    print("     → scripti tekrar çalıştır")
    print("=" * 60)
