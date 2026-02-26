/*
  Programmatic SEO generator
  - Reads seo-data/*.json
  - Renders templates/*.html
  - Writes to public/seo/
  - Generates public/sitemap-seo.xml and updates public/sitemap.xml index

  Usage:
    SEO_BASE_URL=https://example.com node generate-seo.js
*/

const fs = require('fs');
const path = require('path');

const ROOT = __dirname;
const dataDir = path.join(ROOT, 'seo-data');
const tplDir  = path.join(ROOT, 'templates');
const outDir  = path.join(ROOT, 'public', 'seo');

function readJson(p) {
  return JSON.parse(fs.readFileSync(p, 'utf8'));
}

function safeMkdir(p) {
  fs.mkdirSync(p, { recursive: true });
}

function rmrf(p) {
  fs.rmSync(p, { recursive: true, force: true });
}

function loadTemplate(name) {
  return fs.readFileSync(path.join(tplDir, name), 'utf8');
}

function renderPartials(html, partials) {
  return html.replace(/\{\{>\s*([\w-]+)\s*\}\}/g, (_, key) => partials[key] ?? '');
}

function renderVars(html, data) {
  return html.replace(/\{\{([\w]+)\}\}/g, (_, key) => (data[key] ?? ''));
}

function escapeJsonLd(str) {
  return String(str).replace(/</g, '\\u003c');
}

function buildFaq(tool) {
  const faqs = [
    { q: `${tool.name} ücretsiz mi?`, a: 'Günde belirli bir kullanım ücretsizdir; daha fazlası için Pro paketler bulunur.' },
    { q: 'Dosyalarım saklanıyor mu?', a: 'Dosyalar işlem sonrası otomatik silinir. KVKK odaklı yaklaşım.' },
    { q: 'Hangi cihazlarda çalışır?', a: 'Mobil ve masaüstünde tarayıcı üzerinden çalışır.' },
  ];
  const faqHtml = faqs.map(f => `<details><summary>${f.q}</summary><p>${f.a}</p></details>`).join('\n');
  const schema = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": faqs.map(f => ({
      "@type": "Question",
      "name": f.q,
      "acceptedAnswer": { "@type": "Answer", "text": f.a }
    }))
  };
  return { faqHtml, faqSchema: escapeJsonLd(JSON.stringify(schema)) };
}

function writeFile(p, content) {
  safeMkdir(path.dirname(p));
  fs.writeFileSync(p, content, 'utf8');
}

function listHtmlLinks(items) {
  return items.map(i => `<li><a href="${i.href}">${i.label}</a></li>`).join('\n');
}

function nowIso() {
  return new Date().toISOString();
}

function makeSitemap(urls, baseUrl) {
  const lastmod = nowIso();
  const entries = urls.map(u => `  <url><loc>${baseUrl}${u}</loc><lastmod>${lastmod}</lastmod></url>`).join('\n');
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${entries}\n</urlset>\n`;
}

function upsertSitemapIndex(baseUrl) {
  const idxPath = path.join(ROOT, 'public', 'sitemap.xml');
  if (!fs.existsSync(idxPath)) return;
  let xml = fs.readFileSync(idxPath, 'utf8');
  const loc = `${baseUrl}/sitemap-seo.xml`;
  if (xml.includes(loc)) return; // already present

  // insert before closing tag
  const block = `  <sitemap>\n    <loc>${loc}</loc>\n    <lastmod>${nowIso()}</lastmod>\n  </sitemap>\n`;
  xml = xml.replace(/<\/sitemapindex>\s*$/m, `${block}</sitemapindex>`);
  fs.writeFileSync(idxPath, xml, 'utf8');
}

function main() {
  const site = readJson(path.join(dataDir, 'site.json'));
  const baseUrl = (process.env.SEO_BASE_URL || site.baseUrl || '').replace(/\/$/, '');
  if (!baseUrl) {
    console.error('Missing baseUrl. Set seo-data/site.json.baseUrl or SEO_BASE_URL');
    process.exit(1);
  }

  const tools = readJson(path.join(dataDir, 'tools.json'));
  const problems = readJson(path.join(dataDir, 'problem-rehberleri.json'));
  const guides = readJson(path.join(dataDir, 'genel-rehberler.json'));
  const comparisons = readJson(path.join(dataDir, 'karsilastirma.json'));

  const partials = {
    head: loadTemplate('_shared-head.html'),
    header: loadTemplate('_shared-header.html'),
    footer: loadTemplate('_shared-footer.html'),
  };

  const tToolLanding = loadTemplate('tool-landing.html');
  const tToolRehber  = loadTemplate('tool-rehber.html');
  const tToolSss     = loadTemplate('tool-sss.html');
  const tProblem     = loadTemplate('tool-problem.html');
  const tGuide       = loadTemplate('genel-rehber.html');
  const tComp        = loadTemplate('karsilastirma.html');

  rmrf(outDir);
  safeMkdir(outDir);

  const urls = [];

  // Index page for /seo/
  const seoIndex = `<!doctype html><html lang="tr"><head>${partials.head}<title>${site.siteName} Rehberler</title><meta name="description" content="PDF araçları rehberleri, SSS ve karşılaştırmalar."><link rel="canonical" href="${baseUrl}/seo/"></head><body>${partials.header}<main class="wrap"><section class="card"><h1>Rehberler</h1><p class="muted">Araç rehberleri, sık sorulan sorular ve karşılaştırmalar.</p></section><section class="card"><h2>Araçlar</h2><ul>${tools.map(t=>`<li><a href="/seo/tools/${t.slug}/">${t.name}</a></li>`).join('')}</ul></section><section class="card"><h2>Genel rehberler</h2><ul>${guides.map(g=>`<li><a href="/seo/rehberler/${g.slug}.html">${g.title}</a></li>`).join('')}</ul></section><section class="card"><h2>Karşılaştırmalar</h2><ul>${comparisons.map(c=>`<li><a href="/seo/karsilastirma/${c.slug}.html">${c.title}</a></li>`).join('')}</ul></section></main>${partials.footer}</body></html>`;
  writeFile(path.join(outDir, 'index.html'), seoIndex);
  urls.push('/seo/');

  // Tools: landing + rehber + sss
  tools.forEach(tool => {
    const base = path.join(outDir, 'tools', tool.slug);
    safeMkdir(base);

    const { faqHtml, faqSchema } = buildFaq(tool);

    // related links: problems + sss + rehber
    const rel = [
      { href: `/seo/tools/${tool.slug}/rehber.html`, label: `${tool.name} rehberi` },
      { href: `/seo/tools/${tool.slug}/sss.html`, label: `${tool.name} SSS` },
    ];

    const prob = problems.find(p => p.toolSlug === tool.slug);
    if (prob?.problems?.length) {
      prob.problems.forEach(p => rel.push({ href: `/seo/tools/${tool.slug}/problemler/${p.slug}.html`, label: p.title }));
    }

    const landingData = {
      ...tool,
      baseUrl,
      siteName: site.siteName,
      linksHtml: listHtmlLinks(rel),
    };

    const landingHtml = renderVars(renderPartials(tToolLanding, partials), landingData);
    writeFile(path.join(base, 'index.html'), landingHtml);
    urls.push(`/seo/tools/${tool.slug}/`);

    const rehberHtml = renderVars(renderPartials(tToolRehber, partials), { ...tool, baseUrl, siteName: site.siteName });
    writeFile(path.join(base, 'rehber.html'), rehberHtml);
    urls.push(`/seo/tools/${tool.slug}/rehber.html`);

    const sssHtml = renderVars(renderPartials(tToolSss, partials), { ...tool, baseUrl, siteName: site.siteName, faqHtml, faqSchema });
    writeFile(path.join(base, 'sss.html'), sssHtml);
    urls.push(`/seo/tools/${tool.slug}/sss.html`);

    // problems
    if (prob?.problems?.length) {
      prob.problems.forEach(p => {
        const html = renderVars(renderPartials(tProblem, partials), {
          ...p,
          baseUrl,
          siteName: site.siteName,
          toolSlug: tool.slug,
          toolHref: tool.toolHref,
        });
        writeFile(path.join(base, 'problemler', `${p.slug}.html`), html);
        urls.push(`/seo/tools/${tool.slug}/problemler/${p.slug}.html`);
      });
    }
  });

  // Guides
  guides.forEach(g => {
    const html = renderVars(renderPartials(tGuide, partials), { ...g, baseUrl, siteName: site.siteName });
    writeFile(path.join(outDir, 'rehberler', `${g.slug}.html`), html);
    urls.push(`/seo/rehberler/${g.slug}.html`);
  });

  // Comparisons
  comparisons.forEach(c => {
    const featuresList = (c.features || []).map(f => `<li>${f}</li>`).join('');
    const html = renderVars(renderPartials(tComp, partials), { ...c, baseUrl, siteName: site.siteName, featuresList });
    writeFile(path.join(outDir, 'karsilastirma', `${c.slug}.html`), html);
    urls.push(`/seo/karsilastirma/${c.slug}.html`);
  });

  // sitemap
  const sm = makeSitemap(urls, baseUrl);
  writeFile(path.join(ROOT, 'public', 'sitemap-seo.xml'), sm);
  upsertSitemapIndex(baseUrl);

  console.log(`✅ SEO generated: ${urls.length} URLs`);
}

main();
