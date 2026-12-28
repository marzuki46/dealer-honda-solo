# Sales Motor Honda Soloraya — Mas Yusuf (v2.0)

Website HTML/CSS statis, responsive, content-first. Konten dan tampilan tidak membutuhkan JavaScript; satu skrip kecil `assets/nav.js` hanya menggerakkan menu hamburger mobile dengan progressive enhancement (tanpa JS, tautan menu tetap tampil sebagai grid). Tersedia 20 halaman indexable serta satu 404 utility noindex. Seluruh halaman indexable berisi minimal 900 kata editorial berdasarkan QA (lihat seo/qa-report.txt). Seluruh link lokal relatif sehingga dapat dijalankan pada root domain maupun GitHub Project Pages.

## Cara publish paling mudah (disarankan): GitHub Actions

1. Ekstrak ZIP. Pindahkan **seluruh isi** ke root repository GitHub, termasuk folder tersembunyi .github dan file .nojekyll. Gunakan branch main.
2. Di GitHub buka Settings → Pages → Build and deployment → Source: **GitHub Actions**.
3. Push ke main, atau jalankan workflow "Deploy static website to GitHub Pages" dari tab Actions.
4. Workflow resmi menggunakan configure-pages untuk memperoleh base_url dan menyiapkan HTML production di _site. Canonical, OG URL/image, JSON-LD URL/ID, sitemap.xml, robots.txt dan URL beranda pada 404 otomatis menggunakan URL final. Workflow mempublikasikan hanya file website, bukan dokumen pengembangan dan riset.
5. Setelah berhasil, buka website dan sitemap.xml melalui URL publik dan submit ke Search Console. Gunakan URL prefix property (terutama project repository path) jika tidak punya akses verifikasi domain. Pada Project Pages, robots.txt di subpath bukan file robots.txt root origin; tetap submit sitemap melalui Search Console.

Dokumentasi GitHub: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages

## Alternatif: branch deployment / hosting statis

Pada salinan bersih, jalankan:

    python tools/configure.py https://USERNAME.github.io/NAMA-REPO/ --output _site

Atau custom domain:

    python tools/configure.py https://domain-anda.com/ --output _site

Publikasikan **isi _site** ke root repo atau direktori hosting pilihan; jangan upload folder _site sebagai subfolder bila ingin URL root. Pengaktifan Pages melalui branch dilakukan dari Settings → Pages → Deploy from a branch → main / root. Alternatifnya, jalankan python tools/configure.py URL --in-place pada salinan bersih, lalu upload semua file website yang telah dikonfigurasi. Jangan mengganti URL produksi pada salinan yang sudah difinalisasi; kembali ke salinan sumber relatif. Default ZIP belum berisi canonical/sitemap dengan domain palsu. Tidak ada placeholder SEO yang akan menjadi URL publik jika memakai workflow.

## Preview lokal

    python -m http.server 8080

Buka http://localhost:8080/. Gunakan server lokal agar path folder index.html ditangani seperti hosting (double-click file index.html tidak setara dengan server). Tidak diperlukan npm, PHP, database, atau JS framework. Google Maps menggunakan iframe lazy dari alamat yang diberikan.

## Halaman dan struktur SILO

- Beranda: motor Honda Soloraya → hub wilayah, katalog, cash, kredit, kontak.
- wilayah/ → solo/, klaten/, sragen/, karanganyar/, sukoharjo/, wonogiri/, boyolali/. Setiap child kembali ke hub dan menuju produk lokal relevan.
- motor-honda/ → beat/, scoopy/, vario-125/, vario-160/, pcx/, supra-x/, cbr/. Masing-masing child kembali ke katalog, produk pembanding, wilayah dengan relevansi, cash dan kredit.
- pembelian-cash/, kredit-motor-honda/: hub transaksi untuk semua wilayah.
- lokasi-dealer/: alamat, jam operasional dan peta.
- 404.html utility noindex, bukan landing page.

Fitur SEO: satu H1, title/description unik, lang=id, author, tanggal diperbarui terlihat (`article-meta`), breadcrumb, sitemap dengan `lastmod`, llms.txt, JSON-LD AutoDealer/LocalBusiness + Person + WebSite + WebPage/CollectionPage/ContactPage + FAQPage yang sesuai FAQ terlihat; Service pada wilayah, cash dan kredit; Product pada halaman model; ItemList pada hub; BreadcrumbList pada halaman di bawah beranda.

Pembaruan SEO v2.1:
- Open Graph lengkap: `og:site_name`, `og:locale`, `og:image` 1200×630 JPEG per halaman, `og:image:type/width/height/alt`; Twitter Card lengkap (`twitter:title/description/image/image:alt`).
- Structured data diperkaya: `AutoDealer` + `LocalBusiness`, `image`, `logo`, `geo`, `hasMap`, `currenciesAccepted`, `employee`/`Person` Mas Yusuf, `datePublished`/`dateModified`, `primaryImageOfPage`, `author`; Product memakai `image` ganda dan `item` untuk ListItem.
- Gambar responsif: varian WebP 480/800/1200px + `srcset`/`sizes`, alt lebih deskriptif; gambar OG dan logo dibuat oleh `tools/source/make_assets.py`.
- `configure.py` mengubah semua URL relatif di JSON-LD (termasuk array `image`), memverifikasi file gambar sosial ada, dan menolak output dengan URL relatif tersisa.
- Navigasi mobile: tombol hamburger 48×48px di bawah 720px, panel menu dropdown dengan target sentuh minimal 48px, tombol WhatsApp penuh, status aktif tidak hanya lewat warna, fokus keyboard terlihat, Escape/klik luar menutup menu, dan `prefers-reduced-motion` dihormati; breakpoint ≥721px tetap menampilkan navigasi horizontal. Tanpa JavaScript, tautan menu tetap tampil sebagai grid (progressive enhancement).
- Google Tag Manager `GTM-W2R7Q94F`: skrip `gtm.js` asinkron + inisialisasi `window.dataLayer`/`gtag` di `<head>` seluruh 20 halaman indexable dan 404 (sumber: `GTM_HEAD` di `build.py`). Ini request pihak ketiga yang dapat memengaruhi skor performa dan memerlukan pemberitahuan privasi/cookie sesuai kebijakan yang berlaku.
- Verifikasi Google Search Console: `<meta name="google-site-verification" content="ZPu36xzNsaAJ5hO6p4DUAMT2NjtA0fvmGnyfibw-B1U">` dipasang di `<head>` seluruh 20 halaman indexable melalui `build.py`.
- Product tetap tanpa Offers/Review palsu, schema tidak menjamin rich result. Hanya satu alamat fisik dealer. Target keyword lokal di halaman wilayah dan model, bukan 49 landing page kombinasi yang serupa.

## Edit konten dan media

Seluruh HTML bisa diedit secara langsung. Untuk regenerasi yang konsisten, data sumber tersedia dalam tools/source (cities.py, models.py, hubs.py, depth.py). Urutan regenerasi:

    python tools/source/make_assets.py
    python tools/source/build.py
    python tools/configure.py https://USERNAME.github.io/NAMA-REPO/ --output _site

`make_assets.py` membuat varian WebP di assets/img, logo 512×512 di assets/logo.png, dan 20 gambar OG 1200×630 di assets/og. `build.py` menimpa HTML, llms.txt, 404.html, dan seo/page-keyword-map.csv; simpan perubahan manual terlebih dahulu. Tanggal konten ada di `UPDATED_ISO`/`UPDATED_TEXT` (tools/source/build.py) dan `CONTENT_UPDATED` (tools/configure.py); samakan ketiganya saat memperbarui konten. CSS di assets/style.css; perilaku menu hamburger di assets/nav.js; gambar lokal WebP di assets/img. Jangan ubah nama file tanpa memperbarui sumber.

**Informasi penting sebelum publish:**
- Pastikan hak penggunaan materi produk Honda dari PT Astra Honda Motor (lihat seo/photo-sources.json). Foto AHM disertakan sebagai referensi materi penjualan, izin publikasi tidak diverifikasi. Jika belum mendapat izin, ganti aset dengan foto milik dealer sendiri yang sah dan update keterangan. Foto CBR150R ABS 2021 berasal dari Wikimedia Commons, Chanokchon, CC BY-SA 4.0 dan telah diperkecil/diubah format WebP. Foto referensi tidak menunjukkan unit stok, tidak menunjukkan lokasi showroom, dan tidak menjamin warna/generasi tersedia.
- Harga lokal, DP, cicilan, promo, ketersediaan, pengantaran, test ride, lembaga pembiayaan dan waktu administrasi harus dikonfirmasi. Tidak dibuat klaim palsu.
- Sesuaikan nama dealer yang tertera di dokumen resmi bila ingin mencantumkannya sebagai identitas brand bisnis. Peta dari user menampilkan Nagamas Cemani Grogol. Website tidak diklaim sebagai situs resmi AHM.
- Semua CTA sales: WA 081393547004 (format wa.me: 6281393547004), pesan dimulai **Halo mas Juki Yusuf,** dengan konteks halaman. Nama di tampilan adalah Mas Yusuf. WA developer 082213028718 terpisah.
- Showroom: Jl. Sidomukti No.69, Cemani, Kec. Grogol, Kabupaten Sukoharjo, Jawa Tengah 57552. Senin–Minggu 08.00–17.00 WIB; pesan sales melalui WhatsApp 24 jam, respons sesuai ketersediaan.
- Website design by Trimarzuki.my.id — juki.eu.org — WA: 082213028718.

## QA dan SEO

seo/page-keyword-map.csv: pemetaan keyword, semantic terms, intent, title, description, H1 dan schema semua halaman.
seo/keyword-model-wilayah.csv: 49 pengecekan nama model × wilayah tanpa modifier harga (Ubersuggest Indonesia, bahasa Indonesia, 28 Desember 2026).
seo/keyword-research.md: interpretasi hasil, perbandingan dengan riset harga sebelumnya, dan strategi SILO.
seo/photo-sources.json: sumber, atribusi, lisensi jika diketahui.
seo/qa-report.txt: word count, link, gambar, schema JSON parse, dan pengujian kemiripan tekstual.

Klaim peringkat/traffic, nilai Core Web Vitals dan hasil deployment tidak dijanjikan sebelum website publik diukur.
