# Website Sales Motor Honda Soloraya — Mas Yusuf

Static SEO-oriented multi-page website with semantic HTML, custom CSS, native HTML FAQ details, internal SILO links, JSON-LD LocalBusiness, embedded Google Maps (lazy), and WhatsApp CTAs. No JavaScript needed for layout, navigation or SEO content.

## Pages

- `/`: homepage / Soloraya commercial landing page.
- `/wilayah/`: area hub and `/wilayah/{solo,klaten,sragen,karanganyar,sukoharjo,wonogiri,boyolali}/` city landing pages.
- `/pembelian-cash/` and `/kredit-motor-honda/`: commercial silo hubs.
- `/motor-honda/`: model hub and six supporting model pages.
- `/lokasi-dealer/`: address, hours, Google Maps embed.

## Deployment

**Live URL:** `https://marzuki46.github.io/dealer-honda-solo/`
(GitHub Project Pages from branch `main`, folder `/`.)

The site is already finalized for that URL: `deploy_config.py https://marzuki46.github.io/dealer-honda-solo/` has been applied, so canonical URLs, Open Graph/Twitter tags, repository-aware internal links, `sitemap.xml`, and `robots.txt` are in place.

If the final URL ever changes, run the script again **from a clean original copy** (or on this repo — it detects the previous base URL and rewrites canonicals, schema URLs, and link prefixes):

```sh
python deploy_config.py https://username.github.io/repository/
```

After deploying, submit `https://marzuki46.github.io/dealer-honda-solo/sitemap.xml` in Google Search Console. Note that for Project Pages, GitHub only reads `robots.txt` from the domain root (`https://marzuki46.github.io/robots.txt`), so the `robots.txt` inside this repository is informational; it does not block anything and the sitemap should be submitted manually.

## SEO & structured data notes

- Indexable pages: 19 (`index.html` pages only). `404.html` is `noindex,follow`, excluded from the sitemap, and its links use the repository prefix.
- Every index page: unique title (42–56 chars), unique meta description (123–149 chars), one H1, self-referencing canonical, `robots index,follow`, Open Graph + Twitter Card, and a 1200×630 `assets/og-image.png`.
- JSON-LD (`#seo-schema`):
  - Homepage: `WebSite`, `AutoDealer` (name, phone, address, geo, opening hours, area served, employee), `WebPage`, `FAQPage`.
  - Hub pages (`/wilayah/`, `/motor-honda/`): `CollectionPage` + `BreadcrumbList` + `ItemList`.
  - `/lokasi-dealer/`: `ContactPage` + `BreadcrumbList` (linked to the dealer entity).
  - Model, area, cash, and credit pages: `WebPage` + `BreadcrumbList`, plus `FAQPage` where the visible FAQ exists (15 pages).
- All WhatsApp CTAs use `wa.me/6281393547004` (0813-9354-7004). The developer footer link uses its own number (`6282213028718`).
- No JavaScript is needed for layout, navigation, or SEO content; CSS is one small local file, images are absent by design (only the SVG favicon and OG image), and the Google Maps iframe is lazy-loaded.
- No fake price/DP/payment amounts, reviews, inventory or approvals are promised.
- Area pages state that there is **one physical dealership** in Cemani, Grogol, Sukoharjo; other areas are served by consultations.
- Company identifiers and Honda marks are not used as trademarks/endorsements; sales info disclaimer included.
- Add verified unit photos with descriptive `alt` and local OTR price lists when available. Clarify dealership branding authorization with management.
- Product and area content should be enriched from actual delivery/service facts; the 7 area pages and 6 model pages currently share a strong template, so add unique local/model details over time to reduce near-duplicate risk.
- All CTA WhatsApp links go to Mas Yusuf. Footer developer link and WA are independent.
- The Google Maps embed is exactly from the request; external map can load third-party resources.

## User details

Sales: Mas Yusuf / `081393547004`.
Dealer: Jl. Sidomukti No.69, Cemani, Kec. Grogol, Kabupaten Sukoharjo, Jawa Tengah 57552.
Mon–Sun 08:00–17:00 WIB. WhatsApp messages can be sent 24 hours; response depends on availability.
Design: https://trimarzuki.my.id / https://juki.eu.org / `082213028718`.
