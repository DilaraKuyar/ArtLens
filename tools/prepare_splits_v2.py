"""Prepare clean artist-disjoint train/val/test splits + 3-way sample weights
(style + artist + creation-era) for all 14 ArtLens styles in `v2_education/`.

Guarantees:
1. Uses all 71,703 14-style artworks in `data/metadata.csv` (excluding the 550
   artworks in `ek_egitim_gorselleri/` from `train` and `val` so that external
   benchmark stays 100% leak-free).
2. Strict artist-disjoint split: ZERO artist overlap between `train`, `val`,
   and `test`.
3. Mega-artists (> max_eval_artist_works) are kept in `train` (and downweighted)
   so `val` and `test` stay diverse across many artists and eras.
4. Every `train` sample gets a normalized `sample_weight` combining:
   - Exact equal class weight across all 14 styles (sum = 1.0 per style)
   - Artist balance: 1 / count(style, artist)^0.70
   - Era/year balance: 1 / count(style, 5-era-bin)^0.40
"""

from __future__ import annotations

import collections
import glob
import random
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V2_DIR = Path(__file__).resolve().parent
META_CSV = ROOT / "data" / "metadata.csv"
OLD_SPLITS_CSV = ROOT / "data" / "splits.csv"
BENCH_GLOB = str(ROOT / "ek_egitim_gorselleri" / "*.csv")

SEED = 42
TARGET_VAL_PER_STYLE = 260
TARGET_TEST_PER_STYLE = 260
ARTIST_ALPHA = 0.70
ERA_BETA = 0.40
N_ERA_BINS = 5


def parse_year(val) -> int | None:
    if pd.isna(val):
        return None
    m = re.search(r"(1[3-9]\d{2}|20[0-2]\d)", str(val))
    return int(m.group(1)) if m else None


def assign_era_bins(df: pd.DataFrame) -> pd.Series:
    """Assign each artwork within a style to one of N_ERA_BINS chronological bins (-1 if undated)."""
    bins = pd.Series(-1, index=df.index, dtype=int)
    for style, grp in df.groupby("style"):
        dated = grp["year_num"].dropna()
        if len(dated) < N_ERA_BINS * 2:
            continue
        # Rank-based equal-width year span bins (min..max clipped at 2nd..98th pct to avoid outliers)
        lo, hi = np.percentile(dated.to_numpy(), [2, 98])
        if hi <= lo:
            bins.loc[dated.index] = 0
            continue
        edges = np.linspace(lo, hi, N_ERA_BINS + 1)
        b = np.clip(np.digitize(dated.to_numpy(), edges[1:-1], right=False), 0, N_ERA_BINS - 1)
        bins.loc[dated.index] = b
    return bins


def main():
    rng = random.Random(SEED)

    md = pd.read_csv(META_CSV)
    old_sp = pd.read_csv(OLD_SPLITS_CSV)
    styles14 = sorted(old_sp["style"].unique().tolist())

    # Load 550 external benchmark IDs to keep them 100% out of train and val
    bench_ids: set[int] = set()
    for p in sorted(glob.glob(BENCH_GLOB)):
        bdf = pd.read_csv(p, usecols=["idx"])
        bench_ids.update(bdf["idx"].astype(int).tolist())

    df = md[md["style"].isin(styles14)].copy()
    df["idx"] = df["idx"].astype(int)
    df["artist_clean"] = df["artist"].fillna("unknown").astype(str).str.strip().str.lower()
    df["year_num"] = df["date"].map(parse_year)
    df["era_bin"] = assign_era_bins(df)
    df["is_bench550"] = df["idx"].isin(bench_ids)

    # Exclude the 550 external benchmark artworks from the v2 split pool completely
    # (they remain a pristine external holdout test set!)
    pool = df[~df["is_bench550"]].copy().reset_index(drop=True)

    # Group all artworks by artist so NO artist ever leaks across train/val/test
    artist_style_counts: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for row in pool.itertuples(index=False):
        artist_style_counts[row.artist_clean][row.style] += 1

    style_totals = pool["style"].value_counts().to_dict()

    # Cap max works a single artist can contribute to val/test (~12% of target, min 35, max 85)
    # Mega-artists stay in train (where artist weighting dampens them) so val/test stay diverse!
    artist_split: dict[str, str] = {}
    val_counts = collections.Counter()
    test_counts = collections.Counter()

    # Process rarest styles first so small styles (Neoclassicism, Northern Renaissance, Naive Art)
    # get clean, diverse val/test artists before larger styles fill up.
    styles_by_size = sorted(styles14, key=lambda s: style_totals[s])

    for st in styles_by_size:
        # Eligible unassigned artists whose primary style is `st` (or who have works in `st`)
        # Cap artist total works in `st` at 75 so no single artist dominates val or test.
        max_single = 85 if style_totals[st] < 2500 else 65
        cands = []
        for a, sc in artist_style_counts.items():
            if a in artist_split:
                continue
            if sc[st] == 0:
                continue
            # Ensure placing this artist in val/test doesn't overflow any OTHER style badly
            if sc[st] > max_single:
                continue
            if any(cnt > 90 for cnt in sc.values()):
                continue
            # Prefer artists whose main style is `st`
            primary_ratio = sc[st] / sum(sc.values())
            cands.append((primary_ratio >= 0.5, sc[st], rng.random(), a))

        # For styles with few total artists (< 70, e.g. Northern Renaissance, Rococo, Neoclassicism),
        # prefer medium-sized artists for val/test so train retains the majority of distinct artists!
        n_style_artists = sum(1 for sc in artist_style_counts.values() if sc[st] > 0)
        if n_style_artists < 70:
            cands.sort(key=lambda t: (not t[0], -t[1], t[2]))
        else:
            cands.sort(key=lambda t: (not t[0], t[2]))

        for _, _, _, a in cands:
            if a in artist_split:
                continue
            need_val = TARGET_VAL_PER_STYLE - val_counts[st]
            need_test = TARGET_TEST_PER_STYLE - test_counts[st]
            if need_val <= 0 and need_test <= 0:
                break
            sc = artist_style_counts[a]
            # Avoid pushing any other style far over target
            if need_val >= need_test and need_val > 0:
                if all(val_counts[k] + v <= TARGET_VAL_PER_STYLE + 90 for k, v in sc.items()):
                    artist_split[a] = "val"
                    for k, v in sc.items():
                        val_counts[k] += v
            elif need_test > 0:
                if all(test_counts[k] + v <= TARGET_TEST_PER_STYLE + 90 for k, v in sc.items()):
                    artist_split[a] = "test"
                    for k, v in sc.items():
                        test_counts[k] += v

    # All remaining artists go to train
    for a in artist_style_counts:
        if a not in artist_split:
            artist_split[a] = "train"

    pool["split"] = pool["artist_clean"].map(artist_split)

    # Verify ZERO artist leakage across splits!
    tr_a = set(pool[pool["split"] == "train"]["artist_clean"])
    va_a = set(pool[pool["split"] == "val"]["artist_clean"])
    te_a = set(pool[pool["split"] == "test"]["artist_clean"])
    assert len(tr_a & va_a) == 0, f"Leak train-val: {len(tr_a & va_a)}"
    assert len(tr_a & te_a) == 0, f"Leak train-test: {len(tr_a & te_a)}"
    assert len(va_a & te_a) == 0, f"Leak val-test: {len(va_a & te_a)}"

    # Compute 3-way sample weights on TRAIN only:
    # 1) Artist weight: 1 / count(style, artist)^ARTIST_ALPHA
    # 2) Era weight:    1 / count(style, era_bin)^ERA_BETA (undated gets median era weight)
    # 3) Normalize per style so EVERY style sums to 1.0 (exact 1/14 class balance!)
    pool["sample_weight"] = 0.0
    train_mask = pool["split"] == "train"
    tr = pool[train_mask].copy()

    weights = np.zeros(len(tr), dtype=np.float64)
    for st, grp in tr.groupby("style"):
        a_counts = grp["artist_clean"].value_counts().to_dict()
        e_counts = grp[grp["era_bin"] >= 0]["era_bin"].value_counts().to_dict()
        med_era = float(np.median(list(e_counts.values()))) if e_counts else 1.0

        w_a = np.array([1.0 / (a_counts[a] ** ARTIST_ALPHA) for a in grp["artist_clean"]], dtype=np.float64)
        w_e = np.array(
            [1.0 / ((e_counts.get(eb, med_era) if eb >= 0 else med_era) ** ERA_BETA) for eb in grp["era_bin"]],
            dtype=np.float64,
        )
        w = w_a * w_e
        w = w / w.sum()  # Exact sum = 1.0 for every single style!
        pos = tr.index.get_indexer(grp.index)
        weights[pos] = w

    pool.loc[tr.index, "sample_weight"] = weights

    # Save splits_v2.csv and summary report
    out_cols = ["idx", "title", "artist", "date", "year_num", "era_bin", "style", "split", "sample_weight"]
    out_csv = V2_DIR / "splits_v2.csv"
    pool[out_cols].sort_values("idx").to_csv(out_csv, index=False, encoding="utf-8-sig")

    # Save external 550 benchmark ID list for strict exclusion verification
    bench_out = V2_DIR / "external_benchmark_550_ids.csv"
    df[df["is_bench550"]][["idx", "style", "artist", "date"]].sort_values("idx").to_csv(
        bench_out, index=False, encoding="utf-8-sig"
    )

    # Print comprehensive verification report
    print("=== V2 ARTIST-DISJOINT & WEIGHTED SPLITS ===")
    print(f"Total 14-style pool (excl. 550 benchmark): {len(pool)} | External benchmark held out: {int(df['is_bench550'].sum())}")
    print(f"Unique artists -> train: {len(tr_a)} | val: {len(va_a)} | test: {len(te_a)} | OVERLAP: 0 (0.0%)")
    print()
    print(
        f"{'Style':26s} | {'Train':>5s} ({'Art':>3s}) | {'Val':>4s} ({'Art':>2s}) | "
        f"{'Test':>4s} ({'Art':>2s}) | {'#1 Ham%':>7s} -> {'Ağırlıklı%':>10s}"
    )
    print("-" * 92)

    md_lines = [
        "# V2 Eğitim Veri Seti Özeti (`splits_v2.csv`)",
        "",
        f"- **Toplam 14-akım havuzu:** `{len(pool):,}` eser *(dış 550 test görseli tamamen hariç tutuldu)*",
        f"- **Split dağılımı:** `train = {(pool['split']=='train').sum():,}` · `val = {(pool['split']=='val').sum():,}` · `test = {(pool['split']=='test').sum():,}`",
        f"- **Ressam ayrımı (Artist Leakage):** `train ({len(tr_a)}) ∩ val ({len(va_a)}) ∩ test ({len(te_a)})` = **0 ortak ressam (%0.0 sızıntı!)**",
        f"- **Ağırlık formülü (`train`):** Akım eşitliği (`1/14` her akım) × Ressam dengeleme (`1/n_ressam^{ARTIST_ALPHA}`) × Dönem/yıl dengeleme (`1/n_dönem^{ERA_BETA}`)",
        "",
        "| Akım | Train (Ressam) | Val (Ressam) | Test (Ressam) | #1 Baskın Ressam Ham Payı → Ağırlıklı Payı |",
        "|---|---:|---:|---:|---:|",
    ]

    for st in styles14:
        g = pool[pool["style"] == st]
        gtr = g[g["split"] == "train"]
        gva = g[g["split"] == "val"]
        gte = g[g["split"] == "test"]

        top_a = gtr["artist_clean"].value_counts().index[0]
        raw_share = (gtr["artist_clean"] == top_a).mean() * 100.0
        w_share = gtr.loc[gtr["artist_clean"] == top_a, "sample_weight"].sum() * 100.0

        print(
            f"{st:26s} | {len(gtr):5d} ({gtr['artist_clean'].nunique():3d}) | "
            f"{len(gva):4d} ({gva['artist_clean'].nunique():2d}) | "
            f"{len(gte):4d} ({gte['artist_clean'].nunique():2d}) | "
            f"{raw_share:6.1f}% -> {w_share:9.1f}%"
        )
        md_lines.append(
            f"| **{st}** | {len(gtr):,} ({gtr['artist_clean'].nunique()}) | "
            f"{len(gva)} ({gva['artist_clean'].nunique()}) | "
            f"{len(gte)} ({gte['artist_clean'].nunique()}) | "
            f"`%{raw_share:.1f}` → **`%{w_share:.1f}`** |"
        )

    md_lines += [
        "",
        "## Dosyalar",
        "- `v2_education/splits_v2.csv` — Tüm 71k eserin `train/val/test` ayrımı, yıl/dönem dilimi ve `sample_weight` değerleri.",
        "- `v2_education/external_benchmark_550_ids.csv` — Dış 550 test görselinin ID listesi (eğitimde kesinlikle kullanılmaz).",
    ]
    (V2_DIR / "SPLITS_OZET.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("\nSaved:", out_csv, "and", V2_DIR / "SPLITS_OZET.md")


if __name__ == "__main__":
    main()
