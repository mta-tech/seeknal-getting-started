# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pandas",
#     "pyarrow",
#     "duckdb",
# ]
# ///
"""Transform Python: segmentasi pelanggan (gaya RFM sederhana)."""
from seeknal.pipeline import transform


@transform(
    name="segmentasi_pelanggan",
    description="Label segmen pelanggan dari fitur belanja",
    inputs=["feature_group.fitur_pelanggan"],
)
def segmentasi_pelanggan(ctx):
    # ctx.ref pada feature group mengembalikan FeatureFrame (punya pit_join, as_of).
    df = ctx.ref("feature_group.fitur_pelanggan").to_df()
    batas_atas = df["total_belanja"].quantile(0.75)
    batas_bawah = df["total_belanja"].quantile(0.25)

    def label(row):
        if row["total_belanja"] >= batas_atas:
            return "Juara"
        if row["total_belanja"] <= batas_bawah:
            return "Perlu Disapa"
        return "Setia"

    df["label_segmen"] = df.apply(label, axis=1)
    return df[["customer_id", "jumlah_transaksi", "total_belanja", "label_segmen"]]
