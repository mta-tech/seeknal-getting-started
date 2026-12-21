# Seeknal: getting started

Latihan langkah demi langkah membangun pipeline data dengan [Seeknal](https://github.com/mta-tech/seeknal):
source CSV, transform SQL, feature group, transform Python, second-order aggregation,
lineage, REPL, lingkungan dev dan promote. Semua data di sini fiktif dan dibuat oleh skrip.

Diuji pada 21 Desember 2026 di macOS (Apple silicon) dan Linux (WSL Ubuntu) dengan
**Seeknal 2.15.1** untuk CLI dan **Seeknal Studio 1.0.1** (runtime Seeknal 2.14.0).
Angka di bawah adalah hasil uji tersebut.

## Isi

| Folder | Isi |
|---|---|
| `nodes/` | 3 source CSV, 2 transform SQL, 1 feature group YAML, 1 transform Python, 1 second-order aggregation Python |
| `scripts/buat_data.py` | Membuat data contoh (deterministik, seed 18): pelanggan 20, produk 12, transaksi 160 |
| `scripts/siapkan_demo.sh` | Membangun seluruh proyek sekaligus (untuk gladi atau cadangan) |

## A. Persiapan

Butuh Python 3.11 atau lebih baru dan [uv](https://docs.astral.sh/uv/) (dipakai untuk node Python).

```sh
git clone https://github.com/mta-tech/seeknal-getting-started.git ~/seeknal-getting-started
cd ~/seeknal-getting-started

# Python 3.11+. Di macOS, python3 bawaan masih 3.9, jadi pakai uv:
uv venv --seed --python 3.11 ~/venv-seeknal && source ~/venv-seeknal/bin/activate
# (Linux dengan python3 >= 3.11 juga bisa: python3 -m venv ~/venv-seeknal)
pip install seeknal==2.15.1
seeknal --version            # 2.15.1 (pastikan bukan seeknal lain di PATH)

python3 -I scripts/buat_data.py data   # pelanggan.csv (20), produk.csv (12), transaksi.csv (160)
uv --version
```

Gladi otomatis (opsional): `bash scripts/siapkan_demo.sh ~/gladi-toko` berakhir dengan `Executed: 8`.

Selanjutnya `KIT` adalah folder clone ini:

```sh
export KIT=~/seeknal-getting-started
```

## B. Latihan CLI

**B1. Proyek baru**

```sh
mkdir ~/toko-demo && cd ~/toko-demo
seeknal init --name toko-demo
```
Menghasilkan `seeknal/`, `target/`, `seeknal_project.yml`, `profiles.yml` dan file petunjuk agent.

**B2. Source pertama: cek dulu, baru pasang**

```sh
mkdir -p data && cp $KIT/data/*.csv data/
cp $KIT/nodes/src_transaksi.yml .
seeknal dry-run src_transaksi.yml
seeknal apply src_transaksi.yml
```
`dry-run` menampilkan "Schema validation passed", "Dependency check passed" dan pratinjau 10 baris
(baris pertama `T0001 C006 P04 2026-11-13 12 SELESAI`). `apply` menampilkan "Applied successfully"
dan memindahkan file ke `seeknal/sources/`.

**B3. Node lainnya**

```sh
for f in src_pelanggan src_produk tf_transaksi_bersih tf_omzet_harian_kota fg_fitur_pelanggan; do
  cp $KIT/nodes/$f.yml . && seeknal apply $f.yml
done
cp $KIT/nodes/segmentasi_pelanggan.py . && seeknal apply segmentasi_pelanggan.py
```

**B4. Rencana dan jalankan**

```sh
seeknal plan    # Total: 7 nodes, 7 to run
seeknal run
```
Baris per node: pelanggan 20, produk 12, transaksi 160, transaksi_bersih 137, fitur_pelanggan 20,
omzet_harian_kota 126, segmentasi_pelanggan 20; diakhiri "Consolidated entity 'pelanggan'" dan
"Executed: 7". Kalau fitur_pelanggan 0 baris atau segmentasi "not found": `seeknal run --full`.

**B4b. Feature engineering dengan second-order aggregation**

`soa_perilaku_pelanggan.py` hanya menyiapkan data per transaksi. Mesin second-order aggregation
bawaan Seeknal menghitung fiturnya dari deklarasi `features`: jumlah, total dan rata-rata belanja,
recency, belanja 7 dan 30 hari terakhir, tren (14 hari terakhir dibanding 15–45 hari sebelumnya)
dan belanja kategori Bahan Pokok.

```sh
cp $KIT/nodes/soa_perilaku_pelanggan.py . && seeknal apply soa_perilaku_pelanggan.py
seeknal plan    # Total: 8 nodes, 1 to run
seeknal run     # perilaku_pelanggan Rows: 20, Executed: 1
seeknal repl -e "SELECT customer_id, nilai_COUNT AS frekuensi, CAST(nilai_SUM AS BIGINT) AS monetary, hari_sejak_MIN AS recency_hari, CAST(nilai_SUM_0_7 AS BIGINT) AS belanja_7_hari, CAST(nilai_SUM_0_30 AS BIGINT) AS belanja_30_hari, ROUND(nilai_SUM0_14_SUM15_45, 2) AS tren_belanja, CAST(COALESCE(SINCE_SUM_nilai_GEO_D, 0) AS BIGINT) AS belanja_bahan_pokok FROM second_order_aggregation_perilaku_pelanggan ORDER BY monetary DESC LIMIT 5"
```

| customer_id | frekuensi | monetary | recency_hari | belanja_7_hari | belanja_30_hari | tren_belanja | belanja_bahan_pokok |
|---|---|---|---|---|---|---|---|
| C014 | 13 | 4169000 | 1 | 396000 | 2427000 | 0.78 | 1492000 |
| C018 | 12 | 3909000 | 7 | 75000 | 2511000 | 1.13 | 746000 |
| C012 | 8 | 3808000 | 0 | 608000 | 3328000 | 0.19 | 1388000 |
| C007 | 10 | 3411000 | 3 | 1032000 | 2014000 | 0.59 | 1014000 |
| C005 | 7 | 3286000 | 1 | 822000 | 1206000 | 0.58 | 0 |

Node ini membaca source langsung, jadi angka B6 dan B7 tidak berubah.

**B5. Lineage**

```sh
seeknal lineage --ascii
seeknal lineage --output target/lineage.html
```
Tiga source → `transform.transaksi_bersih` → `feature_group.fitur_pelanggan` →
`transform.segmentasi_pelanggan`, dan `transform.omzet_harian_kota`.

**B6. Tanya data lewat REPL**

```sh
seeknal repl -e "SELECT kota, CAST(SUM(omzet) AS BIGINT) AS omzet, SUM(jumlah_transaksi) AS trx FROM omzet_harian_kota GROUP BY kota ORDER BY omzet DESC"
# Medan 11117000 35; Surabaya 9809000 28; Bandung 8298000 28; Makassar 7047000 26; Jakarta 6989000 20
seeknal repl -e "SELECT label_segmen, COUNT(*) AS n, CAST(AVG(total_belanja) AS BIGINT) AS rata_belanja FROM segmentasi_pelanggan GROUP BY 1 ORDER BY 3 DESC"
# Juara 5 3716600; Setia 10 2135300; Perlu Disapa 5 664800
seeknal repl -e "SELECT * FROM entity_pelanggan LIMIT 2"
```
Peringatan "Failed to attach PostgreSQL connections" aman diabaikan.

**B7. Ubah aturan, uji di dev, lalu promote**

Edit `seeknal/transforms/transaksi_bersih.yml` menjadi `WHERE t.status IN ('SELESAI', 'RETUR')`, lalu:

```sh
seeknal diff                 # transaksi_bersih.yml [NON_BREAKING] +1 -1
seeknal plan dev             # Non-breaking changes: 4, Total nodes to execute: 4
seeknal run --env dev        # 4 succeeded, 0 failed
seeknal repl --env dev -e "SELECT COUNT(*) AS baris FROM transaksi_bersih"   # 142
seeknal repl -e "SELECT COUNT(*) AS baris FROM transaksi_bersih"             # 137 (produksi belum berubah)
seeknal promote dev          # 4 node non_breaking, jawab y
seeknal run                  # transaksi_bersih 142
```
Jalankan `seeknal plan dev` langsung setelah edit.

**B8. Dokumentasi bawaan**

```sh
seeknal docs "feature group"
```

## C. Kalau ada masalah

- Bangun ulang semuanya: `bash $KIT/scripts/siapkan_demo.sh ~/toko-cadangan`
- Node Python gagal: `export UV_PYTHON=$(which python)`
- Hasil aneh: `seeknal run --full`
- Di 2.15.1 jangan pakai `seeknal download-sample-data` dan `seeknal audit` mandiri.

## D. Seeknal Studio

Pasang [Seeknal Studio](https://github.com/mta-tech/seeknal-studio) 1.0.1 sesuai README-nya
(runtime Seeknal 2.14.0 di `<studio>/.runtime/venv`).

```sh
export PATH=<studio>/.runtime/venv/bin:$PATH
export UV_PYTHON=<studio>/.runtime/venv/bin/python
bash $KIT/scripts/siapkan_demo.sh ~/toko-studio      # Executed: 8
cd <studio> && python3 launch.py --browser --project ~/toko-studio
```
Graph 8 node (muat pertama 20–45 detik). Pilih `transaksi_bersih` dan buka YAML-nya; jalankan Run
dari Studio; di SQL REPL: `SELECT label_segmen, COUNT(*) FROM segmentasi_pelanggan GROUP BY 1`
→ Setia 10, Juara 5, Perlu Disapa 5. Agent memakai key penyedia AI milik sendiri
(Configuration → Owned local agent).

Di Linux tanpa browser bawaan (mis. WSL), tambahkan `--no-open --port 8765` lalu buka link dari
file "Access link file" yang dicetak, di browser.

## Lisensi

Apache 2.0, lihat [LICENSE](LICENSE).
