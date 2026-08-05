"""跑一个站点：检索 → 载入 → 指标 → CSV + quicklook + 时序图。

用法
----
    # 先看有多少可用影像，不下载数据
    python src/run_site.py mt-pleasant-wi --list

    # 跑全流程
    python src/run_site.py mt-pleasant-wi

    # 标定：收窄 AOI + 调亮度阈值
    python src/run_site.py mt-pleasant-wi --bbox -87.95 42.68 -87.92 42.71 --albedo-min 0.24

这个脚本的第一用途是**标定工具**，不是结论生成器。
先看 quicklook 里掩膜有没有落在真实屋面上，再谈曲线。
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import DATA_DIR, SITES, SITES_DIR, B_RED, B_GREEN, B_NIR
import pipeline as pl


def parse_args():
    p = argparse.ArgumentParser(description="Orbital Capex — 单站点处理")
    p.add_argument("site", choices=sorted(SITES), help="站点 slug")
    p.add_argument("--end", default=date.today().isoformat(), help="结束日期 YYYY-MM-DD")
    p.add_argument("--start", default=None, help="覆盖 config 里的起始日期")
    p.add_argument("--list", action="store_true", help="只列出可用影像，不下载像素")
    p.add_argument("--max-scene-cloud", type=int, default=30, help="整景云量粗筛上限 %%")
    p.add_argument("--ndbi-min", type=float, default=None)
    p.add_argument("--ndvi-max", type=float, default=None)
    p.add_argument("--red-min", type=float, default=None)
    p.add_argument("--mode", choices=["albedo", "ndbi"], default="albedo",
                   help="屋面判据。albedo=亮度（默认，适合白膜屋面）；ndbi=经典建成区指数（对照用）")
    p.add_argument("--albedo-min", type=float, default=None)
    p.add_argument("--ndbi-max", type=float, default=None,
                   help="albedo 模式的裸土过滤上限（越小越严，默认 0.05）")
    p.add_argument("--min-object-px", type=int, default=None,
                   help="最小连通块像元数，用来滤掉路网/碎块（默认见 config）")
    p.add_argument("--bbox", type=float, nargs=4, default=None,
                   metavar=("W", "S", "E", "N"),
                   help="直接指定 AOI，覆盖 config 的中心点+半宽。收窄 AOI 用这个")
    p.add_argument("--no-persist", action="store_true",
                   help="关掉时序一致性判定，退回单景光谱（仅供对照）")
    p.add_argument("--window", type=int, default=6, help="时序投票窗口景数")
    p.add_argument("--min-frac", type=float, default=0.7, help="时序投票通过比例")
    p.add_argument("--quicklooks", type=int, default=4,
                   help="导出多少张 quicklook（等间隔取样，0 = 不导）")
    return p.parse_args()


def overrides(args) -> dict:
    d = {}
    if args.ndbi_min is not None:
        d["ndbi_min"] = args.ndbi_min
    if args.ndvi_max is not None:
        d["ndvi_max"] = args.ndvi_max
    if args.red_min is not None:
        d["red_min"] = args.red_min
    if args.albedo_min is not None:
        d["albedo_min"] = args.albedo_min
    if args.ndbi_max is not None:
        d["ndbi_max"] = args.ndbi_max
    return d


def save_quicklooks(ds, mask, out_dir: Path, n: int):
    """导出 RGB + 掩膜叠加图。**这是标定阈值时唯一该看的东西。**"""
    if n <= 0:
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    idxs = np.linspace(0, ds.sizes["time"] - 1, min(n, ds.sizes["time"])).astype(int)

    for i in idxs:
        t = np.datetime_as_string(ds.time.values[i], unit="D")
        rgb = np.dstack([
            ds[b].isel(time=i).values for b in (B_RED, B_GREEN, B_NIR)
        ])
        # 2–98 百分位拉伸，纯显示用，不参与计算
        lo, hi = np.nanpercentile(rgb, [2, 98])
        rgb = np.clip((rgb - lo) / max(hi - lo, 1e-6), 0, 1)

        fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
        axes[0].imshow(rgb)
        axes[0].set_title(f"{t}  false-colour (R/G/NIR)", fontsize=10)
        axes[1].imshow(rgb)
        axes[1].imshow(
            np.ma.masked_where(~mask.isel(time=i).values, mask.isel(time=i).values),
            cmap="autumn", alpha=0.55,
        )
        axes[1].set_title(f"{t}  built-mask overlay", fontsize=10)
        for ax in axes:
            ax.set_xticks([]); ax.set_yticks([])
        fig.tight_layout()
        fig.savefig(out_dir / f"{t}.png", dpi=110)
        plt.close(fig)


def plot_timeseries(q, site_key: str, cfg: dict, out_path: Path, warmup_n: int = 0):
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    ax.plot(q["time"], q["built_area_m2"] / 1e4, "o-", lw=1.8, label="Built roof area (M1)")
    ax.plot(q["time"], q["cleared_area_m2"] / 1e4, "s--", lw=1.2, alpha=.7,
            label="Cleared ground (M2)")
    ax.set_ylabel("hectares (1 ha = 10,000 m²)")
    ax.set_xlabel("")
    ax.set_title(f"{cfg['name']}\nSentinel-2, one scene per quarter (lowest AOI cloud)",
                 fontsize=11, loc="left")
    if warmup_n:
        ax.axvspan(q["time"].iloc[0], q["time"].iloc[min(warmup_n, len(q)) - 1],
                   color="#999", alpha=.13, lw=0)
        ax.text(q["time"].iloc[0], ax.get_ylim()[1] * .95, " warm-up\n unreliable",
                fontsize=7.5, color="#777", va="top")
    ax.grid(alpha=.25)
    ax.legend(frameon=False, fontsize=9)

    aoi_note = ("AOI: county tax parcels (verified)" if cfg.get("aoi_file")
                and not cfg.get("provisional")
                else "AOI: provisional bounding box, not parcel-verified")
    fig.text(0.01, -0.02,
             f"{aoi_note}. Thresholds not independently validated. "
             "Measures built roof area on the owner's parcels — not a capex estimate.",
             fontsize=7.5, color="#666")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def main():
    args = parse_args()
    cfg = SITES[args.site]
    start = args.start or cfg["start"]

    bbox = tuple(args.bbox) if args.bbox else pl.bbox_from_center(
        *cfg["center"], cfg["half_width_m"])
    print(f"[{args.site}] {cfg['name']}")
    print(f"  operator      : {cfg['operator']}  (in_portfolio={cfg['in_portfolio']})")
    if cfg["provisional"]:
        print("  ⚠️  AOI 是由地址推得的方框，尚未用 parcel 边界确认 —— 结果仅供标定")
    print(f"  bbox          : {tuple(round(v, 4) for v in bbox)}")
    print(f"  window        : {start} → {args.end}")

    items = pl.search_items(bbox, start, args.end, args.max_scene_cloud)
    print(f"  scenes found  : {len(items)}")
    if not items:
        print("  没有影像。放宽 --max-scene-cloud 或检查 bbox。")
        return

    if args.list:
        for it in items[:40]:
            print(f"    {it.datetime:%Y-%m-%d}  cloud={it.properties.get('eo:cloud_cover'):>5.1f}%  {it.id}")
        if len(items) > 40:
            print(f"    … 其余 {len(items) - 40} 景略")
        return

    print("  loading pixels … (首次跑会慢，数据来自 Planetary Computer)")
    ds = pl.harmonize(pl.load_stack(items, bbox))

    th = overrides(args)

    aoi = None
    aoi_file = cfg.get("aoi_file")
    if aoi_file:
        aoi_path = SITES_DIR / aoi_file
        if aoi_path.exists():
            aoi = pl.aoi_mask(ds, aoi_path)
            frac = float(aoi.mean())
            print(f"  AOI polygon   : {aoi_file}  ({frac:.1%} of bbox, "
                  f"{int(aoi.sum()) * pl.RESOLUTION_M**2 / 1e4:,.0f} ha)")
        else:
            print(f"  ⚠️  aoi_file 配了但找不到: {aoi_path}")

    df = pl.summarize(ds, th, args.min_object_px, args.mode, aoi,
                      persist=not args.no_persist, window=args.window,
                      min_frac=args.min_frac)
    q = pl.quarterly_best(df)

    out_dir = DATA_DIR / args.site
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / "scenes.csv", index=False)

    n_ok = int(df["accepted"].sum())
    print(f"  scenes kept   : {n_ok}/{len(df)} "
          f"(AOI 云≤{pl.MAX_AOI_CLOUD_FRAC:.0%}, 有效≥{pl.MIN_VALID_FRAC:.0%})")

    if q.empty:
        print("  ⚠️  没有任何一景通过 AOI 级质量控制。放宽 config 里的阈值再试。")
        return

    q.to_csv(out_dir / "quarterly.csv", index=False)
    warmup = 0 if args.no_persist else int((q["built_area_m2"] == 0).cumprod().sum()) or 1
    plot_timeseries(q, args.site, cfg, out_dir / "built_area.png", warmup)
    if args.quicklooks > 0:
        qds = ds.isel(time=np.where(df["accepted"].values)[0]) if len(df) == ds.sizes["time"] else ds
        qmask = (pl.built_mask(qds, th, args.min_object_px, args.mode)
                 if args.no_persist else
                 pl.persistent_built(qds, th, args.mode, args.window,
                                     args.min_frac, args.min_object_px))
        if aoi is not None:
            qmask = qmask & aoi
        save_quicklooks(qds, qmask, out_dir / "quicklooks", args.quicklooks)

    print(f"  quarters      : {len(q)}  ({q['time'].min():%Y-%m} → {q['time'].max():%Y-%m})")
    print(f"  built area    : {q['built_area_m2'].iloc[0]/1e4:,.1f} ha "
          f"→ {q['built_area_m2'].iloc[-1]/1e4:,.1f} ha")
    print(f"  written       : {out_dir}")
    print()
    print("  下一步：先看 quicklooks/ 里掩膜是否落在真实屋面上。")
    print("  没落准就调 --albedo-min / --min-object-px 重跑，**不要先信曲线**。")


if __name__ == "__main__":
    main()
