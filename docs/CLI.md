# CLI dan kontrak data

Semua perintah dijalankan dari root repo dengan `PYTHONPATH=src python3 -m ruumi_seo_engine`.

## 1. Ingest dan cluster

```bash
mkdir -p runs/demo
PYTHONPATH=src python3 -m ruumi_seo_engine ingest examples/keywords.csv runs/demo/keywords.normalized.csv
PYTHONPATH=src python3 -m ruumi_seo_engine cluster runs/demo/keywords.normalized.csv runs/demo/clusters
```

Periksa `clusters.review.csv` dan `keywords.clustered.csv`. Cluster adalah heuristik, bukan ranking volume pencarian. Keyword transaksi/listing tidak otomatis cocok menjadi artikel informasi.

## 2. Keputusan manusia

`allowlist.json` berisi array UUID kategori. `decisions.json` adalah object keyed by **ID cluster aktual**:

```json
{
  "COPY_ACTUAL_CLUSTER_ID": {
    "review_status": "approved",
    "reviewed_by": "editor-name",
    "categoryId": "550e8400-e29b-41d4-a716-446655440000",
    "editorial_notes": "Worked example; hypothetical values; verify calculations."
  }
}
```

UUID di atas sintetis. Gunakan UUID CMS asli hanya jika diberikan pemilik yang berwenang; jika memakai kategori usulan, tandai draft pada manifest.

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine review-check \
  runs/demo/clusters/clusters.review.csv runs/demo/decisions.json \
  examples/allowlist.json runs/demo/approved.csv
```

Jangan mengubah intent transaksi menjadi informasi semata-mata agar lolos antrean.

## 3. Generate dan resume

Default offline/mock:

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine generate \
  runs/demo/approved.csv runs/demo/output examples/allowlist.json \
  --clustered runs/demo/clusters/keywords.clustered.csv --max-articles 3
```

Live: tambahkan `--provider dahl --api-key-file /secure/path/provider.key --model YOUR_MODEL` dan, bila perlu, `--base-url https://YOUR-PROVIDER.example/v1`.

Resume memakai input, allowlist dan output yang sama, dengan flag provider live yang sama:

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine generate \
  runs/batch/approved.csv runs/batch/output runs/batch/allowlist.json \
  --provider dahl --api-key-file /secure/path/provider.key \
  --base-url https://YOUR-PROVIDER.example/v1 --model YOUR_MODEL \
  --max-articles 10 --max-retries 2 --resume
```

Jumlah percobaan terdahulu dihitung saat resume. Jika batas retry sudah habis, `--resume` saja tidak memulai percobaan baru; periksa sebabnya, lalu gunakan output retry baru atau naikkan batas secara sengaja. Jangan menimpa checkpoint.

Output: `articles.json`, `articles.ndjson`, `checkpoint.jsonl`, `run_report.json`.

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine status runs/batch/output/checkpoint.jsonl
```

`status` menampilkan event checkpoint, bukan ringkasan jaminan sukses. Sumber bukti sukses adalah event `status: completed` dengan field `article`. Gabungkan berdasarkan `cluster_id`, bukan jumlah baris. Proses exit normal juga bisa menghasilkan nol artikel.

## 4. Kontrak artikel

Field persis yang diterima validator:

```text
slug, title, body, excerpt, categoryId, metaTitle, metaDesc, schemaType
```

- `title`, `body`, `excerpt`: object dengan tepat `en`, `bm`, `zh` secara default.
- `metaTitle`, `metaDesc`: string tunggal, bukan object multilingual.
- `schemaType`: `ARTICLE`.
- `categoryId`: UUID yang diizinkan allowlist.
- `body`: Markdown default; opsi `plain` atau `html` tersedia.
- Slug harus dinormalisasi dan memuat primary keyword yang dinormalisasi. Unicode termasuk Mandarin didukung; jangan memaksa transliterasi jika keyword aslinya Mandarin.

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine validate \
  runs/batch/article.json "primary keyword" runs/batch/allowlist.json
```

Workflow delivery menambahkan field `image`. Validator engine menolak field tambahan: validasi **salinan** tanpa `image`, jangan menghapus gambar dari file delivery. Status kategori, sumber dan provenance disimpan di manifest, bukan ditambahkan sembarangan ke kontrak artikel.

## 5. Humanizer dan batasan operasional

- `--humanize`: mengizinkan rewrite kedua melalui provider, sehingga dapat menambah request dan biaya.
- `--strict-humanizer`: menolak pola gaya tertentu; bukan pemeriksaan fakta atau terjemahan.
- `--key-offset` dan `--max-key-rotations`: membatasi rotasi key yang memang diotorisasi. Jangan memakai rotasi untuk menghindari pembatasan akses.
- `dahl-models --api-key-file /secure/path/provider.key`: discovery model pada endpoint terpilih.
- Checkpoint gagal menyimpan pesan error, **bukan selalu respons mentah model**. Jangan mengaku mengetahui slug yang ditolak tanpa bukti respons. Diagnosis sebelum mengulang request.
