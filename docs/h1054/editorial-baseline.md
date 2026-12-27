# Baseline editorial H-1054

**Draf untuk kalibrasi.** Dokumen ini menggabungkan riset DeepSeek V4.1 Flash Free, diakses lewat Orca Browser pada 26 Desember 2026, dengan aturan formula copywriting untuk skill Marketing. Berkas ini dibundel dari area draf Marketing dengan tautan internal relatif (SHA-256 sumber asli: `c540dc9b848f5b6f000d6db3ea1230d037244ed848553432f87a74e536268f34`).

## Aturan penulisan untuk skill Marketing

Planner mencatat intent, strategi, pembaca, tindakan yang berguna, formula utama, dan alasan pemilihan dalam brief. Writer menggunakan formula sebagai alur isi. Reviewer menilai kecocokannya dalam dimensi Intent dan Manfaat asli, serta memeriksa klaim dan bukti melalui dimensi Bukti.

| Formula | Urutan yang diperiksa | Kapan dipakai |
|---|---|---|
| AIDA | Attention → Interest → Desire → Action | Pengenalan dengan tindakan lanjutan yang relevan |
| PAS | Problem → Agitate → Solution | Masalah jelas, dampak proporsional tanpa mempermalukan, solusi praktis |
| FAB | Features → Advantages → Benefits | Penjelasan fitur dengan fungsi dan manfaat yang dapat dibuktikan |
| BAB | Before → After → Bridge | Panduan yang memperlihatkan kondisi sekarang, hasil realistis, dan langkah penghubung |
| PASTOR | Problem → Amplify → Solution → Testimony → Offer → Response | Artikel persuasif panjang atau sales page dengan bukti sosial terverifikasi dan penawaran jelas |
| ABT | And → But → Therefore | Panduan dengan satu titik balik: bangun konteks, jelaskan hambatan, lalu tarik langkah berikutnya |

Gunakan satu formula utama per artikel. Untuk checklist sewa simulasi, PAS adalah contoh pilihan. Mulai dari risiko melewatkan isi perjanjian, jelaskan dampaknya secara wajar, lalu beri checklist yang bisa dipakai. Pertahankan logika dan fakta lintas EN/BM/ZH. Lokalkan judul, ungkapan, dan tindakan penutup. Jika testimoni atau penawaran PASTOR belum siap, pilih formula yang prasyaratnya terpenuhi.

## Cara menggunakan baseline

- Lima URL di bagian 5 adalah rujukan kualitatif. Worker belum memberi skor numerik per artikel, dan ketiga versi PropertyGuru membahas topik yang berdekatan dengan cakupan berbeda.
- Rubrik asli memberi jangkar eksplisit untuk skor 1, 3, dan 5. Gunakan skor 2 bila kualitas sudah melewati jangkar 1 tetapi belum mencapai 3. Gunakan skor 4 bila seluruh jangkar 3 terpenuhi dengan sebagian ciri skor 5; untuk Bukti, semua klaim material harus dapat ditelusuri ke sumber yang sesuai. Catat alasan per dimensi dan gunakan nilai berbobot sebelum pembulatan untuk keputusan lulus.
- Simulasi 3,25 merupakan contoh gagal. Proyeksi 4,0 belum merupakan contoh lulus yang dinilai. Pasangan versi lulus dan bukti penilaiannya tercatat pada bagian fixture di bawah.
- Riset mengusulkan pemeriksaan manusia sebagai syarat editorial. Penerapannya pada pilot perlu diselaraskan dengan rencana yang sudah menyepakati voting tiga agen dan auto-publish berisiko rendah. Catat kontrol manual sebagai usulan sebelum menjadikannya aturan rilis.
- Pemetaan untuk seluruh katalog 46 strategi masih terbuka.

## Fixture lulus kalibrasi dan bukti editorial

[Checklist sewa PAS EN/BM/ZH-MY Simplified](../../tests/fixtures/h1054/rental_checklist_pas.md) menjadi pasangan lulus untuk simulasi gagal 3,25/5 pada bagian 8. Sidik SHA-256 versi fixture: `326fd48d80c6d4a40f4c7faed1067aa87c08a09c780b1b108366a9c09abb7276`.

| Pemeriksaan | Bukti |
|---|---|
| Intent dan formula | Penyewa di Malaysia yang akan menandatangani perjanjian. PAS memakai satu contoh hipotetis tentang noda sofa, lalu memberi tujuh langkah dan contoh pesan. |
| Skor | 4,20/5 pada penilaian REIN untuk versi bertautan sebelum revisi bahasa. Skor dimensi berurutan 5, 4, 4, 4, 4, 4. Revisi bahasa kemudian diterima dalam review awal AI. |
| Rujukan produk | [Panduan Pengguna Ruumi](https://ruumi.com.my/user-guide), bagian Rental Agreement, menampilkan Signing the Agreement dan Signed and Downloading. REIN memeriksa halaman via Orca Browser. Rujukan muncul pada langkah 7 di semua locale. |
| Tautan internal | [Pencarian properti Ruumi](https://ruumi.com.my/property) membuka halaman Find Rentals in Malaysia. REIN memeriksa halaman via Orca Browser. Ketiga CTA memakai tujuan yang sama dan anchor lokal. |
| Bukti dan batas klaim | Langkah checklist bisa diperiksa terhadap draf perjanjian, kondisi unit, inventori, dan resit. Contoh sofa bersifat hipotetis. Ketiga versi memuat batas nasihat hukum. Draf tidak memuat tarif atau klaim kesahan hukum. |
| Review BM Malaysia | MAYA lulus review awal AI pada versi BM yang dipertahankan. Referensi permintaan Orca: `msg_0a501064ca6d`. |
| Review ZH-MY Simplified | MAYA lulus review awal AI setelah koreksi langkah 3, 6, dan 7. Referensi permintaan Orca: `msg_fb147e2a1c14`. |
| Status rilis | Lulus untuk kalibrasi editorial. Sign-off penutur asli, review manusia, dan pemeriksaan metadata serta preview CMS masih terbuka. |

### Fixture lulus BAB · Checklist keluar rumah sewa

[Artikel lengkap EN/BM Malaysia/ZH-MY Simplified v2](examples/move-out-bab-v2/public-articles.md) ([catatan review internal](examples/move-out-bab-v2/internal-review-record.md)). OpenCode DeepSeek V4.1 Flash Free menulis draf dari brief H-1054 dengan formula BAB. Run `h1054-fdad43cad7f6` adalah asal brief. Artikel ini dihasilkan langsung di OpenCode.

| Bukti | Catatan |
|---|---|
| Versi | SHA-256 berkas: `ded158ca8b59d58be82c591e776a32fac4dabaa92a5600eb4be9872f7fb4a2f9`. SHA-256 isi publik yang diperiksa MAYA: `d47cea59f345ef80949322c2bdc450aef7d6e704c6728e5a97d05e9acda640a3`. |
| Review | MAYA menggunakan persona `independent_editorial_reviewer` dan rubrik H-1054. Referensi permintaan Orca: `msg_50da73e09c0a`. |
| Skor | EN **4,00/5** (4/4/4/4/4/4), BM **3,85/5** (4/4/4/3/4/4), ZH-MY **3,85/5** (4/4/4/3/4/4). Urutan: Intent, Bukti, Manfaat, Keterbacaan, SEO/GEO/AEO, Kesetaraan. Ketiganya lulus kalibrasi. |
| Koreksi dari v1 | HS03 tertangani. Foto akhir setelah pembersihan dan sebelum serah kunci, video opsional, konfirmasi tertulis dan lokasi serah terima setara di ketiga bahasa. |
| Sumber | MAYA memeriksa relevansi tautan panduan Ruumi (M1) dan pencarian properti (M2) terhadap ledger REIN, tanpa mengecek ulang URL secara langsung. |
| Status rilis | Belum siap. HS07 menunggu pemeriksaan fakta manusia. Paket CMS final dan digest, pratinjau metadata, ledger yang terikat ke versi final, sign-off native BM dan ZH-MY, voting independen 2 dari 3, dan otorisasi Publisher masih terbuka. |

### Contoh lulus v3 · Inventori PAS dan analisis biaya ABT

MAYA menilai kedua snapshot dengan persona `independent_editorial_reviewer`, rubrik H-1054, dan ledger Planner. Permintaan Orca `msg_f17133ce0925`, balasan `msg_7ff4b595c177`. Keenam versi bahasa lulus kalibrasi editorial AI.

| Artikel | SHA-256 naskah yang dinilai | EN | BM Malaysia | ZH-MY Simplified |
|---|---|---:|---:|---:|
| [Checklist inventori PAS v3](examples/move-in-inventory-pas-v3/public-articles.md) | `d0c49e9b0d0190a42395a1835f64f31b5856667f2c122f40d3486692a03ec0ec` | 4,00 | 3,85 | 4,00 |
| [Analisis biaya ABT v3](examples/rental-total-cost-abt-v3/public-articles.md) | `8cd71ee7db5c10a70394c799b2accf99018b7ff4ec53db7402636953f7e0853b` | 4,15 | 4,00 | 4,00 |

- **Inventori:** HS03 ditutup setelah instruksi pemeriksaan tandas, label Rental Agreement, dan contoh inventori diselaraskan. Catatan penerimaan dipisahkan dari persetujuan atas isi.
- **Biaya:** HS02 ditutup setelah generalisasi diganti dengan kesimpulan bersyarat. MAYA memeriksa bahwa biaya perjalanan RM80 menghasilkan seri pada skenario Rapid Bulanan dengan utilitas B RM205. Pada skenario My50 dengan utilitas B RM160, biaya perjalanan RM25 menghasilkan seri. Angka skenario bersifat hipotetis.
- **Asal draf:** penulisan langsung di OpenCode DeepSeek V4.1 Flash Free dengan brief Writer H-1054 (bukan run otomatis `DahlProvider`). Pemeriksaan otomatis offline dan perubahan editorial tercatat dalam [catatan review v3](examples/v3-internal-review-notes.md).
- **Status rilis:** belum siap. HS07, pemeriksaan sumber dan preview CMS final, sign-off native BM/ZH-MY, ledger yang terikat ke digest final, voting independen 2 dari 3, dan otorisasi Publisher masih terbuka.

### Revisi editorial pasca eksperimen · P01-A-editorial-v2 (Inventori PAS)

[Naskah publik P01-A-editorial-v2 (identik byte)](examples/p01-a-editorial-v2/public-articles.md) ([catatan review internal](examples/p01-a-editorial-v2/internal-review-record.md), [indeks contoh](examples/p01-a-editorial-v2/README.md)). Ini adalah **revisi editorial pasca eksperimen** atas Kondisi A (`outputs/P01-A-rerun.md`, SHA-256 `608bbd07f59a9d19045dc647a8ec0eb2d91ed39d2b4e0817da70889e1332f15b`), bukan run eksperimen baru, bukan run ulang model, dan bukan run otomatis `DahlProvider`. Raw trace, tangkapan browser mentah, dan berkas JSON ledger 65 KB tidak dibundel.

| Bukti | Catatan |
|---|---|
| Versi & SHA-256 | `30,759` byte; SHA-256 `d4c4e7fe456f29e6db03ef361a8aa2cbefd77c674a71a044f39b0ccb2fb4535b` (salinan identik byte dari `P01-A-editorial-v2.md`). |
| Review ulang MAYA | Referensi Orca `msg_157ed3587b36` dan `msg_26631f634af2`. Skor: EN **4,40/5**, BM Malaysia **4,40/5**, ZH-MY Simplified **4,40/5** (lulus kalibrasi AI pasca revisi). |
| Skor blind A/B asli (utuh) | Perbandingan blind eksternal MAYA (`msg_f04affb7fc4f` / `msg_5a75119c1baf`) tidak diubah: Kondisi A (`ruumi-arc`, label `Y`) EN **4,00**, BM **3,85**, ZH-MY **3,85** (`Revise`); Kondisi B (kontrol tanpa skill, label `X`) EN **3,25**, BM **3,25**, ZH-MY **3,25** (`Revise`). |
| Hard stop | **HS03 tertutup** (langkah 6 terbatas lokasi/akses stopcock dan panel elektrik tanpa uji fungsi; bacaan meter dikirim hanya bila diminta; langkah 4 larang uji kelengkapan rusak; ringkasan & langkah 10 selaras dokumen terpisah dalam folder sama). **HS07 tetap terbuka.** |
| Ledger portabel | E1 (`https://ruumi.com.my/user-guide`: `"Rental Agreement"`, `"Signing the Agreement"`, `"Signed and Downloading"`) dan E2 (`https://ruumi.com.my/property`: `"Find Rentals in Malaysia"`) diperiksa label produk via Orca Browser `2026-12-27` (cek baseline sebelumnya `2026-12-26`); E3 hipotetis; E4/E5 saran operasional ter-hedge. |
| Status rilis | **Belum siap.** HS07 (pemeriksaan fakta manusia), sign-off native BM/ZH-MY, verifikasi sumber dan preview CMS final, ledger terikat ke digest final, voting independen 2 dari 3, dan otorisasi Publisher masih terbuka. |

## 3. Rujukan primer terverifikasi

| Sumber primer | URL dan tanggal pembaruan | Kontribusi untuk baseline |
|---|---|---|
| Google Search Central — *Creating helpful, reliable, people-first content* | https://developers.google.com/search/docs/fundamentals/creating-helpful-content — 5 Oktober 2026 | Originalitas, kelengkapan, analisis bernilai, pertanyaan Who/How/Why, byline/keahlian, E-E-A-T, peringatan konten search-first dan produksi massal |
| Google Search Central — *Optimizing your website for generative AI features on Google Search* | https://developers.google.com/search/docs/fundamentals/ai-optimization-guide — 2 Desember 2026 | AEO/GEO pada dasarnya SEO; konten unik dan akurat; struktur untuk pembaca; Google menyatakan tidak membutuhkan `llms.txt`, schema khusus AI, atau “chunking” khusus; pengukuran melalui Search Console |
| Google Search Central — *Google Search's guidance on using generative AI content on your website* | https://developers.google.com/search/docs/fundamentals/using-gen-ai-content — 1 Desember 2026 | “It is critical to manually factcheck and review all AI-generated content”, termasuk title, meta description, structured data, dan alt text; pertimbangkan transparansi |
| Google Search Central — *Attribution and factuality in Search generative AI features* | https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality — 10 Desember 2026 | Pentingnya sumber jelas, latar penulis/situs, akurasi, pembaruan, dan tidak mengubah tanggal kecuali konten berubah substantif |
| Google Search Central — *Localized versions of your pages* | https://developers.google.com/search/docs/specialty/international/localized-versions — 21 September 2026 | `hreflang`, URL per bahasa, self-referencing, bidirectional, `x-default`; bahasa ditentukan dari konten terlihat |
| Google Search Central — *Managing multi-regional and multilingual sites* | https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites — 7 Desember 2026 | URL berbeda per bahasa, hindari redirect otomatis berbasis bahasa/IP, tampilkan pemilih bahasa, satu bahasa konsisten per halaman |
| Google Search Central — *Featured snippets* | https://support.google.com/webmasters/answer/6229325?hl=en — 10 Desember 2025 | Google menentukan snippet; tidak ada penanda khusus untuk “featured snippet” |
| W3C WAI — *Writing for Web Accessibility* | https://www.w3.org/WAI/tips/writing/ — diakses 26 Desember 2026 | Judul deskriptif, heading untuk struktur, teks tautan bermakna, penulisan ringkas dan jelas |
| W3C — *Web Content Accessibility Guidelines 2.2* | https://www.w3.org/TR/WCAG22/ — Rekomendasi 12 Desember 2024 | SC 3.1.5 Reading Level (AAA) sebagai inspirasi; bukan klaim kewajiban AA |
| Plain language guidelines | https://www.plainlanguage.gov/guidelines/ → redirect ke https://digital.gov/guides/plain-language — diakses 26 Desember 2026 | Prinsip bahasa jelas: pembaca sasaran, organisasi logis, kalimat ringkas, kata umum, tindakan jelas |
| DBP PRPM | https://prpm.dbp.gov.my/ — diakses 26 Desember 2026 | Rujukan resmi istilah BM seperti “sewa”, “penyewa”, “rumah sewa”; tidak mencakup padanan resmi ZH-Malaysia |
| LHDN — Stamp Duty FAQ / Act 378 / Garis Panduan | https://www.hasil.gov.my/en/duti-setem/soalan-lazim/ ; https://www.hasil.gov.my/wp-content/uploads/Stamp-Act-Act-378-online-version-as-at-1-January-2026.pdf ; https://www.hasil.gov.my/wp-content/uploads/garis-panduan-pengenaan-duti-setem-jadual-pertama-as-1949.pdf — diakses 26 Desember 2026 | Rujukan resmi untuk verifikasi lanjutan; teks PDF belum berhasil diekstrak sehingga angka berlaku belum diverifikasi penuh |

## 4. Temuan best practice

### 4.1 Intent dan orientasi pembaca **[S] + [U]**
- **[S]** Google menuntut konten people-first, orisinal, dan menjawab kebutuhan nyata, bukan sekadar memenuhi keyword.
- **[U]** Setiap artikel harus menetapkan satu pembaca, satu masalah, dan satu tahap keputusan. Judul, H1, excerpt, meta description, dan isi harus selaras. Jangan mengubah intent pencarian listing menjadi nasihat hukum hanya untuk memenuhi kuota.

### 4.2 Bukti, akurasi, dan kesegaran **[S] + [U]**
- **[S]** Google menegaskan seluruh konten hasil AI wajib difaktualisasi dan ditinjau manual, termasuk metadata, structured data, dan alt text. Tanggal pembaruan hanya boleh diubah bila ada perubahan substantif.
- **[U]** Gunakan **evidence ledger** internal per klaim penting: klaim, sumber primer, URL, tanggal akses, tanggal berlaku, yurisdiksi, dan nama reviewer. Angka wajib dihitung ulang. Bedakan:
  - kewajiban hukum/regulasi;
  - ketentuan kontrak yang dapat dinegosiasikan;
  - saran operasional.
- Klaim yang belum terverifikasi harus di-hedge atau dihapus, bukan ditulis sebagai kepastian.

### 4.3 Manfaat asli dan kedalaman praktis **[S] + [U]**
- **[S]** Konten perlu informasi orisinal, analisis, dan nilai tambah di luar ringkasan sumber lain.
- **[U]** Wujudkan nilai asli lewat checklist bersyarat, contoh perhitungan, skrip negosiasi, tabel keputusan, kesalahan umum, dan pengecualian. Hindari parafrase generik dari lima artikel lain.

### 4.4 Keterbacaan dan aksesibilitas **[S] + [U]**
- **[S]** W3C WAI menekankan judul deskriptif, heading yang bermakna, teks tautan yang jelas, dan penulisan ringkas. WCAG 2.2 SC 3.1.5 (AAA) memakai gambaran kemampuan membaca setingkat pendidikan menengah rendah atau suplemen; ini inspirasi, bukan klaim kewajiban AA.
- **[U]** Gunakan heading hierarkis, paragraf pendek, daftar untuk langkah, penjelasan istilah hukum/keuangan, dan “jawaban singkat” di awal bagian. Teks tautan harus menyebut sumbernya, misalnya “semak kadar dan prosedur semasa di laman rasmi LHDN”, bukan “klik di sini”.

### 4.5 SEO, GEO, dan AEO **[S] + [U]**
- **[S]** Google menyatakan AEO/GEO pada dasarnya adalah SEO. Tidak ada keharusan `llms.txt`, schema khusus AI, atau format penulisan khusus AI. Google menentukan featured snippet; tidak ada markup khusus untuk memaksa snippet.
- **[U]** Optimalkan untuk pemahaman mesin dan pembaca sekaligus:
  - jawaban ringkas dan mandiri di awal bagian;
  - H2 berupa pertanyaan nyata yang benar-benar dicari;
  - entitas dan istilah konsisten;
  - tabel/checklist yang dapat dikutip;
  - sitasi keluar ke sumber primer di bagian relevan;
  - structured data hanya bila akurat dan sesuai eligibilitas;
  - ukur performa melalui Search Console setelah terbit.
- Hindari keyword stuffing, membuat “versi khusus AI”, atau klaim ranking.

### 4.6 Kesetaraan multibahasa dan kelokalan **[S] + [U]**
- **[S]** Google menyarankan URL berbeda per bahasa, `hreflang` yang benar, tidak melakukan redirect otomatis berbasis bahasa/IP, menyediakan pemilih bahasa, dan satu bahasa konsisten per halaman. Bahasa dinilai dari konten terlihat.
- **[U]** Paket EN/BM Malaysia/ZH Malaysia harus setara dalam fakta, angka, langkah, peringatan, tabel, dan disclaimer. Terjemahan saja tidak cukup:
  - **BM Malaysia:** gunakan istilah resmi seperti “tuan rumah”, “penyewa”, “perjanjian sewa”, “duti setem”; rujuk PRPM.
  - **ZH Malaysia:** gunakan glosarium internal yang konsisten, misalnya “房东”, “租客”, “押金”, “租房合约”, “印花税”, “房地产经纪”; hindari code-switching tak perlu; pertahankan nama resmi lembaga seperti LHDN dan nama undang-undang.
  - Tidak ditemukan standar resmi tunggal istilah ZH-Malaysia untuk sewa rumah; karenanya reviewer penutur asli dan glosarium adalah kontrol wajib.
- Setiap locale membutuhkan URL sendiri dan `hreflang` timbal balik; setiap locale harus lulus review editorial sendiri.

## 5. Lima contoh artikel nyata

Semua diakses 26 Desember 2026 melalui Orca Browser.

| Artikel | Penulis dan tanggal | Kekuatan | Kelemahan untuk baseline |
|---|---|---|---|
| **PropertyGuru EN** — “Tenancy Agreement In Malaysia: 6 Things You Should Know!” — https://www.propertyguru.com.my/property-guides/malaysia-tenancy-agreement-9649 | PropertyGuru Editorial Team; diperbarui 1 Maret 2024; 13 menit | Struktur jelas: enam hal wajib, deposit, stamp duty, biaya, FAQ, disclaimer, tautan ke versi BM | Kadar duti setem lama (RM1/2/3 per RM250 di atas RM2.400), tabel biaya admin/legal lama, pengecualian pajak “YA 2018–2020”, klaim “only a lawyer can prepare and draft it” dan “not legally binding unless stamped” berlebihan; tanpa tautan primer |
| **PropertyGuru BM** — “6 Perkara Perjanjian Sewa Rumah di Malaysia Anda Wajib Tahu!” — https://www.propertyguru.com.my/bm/panduan-hartanah/panduan-download-surat-perjanjian-sewa-rumah-malaysia-14550 | PropertyGuru Editorial Team; dikemas kini 1 Maret 2024; 11 menit | Istilah lokal kuat: tuan rumah, penyewa, duti setem; struktur dan FAQ membantu | Register tidak konsisten (partikel “ni”, “tu”, “dah”, “tak”); typo “RM4000”; duplikasi baris tabel; data duti lama; klaim “belum dianggap sah ... selagi tak ada cop LHDN” berlebihan |
| **PropertyGuru ZH** — “大马租房子的10个步骤和5个前期费用” — URL panjang PropertyGuru ZH (`.../马来西亚租房子的步骤和前期费用-cn-58217`) | Shawn Ng; diperbarui 7 Juli 2023; 17 menit | Sepuluh langkah jelas, tabel biaya, disclaimer, alur calon penyewa lengkap | Banyak code-switching Inggris: “property agent”, “Tenancy Agreement”, “earnest deposit”, “Security Deposit”, “fully-furnished”; istilah 房东/屋主 dan 租客/tenant tidak konsisten; contoh duti RM48 (RM38+RM10) kemungkinan memakai aturan lama/salah; tanpa sitasi primer |
| **EdgeProp** — “Tenancy Agreements Malaysia: Simple Rental Guide” — https://www.edgeprop.my/guides/renting/tenancy-agreements-malaysia-simple-rental-guide | EdgeProp Guides Team; 9 Oktober 2026 | Paling mutakhir; mencakup lanskap hukum, klausa, deposit, perhitungan duti, e-Duti Setem 1 Januari 2026, TIN/FPX, sengketa, Distress Act 1951 | Klaim hukum keras tanpa tautan primer: “stamp is what gives the paper real legal force”, “distress ... up to 12 months of unpaid rent arrears”; byline tim, bukan kredensial individual; kadar dan prosedur tetap perlu verifikasi LHDN |
| **LawyerService.my** — “Residential Tenancy Agreement in Malaysia: A Complete Guide” — https://lawyerservice.my/residential-tenancy-agreement-in-malaysia-a-complete-guide/ | Hafidz; terbit 1 Desember 2026; 7 menit | Sangat jelas dan hati-hati; banyak hedging (“confirm ... with LHDN or solicitor”); disclaimer “not legal advice”; checklist dan contoh praktis; nuansa sengketa | Tanpa tautan/sitasi primer; bio penulis minim; situs berbasis lead generation; beberapa klaim umum berulang |

**Simpulan contoh:** Tidak ada satu pun yang lulus penuh rubrik ini. EdgeProp unggul dalam kebaruan, LawyerService unggul dalam kehati-hatian dan keterbacaan, sedangkan artikel PropertyGuru menunjukkan bahaya konten populer yang usang, tanpa sumber primer, dan tidak konsisten secara lokal.

**Kelengkapan locale dan URL persis lima artikel:**

| # | Judul | Locale | URL persis |
|---|---|---|---|
| 1 | Tenancy Agreement In Malaysia: 6 Things You Should Know! | EN | https://www.propertyguru.com.my/property-guides/malaysia-tenancy-agreement-9649 |
| 2 | 6 Perkara Perjanjian Sewa Rumah di Malaysia Anda Wajib Tahu! | BM Malaysia | https://www.propertyguru.com.my/bm/panduan-hartanah/panduan-download-surat-perjanjian-sewa-rumah-malaysia-14550 |
| 3 | 大马租房子的10个步骤和5个前期费用 | ZH Malaysia | https://www.propertyguru.com.my/zh/%E6%88%BF%E5%9C%B0%E4%BA%A7-%E6%8C%87%E5%8D%97/%E9%A9%AC%E6%9D%A5%E8%A5%BF%E4%BA%9A%E7%A7%9F%E6%88%BF%E5%AD%90%E7%9A%84%E6%AD%A5%E9%AA%A4%E5%92%8C%E5%89%8D%E6%9C%9F%E8%B4%B9%E7%94%A8-cn-58217 |
| 4 | Tenancy Agreements Malaysia: Simple Rental Guide | EN | https://www.edgeprop.my/guides/renting/tenancy-agreements-malaysia-simple-rental-guide |
| 5 | Residential Tenancy Agreement in Malaysia: A Complete Guide | EN | https://lawyerservice.my/residential-tenancy-agreement-in-malaysia-a-complete-guide/ |

**Status penilaian lima artikel:** semuanya **BELUM LULUS** baseline (tidak ada yang memenuhi ambang bukti dan hard stop). Skor numerik per artikel tidak dihitung dalam jawaban akhir asli; lihat bagian “Data yang tidak dapat dipulihkan”.

## 6. Rubrik operasional H-1054 — usulan **[U]**

Rubrik ini diturunkan dari prinsip sumber primer di atas, tetapi bobot, ambang, dan anchor penilaian adalah **usulan REIN**, bukan standar resmi Google atau W3C.

### 6.1 Dimensi dan anchor 1–5

Skor 2 dan 4 merupakan tingkat antara yang wajar dari anchor 1, 3, dan 5.

| Dimensi (bobot) | Skor 1 | Skor 3 | Skor 5 |
|---|---|---|---|
| **1. Intent dan kesesuaian janji (20%)** | Topik/janji tidak sesuai intent; judul menjebak; isi melenceng | Memenuhi intent utama; sebagian kecil bagian kurang relevan | Menjawab intent utama sejak pembuka; setiap bagian relevan; format sesuai tahap keputusan pembaca; berbeda jelas dari artikel lain |
| **2. Bukti, akurasi, kesegaran (25%)** | Klaim penting tanpa sumber/tanggal; ada fakta usang atau salah | Sumber primer untuk sebagian besar klaim penting; yurisdiksi dan tanggal berlaku disebut; masih ada 1–2 klaim yang perlu verifikasi | Setiap klaim/angka penting tertaut ke sumber primer resmi; tanggal berlaku dan batas hukum jelas; ketidakpastian ditulis hati-hati; sitasi berada di bagian relevan; review manusia tercatat |
| **3. Manfaat asli dan kedalaman praktis (15%)** | Ringkasan generik; tidak ada langkah, contoh, atau keputusan baru | Ada checklist/langkah/contoh yang membantu, tetapi sebagian masih umum | Ada bingkai keputusan, contoh terhitung, pengecualian, kesalahan umum, dan tindakan jelas; bukan kompilasi artikel lain |
| **4. Keterbacaan dan aksesibilitas (15%)** | Kalimat berbelit, istilah padat, heading tidak bermakna, struktur kacau | Umumnya jelas dan konsisten; beberapa kalimat/istilah masih perlu disederhanakan | Judul deskriptif; heading hierarkis; kalimat pendek; istilah dijelaskan; daftar untuk langkah; tautan bermakna; glosarium bila perlu; teruji pada pembaca sasaran |
| **5. SEO/GEO/AEO dan struktur informasi (15%)** | Judul/meta tidak cocok; keyword stuffing; tanpa struktur; pertanyaan pembaca tidak terjawab | Intent cocok; title/H1/meta selaras; ada ringkasan/FAQ; struktur bersih, tetapi entitas, sitasi, atau peluang kutipan belum dioptimalkan | Intent cocok; jawaban ringkas di awal bagian; H2 berupa pertanyaan nyata; entitas/istilah konsisten; tabel/checklist dapat dikutip; sitasi ke sumber primer; metadata akurat; tanpa taktik AI yang tidak didukung Google |
| **6. Kesetaraan multibahasa dan kelokalan (10%)**\* | Ada locale hilang; fakta berbeda; terjemahan mentah | Semua locale lengkap; fakta inti sama; istilah lokal/register belum sepenuhnya konsisten | Semua locale setara fakta, cakupan, angka, langkah, dan disclaimer; istilah lokal konsisten (BM resmi; ZH-MY lazim); tidak ada code-switching tak perlu; nama resmi dipertahankan; reviewer native dan glosarium mencatat keputusan |

\* Dimensi 6 hanya berlaku untuk paket multibahasa. Untuk artikel satu bahasa, skor akhir dihitung ulang dari lima dimensi inti dengan total bobot 100%. Untuk paket multibahasa, setiap locale tetap harus lulus pemeriksaan akurasi dan editorial sendiri, bukan hanya rata-rata paket.

### 6.2 Bobot dan agregasi

- Bobot dimensi: Intent 20%; Bukti 25%; Manfaat asli 15%; Keterbacaan 15%; SEO/GEO/AEO 15%; Kesetaraan multibahasa 10% (khusus paket multibahasa).
- Skor dibulatkan dari penilaian 1–5 per dimensi; skor berbobot = jumlah (`skor dimensi × bobot`).
- Untuk artikel satu bahasa: dimensi 6 dikeluarkan dan bobot lima dimensi inti dinormalisasi ulang ke total 100% (20/90, 25/90, 15/90, 15/90, 15/90).
- Untuk paket multibahasa: setiap locale harus lulus pemeriksaan akurasi dan editorial sendiri.

### 6.3 Ambang lulus **[U]**

Artikel dinyatakan **LULUS** hanya jika seluruh syarat terpenuhi:

1. Skor berbobot **≥ 3,5 dari 5**.
2. Tidak ada dimensi inti dengan skor **< 3**.
3. Dimensi **Bukti, akurasi, kesegaran ≥ 4**.
4. Tidak ada **hard stop** yang masih terbuka.
5. Untuk paket multibahasa: dimensi kesetaraan **≥ 3**, setiap locale lengkap, dan ada sign-off reviewer BM serta ZH-MY.
6. Review manusia dan evidence ledger tercatat.

Skor 3,49 atau dimensi Bukti 3 tetap **BELUM LULUS**, walaupun rata-rata dimensi lain tinggi.

## 7. Hard stop rilis **[U]**

Berlaku sebagai pemblokir mutlak, apa pun skor rubriknya:

1. Klaim hukum, pajak, biaya, finansial, kesehatan, atau keselamatan yang material belum diverifikasi ke sumber primer resmi pada tanggal berlaku.
2. Pernyataan berlebihan seperti “pasti”, “satu-satunya”, “dijamin”, “sah tanpa syarat”, “harus”, atau “tidak sah sama sekali” tanpa dasar sumber yang memadai.
3. Fakta, angka, langkah, tabel, atau disclaimer berbeda antar-locale.
4. Locale wajib hilang, placeholder belum diisi, karakter rusak (`�`), atau komentar/kode internal bocor ke konten publik.
5. Plagiarisme, salinan tanpa atribusi, atau nilai tambah tidak jelas.
6. Sumber, kutipan, data, testimoni, atau gambar dikarang; tautan sumber rusak atau hanya mengarah ke homepage untuk klaim spesifik.
7. Konten hasil AI belum melewati pemeriksaan fakta manual, termasuk title, meta description, structured data, dan alt text.
8. Klaim “sudah tervalidasi” yang hanya didasarkan pada `validate`/`validate-delivery` engine, padahal engine tidak memverifikasi fakta.
9. Saran hukum/finansial personal tanpa disclaimer dan batas lingkup, atau saran berbahaya.
10. Konten yang sengaja mengorbankan akurasi demi SEO, keyword stuffing, atau membuat halaman versi khusus mesin AI yang tidak didukung kebijakan Google.

## 8. Contoh penilaian artikel baru berisiko rendah: checklist sewa properti Malaysia

Ini adalah **simulasi penilaian formatif**, bukan artikel yang sudah terbit.

**Spesifikasi hipotetis:**
- **EN:** “Tenancy Agreement Checklist in Malaysia: 10 Things to Check Before You Sign”
- **BM:** “Senarai Semak Perjanjian Sewa Rumah di Malaysia: 10 Perkara Sebelum Tandatangan”
- **ZH:** “马来西亚租房合约签署前检查清单：10个要确认的事项”
- **Pembaca:** penyewa pertama kali di Malaysia.
- **Lingkup:** dokumen, identitas pihak, deposit, inventori, utiliti, pembaikan, proses setem, penyelesaian pertikaian, disclaimer “bukan nasihat hukum”.
- **Klaim kadar duti setem dalam draf:** belum diverifikasi ke dokumen primer LHDN.

### 8.1 Skor sementara

| Dimensi | Skor | Temuan dan bukti dalam draf | Perbaikan wajib |
|---|---:|---|---|
| Intent dan kesesuaian janji | 4 | Judul dan pembuka cocok dengan keputusan “sebelum tandatangan”; alur checklist relevan | Tambahkan “Untuk siapa panduan ini” dan batas “bukan nasihat hukum” di awal |
| Bukti, akurasi, kesegaran | 2 | Draf memakai kadar duti dari artikel sekunder; klaim “duti setem menjadikan perjanjian sah dari segi undang-undang” terlalu keras; belum ada tautan ke LHDN | Verifikasi ulang ke laman/PDF LHDN terkini atau hapus angka spesifik; ganti klaim keras dengan rumusan hati-hati; tautkan sumber primer di bagian perhitungan; catat tanggal akses dan reviewer |
| Manfaat asli dan kedalaman praktis | 3 | Checklist dasarnya berguna, tetapi masih dekat dengan artikel umum | Tambahkan contoh borang inventori bersyarat, skrip negosiasi klausa pembaikan, dan kotak “kesilapan biasa” |
| Keterbacaan dan aksesibilitas | 4 | Heading dan daftar jelas; beberapa kalimat panjang | Pendekkan kalimat; pastikan tautan bermakna; tambahkan glosarium “duti setem”, “indemniti”, “deposit” |
| SEO/GEO/AEO | 4 | Title/H1/meta selaras; ada FAQ | Tambahkan jawaban ringkas di awal tiap bagian; pakai pertanyaan nyata sebagai H2; jangan tambah schema yang tidak akurat |
| Kesetaraan multibahasa dan kelokalan | 3 | EN dan BM setara; ZH mencampur “property agent”, “Tenancy Agreement”, “Security Deposit”; istilah 房东/屋主 dan 租客/tenant belum konsisten | Buat glosarium ZH-MY; seragamkan 房东、租客、押金、租房合约、印花税、房地产经纪; reviewer native ZH dan BM |
| **Skor berbobot** | **3,25** | **BELUM LULUS** — di bawah 3,5; dimensi Bukti < 4; hard stop belum bersih | Perbaiki bukti dan klaim lebih dahulu |

Perhitungan breakdown 3,25: `(4×0,20) + (2×0,25) + (3×0,15) + (4×0,15) + (4×0,15) + (3×0,10) = 0,80 + 0,50 + 0,45 + 0,60 + 0,60 + 0,30 = 3,25`.

### 8.2 Contoh kalimat yang perlu diperbaiki

| Draf bermasalah (hipotetis) | Masalah | Perbaikan arah |
|---|---|---|
| “Kadar duti setem 2026 ialah RM1 bagi setiap RM250 sewa tahunan.” | Angka belum diverifikasi ke sumber primer | “Duti setem dikira berdasarkan sewa tahunan. Semak kadar dan tarikh berkuat kuasa semasa di laman rasmi LHDN sebelum menandatangani.” |
| “Perjanjian sewa hanya sah selepas dicop LHDN.” | Klaim hukum berlebihan dan tidak akurat sebagai pernyataan mutlak | “Perjanjian sewa yang tidak dicop boleh menjejaskan penerimaan sebagai bukti di mahkamah. Semak prosedur dan kesan semasa dengan LHDN atau peguam anda.” |
| “在property agent见证下签Tenancy Agreement并支付Security Deposit。” | Code-switching dan istilah tidak konsisten | “在房地产经纪见证下签署租房合约，并支付押金。” Nama resmi seperti LHDN atau e-Duti Setem boleh dipertahankan dengan penjelasan singkat |
| “Ini satu-satunya senarai semak yang anda perlukan.” | Klaim “satu-satunya” tanpa dasar | “Gunakan senarai semak ini sebagai panduan awal, kemudian semak perjanjian anda sendiri dan dapatkan nasihat profesional bila perlu.” |

### 8.3 Syarat sebelum artikel boleh lulus

1. Verifikasi kadar/prosedur setem ke sumber primer LHDN terkini secara manual; bila tidak dapat diverifikasi, hapus angka dan gunakan arahan rujukan yang aman.
2. Ganti semua klaim hukum berlebihan dengan rumusan yang dibatasi sumber dan tambahkan disclaimer “bukan nasihat hukum”.
3. Tambahkan tautan sumber primer di bagian yang relevan dan catat tanggal akses.
4. Seragamkan istilah BM dan ZH-MY dengan glosarium serta sign-off reviewer native.
5. Perkuat nilai asli lewat contoh inventori, skrip negosiasi, dan daftar kesilapan biasa.
6. Perbaiki keterbacaan, metadata, dan FAQ; pastikan tidak ada schema/alt text yang tidak akurat.
7. Setelah perbaikan dan verifikasi, proyeksi skor menjadi sekitar **4,0/5** dan baru dapat dipertimbangkan lulus—dengan syarat hard stop benar-benar ditutup.

## 9. Batas penerapan pada artefak nonartikel dari katalog 46 strategi

Pencarian lokal read-only atas frasa **“46 strategi”**, **“46 strategy”**, **“H-1054”**, dan **“Article Engine”** di area kerja yang relevan tidak menemukan katalog tersebut. Karena itu: **jangan mengarang daftar 46 strategi**. Catat sebagai celah konteks.

Batas generik yang dapat dipakai sementara:

| Jenis artefak | Penerapan rubrik artikel |
|---|---|
| Panduan panjang, pillar page, FAQ mendalam, artikel daftar, artikel perbandingan | Dapat memakai rubrik ini dengan penyesuaian kecil pada dimensi format dan intent |
| Landing page, halaman produk, deskripsi listing, email, caption media sosial, skrip video pendek, kalkulator | **Tidak dinilai penuh** dengan rubrik artikel; dimensi Bukti, aksesibilitas, kesetaraan bahasa, dan hard stop tetap berlaku, tetapi anchor intent, struktur, dan “nilai asli” perlu rubrik terpisah |
| Metadata, structured data, alt text, cuplikan FAQ | Hanya aspek akurasi/konsistensi bukti dan kesetaraan bahasa yang berlaku; jangan memaksakan rubrik artikel penuh |
| Materi berisiko tinggi atau layout transaksional | Wajib eskalasi ke pemilik strategi terkait sebelum memakai rubrik ini |

Prinsip universal yang tetap berlaku untuk semua artefak: akurasi/verifikasi, tidak mengarang, bukti yang dapat dilacak, aksesibilitas, kesetaraan locale, dan hard stop rilis. Koordinator perlu menyediakan katalog 46 strategi atau pemetaan strategi-ke-artefak sebelum tim mengklaim cakupan penuh.

## 10. Celah bukti dan batasan

1. **Kadar duti setem 2026:** PDF LHDN tidak terekstrak via Orca Browser. Angka dari sumber sekunder seperti EdgeProp tidak dijadikan fakta pasti; wajib diverifikasi manual ke LHDN.
2. **Istilah ZH-Malaysia:** belum ditemukan standar resmi tunggal; perlu glosarium internal dan reviewer penutur asli.
3. **Katalog 46 strategi:** tidak ditemukan di pencarian lokal; batas penerapan nonartikel baru bersifat generik.
4. **Pengukuran SEO/GEO:** belum ada data Search Console atau performa nyata; klaim ranking tidak diberikan.
5. **Rubrik:** bobot dan ambang adalah usulan yang perlu dikalibrasi dengan pemilik H-1054; belum diuji pada batch engine nyata.
6. **Sumber sekunder:** artikel contoh dapat berubah setelah tanggal akses; temuan di atas mencerminkan isi yang dibaca pada 26 Desember 2026.

**Kesimpulan:** Baseline yang aman harus menempatkan bukti dan verifikasi manusia sebagai syarat utama, bukan pelengkap SEO. Ciri khas Ruumi Article Engine—`validate` dan `validate-delivery` hanya memeriksa konsistensi—harus diimbangi evidence ledger, reviewer native, dan hard stop rilis sebelum publikasi.
