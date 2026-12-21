"""Buat data contoh (fiktif) untuk demo master class Seeknal. Deterministik (seed 18)."""
import csv, random, sys, datetime as dt
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
out.mkdir(parents=True, exist_ok=True)
rnd = random.Random(18)

kota = ["Jakarta", "Bandung", "Surabaya", "Medan", "Makassar"]
segmen = ["Retail", "Grosir"]
nama = ["Andi","Budi","Citra","Dewi","Eko","Fajar","Gita","Hadi","Indah","Joko",
        "Kartika","Lukman","Maya","Nanda","Oki","Putri","Rizki","Sari","Taufik","Wulan"]
with open(out/"pelanggan.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["customer_id","nama","kota","segmen","tanggal_daftar"])
    for i,n in enumerate(nama, start=1):
        d = dt.date(2026,1,1)+dt.timedelta(days=rnd.randint(0,300))
        w.writerow([f"C{i:03d}", n, kota[i % len(kota)], segmen[i % 3 == 0], d.isoformat()])

produk = [("P01","Kopi Arabika 250g","Minuman",65000),("P02","Teh Melati 100g","Minuman",18000),
          ("P03","Gula Aren 500g","Bahan Pokok",32000),("P04","Beras Premium 5kg","Bahan Pokok",78000),
          ("P05","Minyak Goreng 2L","Bahan Pokok",38000),("P06","Sambal Botol","Bumbu",22000),
          ("P07","Kecap Manis 600ml","Bumbu",27000),("P08","Mi Instan Dus","Makanan",115000),
          ("P09","Keripik Singkong","Makanan",15000),("P10","Sabun Cuci 1L","Rumah Tangga",24000),
          ("P11","Tisu Gulung 10","Rumah Tangga",42000),("P12","Air Mineral Dus","Minuman",48000)]
with open(out/"produk.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["product_id","nama_produk","kategori","harga"]); w.writerows(produk)

with open(out/"transaksi.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["order_id","customer_id","product_id","tanggal","qty","status"])
    for i in range(1,161):
        c = f"C{rnd.randint(1,len(nama)):03d}"
        p = rnd.choice(produk)[0]
        d = dt.date(2026,11,1)+dt.timedelta(days=rnd.randint(0,44))
        q = rnd.randint(1,12)
        s = rnd.choices(["SELESAI","BATAL","RETUR"],[0.85,0.1,0.05])[0]
        w.writerow([f"T{i:04d}", c, p, d.isoformat(), q, s])
print(f"Data contoh dibuat di {out}/: pelanggan.csv (20), produk.csv (12), transaksi.csv (160)")
