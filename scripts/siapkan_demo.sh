#!/usr/bin/env bash
# Siapkan proyek demo "toko-demo" dari demo-kit, sampai pipeline selesai dijalankan.
# Pakai: bash siapkan_demo.sh <folder-tujuan>   (butuh: seeknal di PATH, uv untuk node Python)
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
TUJUAN="${1:?beri folder tujuan, mis. ~/toko-demo}"
mkdir -p "$TUJUAN" && cd "$TUJUAN"
[ -f seeknal_project.yml ] || seeknal init --name toko-demo >/dev/null
mkdir -p data && cp "$KIT"/data/*.csv data/
for f in src_pelanggan src_produk src_transaksi tf_transaksi_bersih tf_omzet_harian_kota fg_fitur_pelanggan; do
  cp "$KIT/nodes/$f.yml" "./$f.yml"
  seeknal apply "$f.yml" >/dev/null && echo "applied $f"
done
cp "$KIT/nodes/segmentasi_pelanggan.py" ./segmentasi_pelanggan.py
seeknal apply segmentasi_pelanggan.py >/dev/null && echo "applied segmentasi_pelanggan"
cp "$KIT/nodes/soa_perilaku_pelanggan.py" ./soa_perilaku_pelanggan.py
seeknal apply soa_perilaku_pelanggan.py >/dev/null && echo "applied perilaku_pelanggan"
seeknal plan >/dev/null
seeknal run --full
