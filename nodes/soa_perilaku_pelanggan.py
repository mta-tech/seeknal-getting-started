# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pandas",
#     "pyarrow",
#     "duckdb",
# ]
# ///
"""Feature engineering pelanggan dengan second-order aggregation (SOA) bawaan Seeknal.

Fungsi di bawah hanya menyiapkan data per transaksi. Agregasinya (total, rata-rata,
jendela 7/30 hari, rasio, kondisi) dihitung otomatis oleh mesin SOA Seeknal
dari deklarasi `features`.
"""
from seeknal.pipeline import second_order_aggregation


@second_order_aggregation(
    name="perilaku_pelanggan",
    id_col="customer_id",
    feature_date_col="tanggal",
    application_date_col="tanggal_acuan",
    description="Fitur perilaku belanja per pelanggan (SOA bawaan Seeknal)",
    features={
        # Frekuensi dan monetary: jumlah transaksi, total dan rata-rata belanja.
        "nilai": {"basic": ["count", "sum", "mean"]},
        # Recency: hari sejak transaksi terakhir (nilai terkecil).
        "hari_sejak": {"basic": ["min"]},
        # Belanja 7 dan 30 hari terakhir (jendela hari sebelum tanggal acuan).
        "belanja_7_hari": {"window": [0, 7], "basic": ["sum"], "source_feature": "nilai"},
        "belanja_30_hari": {"window": [0, 30], "basic": ["sum"], "source_feature": "nilai"},
        # Tren: belanja 14 hari terakhir dibagi belanja 15-45 hari sebelumnya.
        "tren_belanja": {"ratio": {"numerator": [0, 14], "denominator": [15, 45], "aggs": ["sum"]},
                         "source_feature": "nilai"},
        # Belanja kategori Bahan Pokok saja.
        "belanja_bahan_pokok": {"since": {"condition": "kategori = 'Bahan Pokok'", "aggs": ["sum"]},
                                "source_feature": "nilai"},
    },
)
def perilaku_pelanggan(ctx):
    # Transaksi selesai + harga produk, langsung dari source.
    trx = ctx.ref("source.transaksi")
    produk = ctx.ref("source.produk")
    df = trx[trx["status"] == "SELESAI"].merge(produk, on="product_id")
    df["tanggal"] = df["tanggal"].astype("datetime64[ns]")
    df["nilai"] = df["qty"] * df["harga"]
    # Tanggal acuan = transaksi terakhir di data, supaya hasil selalu sama.
    df["tanggal_acuan"] = df["tanggal"].max()
    df["hari_sejak"] = (df["tanggal_acuan"] - df["tanggal"]).dt.days
    return df[["customer_id", "tanggal", "tanggal_acuan", "nilai", "hari_sejak", "kategori"]]
