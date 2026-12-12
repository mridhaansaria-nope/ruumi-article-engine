# Workflow editorial Ruumi: dari CSV sampai ZIP

Ini prosedur produksi yang biasa digunakan operator/agent. Tidak semua tahap merupakan fitur otomatis engine. Jangan menyatakan sebuah tahap selesai tanpa memeriksa hasilnya.

## 1. Brief dan pemilihan keyword

1. Baca CSV keyword aktual; pertahankan provenance baris. Jangan mengarang volume pencarian.
2. Primary dan supporting keyword harus benar-benar terdapat dalam CSV jika brief mensyaratkannya. Buang variasi noise, salah lokasi, dan intent yang tidak relevan.
3. Periksa intent hasil pencarian. Keyword mencari rumah/listing jangan dipaksa menjadi artikel tips untuk landlord.
4. Bandingkan dengan artikel terdahulu; cegah artikel kembar atau kanibalisasi intent.
5. Ajukan kandidat untuk review user: primary keyword, judul, audiens, kategori, format, masalah dan pembeda.
6. Variasikan format: checklist, FAQ, template komunikasi, worked example, troubleshooting, skenario dan SOP. Skenario harus ditandai hipotetis, bukan kisah pelanggan asli.
7. Tunggu persetujuan sebelum menjalankan batch berbayar. Jumlah target tidak menghalalkan pengisian dengan keyword bising.

Audiens (landlord/agent/tenant), kategori topik, dan format adalah dimensi berbeda. Kategori usulan yang biasa dipakai: Strategi Pendapatan Sewa; Pemasaran & Listing; Operasional Properti; Pengurusan Penyewa; Amalan Profesional Ejen. Ini **bukan** daftar kategori CMS terverifikasi.

## 2. Persetujuan dan generasi artikel

Simpan per batch di direktori privat `runs/<batch>/`:

```text
briefs.json
approved.csv
allowlist.json
output/checkpoint.jsonl
output/articles.json
```

Ikuti [CLI](CLI.md). Artikel dibuat melalui SEO engine, **Gemini hanya untuk ilustrasi**. Model provider, endpoint dan batas retry dicatat tanpa key. Jangan menjalankan dua worker pada output atau tab browser yang sama.

Jika menggunakan subagent, kirim folder batch, scope, kontrak output dan larangan akses secret dengan jelas. Respons akhir agent atau status `completed` pada harness bukan bukti hasil engine; periksa event checkpoint dan file. Jika agent melenceng, hentikan delegasi dan ambil alih tanpa menggandakan pekerjaan.

## 3. Review editorial wajib

- Semua locale lengkap dan setara; jangan memakai hitungan kata whitespace untuk membandingkan Mandarin dengan Inggris.
- Primary keyword utuh pada judul bahasa asal dan slug; bahasa lain memakai padanan natural. Hindari penjejalan keyword atau slug berulang seperti `balik-balik`.
- Judul, H1, excerpt dan metadata konsisten. Meta title ditulis ringkas, bukan dipotong `[:60]` di tengah kata. Meta description spesifik, bukan satu kalimat generik untuk semua artikel.
- Jangan menyisipkan catatan internal seperti “engine draft salah” ke artikel publik.
- Hitung ulang setiap angka secara independen. Definisikan biaya agar maintenance reserve dan service charge tidak dihitung dua kali; pertahankan asumsi antar-skenario.
- Verifikasi klaim hukum, pajak dan fee terhadap sumber resmi terkini. Jangan menyalin tarif model tanpa cek tanggal berlaku. Bedakan kewajiban kontrak, aturan wajib dan saran operasional.
- Keselamatan mendahului approval biaya: bahaya gas/listrik bukan urusan rutin. Jangan memberi instruksi DIY berisiko atau meminta penghuni menunggu balasan landlord saat bahaya segera.
- Jangan mengasumsikan tribunal tertentu berwenang menangani semua sengketa sewa.
- KYC bukan financial/criminal background check. Hindari klaim produk yang tidak terbukti, testimoni palsu, ranking atau hasil terjamin.
- Untuk data pemohon: minimisasi data, tujuan jelas, consent yang sesuai, akses terbatas dan masa simpan perlu dijelaskan.
- Review bahasa BM dan ZH, termasuk karakter rusak `�`, istilah terjemahan janggal dan bagian yang hilang.

Sumber awal: Ruumi `/user-guide`, `/faq`, `/price-estimate`; LHDN untuk duti; LPPEH untuk praktik/fee agent; PDP untuk privasi; BOMBA untuk keselamatan. URL homepage saja bukan bukti suatu klaim. Catat halaman, tanggal pemeriksaan dan klaim yang didukung. Tautan internal ditempatkan pada pembahasan yang relevan, bukan footer boilerplate. Jangan mengarang URL artikel draft yang belum terbit.

## 4. Ilustrasi Gemini melalui Orca browser

1. Gunakan executable Orca yang dipilih lingkungan sesi, bukan bare `orca` di Linux yang dapat merujuk screen reader. Baca guide Orca dan reference browser dari executable aktual.
2. List tab, pilih Gemini signed-in yang diizinkan user, lalu snapshot. Jangan memakai ID tab/ref lama dari handoff tanpa cek ulang.
3. Gunakan Gemini **untuk gambar saja**, satu ilustrasi per artikel, dipakai seluruh locale.
4. Gaya Ruumi: editorial full scene, origami folded felt paper dan painterly brushwork; orange `#F74D17`, coral `#FF6D47`, teal `#1D5852`, pale teal `#E7EEED`, warm paper. Cek guideline brand terkini sebelum produksi.
5. Tanpa headline, copy, label kategori, logo, tanda pemerintah palsu atau UI aplikasi palsu. Hindari data identitas terbaca. Jangan membuat template cover dengan objek kecil ditempel di tengah.
6. Minta landscape dan komposisi aman untuk crop 1520×640. Wajah dan objek utama jangan dekat tepi.
7. Tunggu gambar benar-benar muncul. Error kapasitas, teks balasan, atau status berpikir bukan hasil gambar.
8. Download full-size lewat UI. Pastikan file ada, buka preview dan cocokkan dengan prompt sebelum memberi nama. Jangan menganggap klik download sebagai bukti file sudah tersimpan.
9. Simpan original terpisah dari paket delivery. Catat prompt, waktu, artikel, file download dan bukti asal yang tersedia tanpa membocorkan akun/session privat.
10. Jangan mengganti provider gambar tanpa arahan user. Jangan tutup tab pengguna atau berinteraksi dengan percakapan lain.

Contoh prompt:

> Editorial full-scene illustration of a landlord and tenant reviewing a room inventory in a bright Malaysian home. Folded paper and painterly orange and teal on warm paper. Wide landscape, faces and key objects safely centred for a panoramic crop. No text, logos or fake app interface.

## 5. Kompresi dan inspeksi WebP

Tahap ini dilakukan dengan alat gambar terpisah, bukan engine CLI.

- Crop proporsional ke **1520×640**, jangan stretch. Tentukan crop per gambar dan periksa wajah/objek utama.
- Ekspor WebP terkompresi; quality sekitar 80 dapat menjadi titik awal, lalu inspeksi visual. Jangan re-encode berulang tanpa kebutuhan.
- Buka semua gambar final; pastikan format, dimensi dan frame benar. Buang metadata sensitif dan catat SHA-256.
- Pastikan adegan sesuai isi dan alt text tiap locale sesuai gambar aktual.
- Catat ukuran original dan final; klaim persentase penghematan harus menjelaskan bila mencakup resize sekaligus kompresi.
- Pemeriksaan visual/decoder tidak membuktikan copyright clearance, origin Gemini atau keamanan absolut. Jangan mengarang provenance.

## 6. Kontrak delivery

```text
delivery/
  articles.json          # array artikel lengkap, bukan manifest ringkasan
  articles/12.json       # satu artikel lengkap per file
  images/12.webp
  manifest.json
  image-review.json
  README.md
```

Field tambahan gambar pada artikel:

```json
{
  "image": {
    "path": "images/12.webp",
    "paths": {"en": "images/12.webp", "bm": "images/12.webp", "zh": "images/12.webp"},
    "alt": {"en": "Describe the actual scene", "bm": "Huraikan adegan sebenar", "zh": "描述实际画面"},
    "width": 1520,
    "height": 640
  }
}
```

Semua image path di-resolve dari root paket, termasuk JSON individual di subfolder. Bila nama aktual `12-1520x640.webp`, JSON harus memakai nama itu, bukan `12.webp`.

Manifest memuat ID, primary/supporting keyword dan asal CSV, kategori serta status draft, source URLs dan hasil verifikasi, provenance engine/edit lokal, provenance gambar, batasan editorial dan hash. Field sumber tidak boleh `null` lalu diklaim sudah diverifikasi. Source URL yang baru diekstrak dari teks tidak sama dengan URL yang sudah dikunjungi.

Jika artikel diedit lokal, catat apa adanya. Lolos validator lokal **bukan** event generasi sukses. Jangan membuat atau memalsukan event `completed` untuk menutupi kegagalan provider.

## 7. Gerbang sebelum serah

- Jumlah artikel sesuai brief; ID unik dan urut; tidak ada event gagal yang disangka artikel final.
- Primary/supporting keyword dicocokkan ke CSV; keyword Mandarin tidak diam-diam dipendekkan.
- Tiap artikel lengkap en/bm/zh; field kontrak benar; JSON individual sama dengan entri gabungan.
- Validator engine dijalankan pada salinan tanpa ekstensi gambar.
- Metadata bukan placeholder/duplikat, tidak terpotong; tidak ada karakter rusak atau catatan editor bocor.
- Semua path gambar benar; gambar dibuka, ukuran tepat dan inspeksi crop selesai.
- ZIP dibuat dari **allowlist file final**, bukan recursive include tanpa kontrol yang bisa membawa original/log/secret.
- `ZipFile.testzip()` bersih; buka JSON dan gambar dari isi ZIP, bukan hanya folder sumber.
- Tidak ada key, token, checkpoint, output gagal, data identitas atau file privat dalam arsip/repo.
- Kategori sintetis berarti perlu mapping CMS. Jangan publish otomatis.

Sebut hasil konkret saat menyerahkan: path ZIP, jumlah artikel/locale/gambar, ukuran file, pemeriksaan yang benar-benar dijalankan, dan batasan yang masih ada. Jangan menyebut “aman semua” hanya karena ZIP dapat dibuka.
