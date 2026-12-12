# Ruumi Article Engine

CLI untuk menyiapkan keyword CSV, mengelompokkan intent, meminta persetujuan manusia, dan menghasilkan draft artikel tiga bahasa (`en`, `bm`, `zh`).

**Engine bukan sistem publish otomatis.** Review faktual, pembuatan gambar, kompresi WebP dan kemasan ZIP merupakan workflow editorial di luar CLI ini. Lolos validator berarti sesuai kontrak data, bukan berarti akurat atau siap terbit.

## Mulai di sini

- [Workflow produksi yang biasa kita lakukan](docs/WORKFLOW.md)
- [Perintah CLI dan kontrak JSON](docs/CLI.md)
- [Contoh input yang aman](examples/)

## Persyaratan

- Python **3.14+**, mengikuti `pyproject.toml`.
- Engine menggunakan standard library; tidak perlu dependency eksternal untuk menjalankan CLI dan tes.
- Akses provider diperlukan hanya untuk generasi live. Mode default adalah **mock/offline**, bukan artikel produksi.
- Orca dengan tab Gemini signed-in dipakai operator untuk ilustrasi. Engine ini tidak mengendalikan browser atau membuat gambar.
- Konversi WebP menggunakan alat gambar terpisah; tidak dibundel sebagai fitur engine.

Jalankan dari root repository:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m ruumi_seo_engine --help
```

## Coba tanpa API key

```bash
mkdir -p runs/demo
PYTHONPATH=src python3 -m ruumi_seo_engine ingest examples/keywords.csv runs/demo/keywords.normalized.csv
PYTHONPATH=src python3 -m ruumi_seo_engine cluster runs/demo/keywords.normalized.csv runs/demo/clusters
```

Lihat hasil cluster, siapkan keputusan persetujuan, lalu ikuti [panduan CLI](docs/CLI.md). ID cluster harus disalin dari output aktual, bukan ditebak dari contoh.

## Generasi live

Setelah `approved.csv` disetujui dan kategori diperiksa:

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine generate \
  runs/batch/approved.csv runs/batch/output runs/batch/allowlist.json \
  --provider dahl --api-key-file /secure/path/provider.key \
  --base-url https://YOUR-PROVIDER.example/v1 --model YOUR_MODEL \
  --max-articles 10 --max-retries 2
```

`dahl` adalah nama adapter CLI yang tersedia; endpoint dapat diubah melalui `--base-url`. Jangan memasukkan key ke argumen, README, log, atau repository. Simpan file key di luar checkout dengan izin akses terbatas.

**Biaya provider live tidak diketahui engine.** Estimasi nol dan `--max-cost-usd 0` bukan bukti request gratis atau batas pengeluaran nyata. Periksa billing provider dan batasi artikel/retry.

## Alur singkat

CSV → pilih keyword sesuai intent → review ide/audiens/kategori/format → persetujuan user → engine → audit fakta dan terjemahan → Gemini via Orca untuk gambar → WebP 1520×640 → JSON dan manifest → validasi ZIP → serahkan, **tanpa publish CMS**.

Repository ini tidak menyertakan API key, data keyword privat, artikel klien, foto hasil batch, atau log generasi. UUID contoh adalah sintetis dan tidak boleh dianggap kategori CMS produksi.
