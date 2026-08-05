"""Sentinel-2 取数 + 指标计算。

设计上的两个关键决定，都写在这里而不是散在代码里：

1) **不做逐像元 SCL 云掩膜。**
   Sentinel-2 的场景分类（SCL）会把高反照率的大型屋面误判为云（class 8/9）——
   而高反照率屋面正是我们要测的东西。逐像元掩膜会系统性地把目标本身抹掉，
   且越是新建成、越干净的屋面被抹得越狠，形成与信号同向的偏差。
   改用**场景级质量控制**：用 SCL 统计 AOI 内的云/阴影比例，超阈值就整景弃用；
   通过的景不再逐像元剔除。宁可少用几景，不要在保留的景里制造偏差。

2) **反射率偏移必须处理。**
   2022-01-25 之后的 processing baseline (>= 04.00) 给 L2A 加了 BOA_ADD_OFFSET = -1000。
   不减掉这 1000 就直接除 10000，早晚期影像的反射率不可比，
   NDVI/NDBI 的时序会出现一个纯人为的台阶。见 harmonize()。
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import planetary_computer as pc
import pystac_client
import xarray as xr
from odc.stac import stac_load
from scipy import ndimage as ndi

from config import (
    BANDS, B_GREEN, B_RED, B_NIR, B_SCL, B_SWIR1,
    COLLECTION, MAX_AOI_CLOUD_FRAC, MIN_VALID_FRAC,
    MIN_OBJECT_PX, RESOLUTION_M, STAC_URL, THRESHOLDS,
)

# SCL 类别
SCL_NODATA, SCL_SATURATED, SCL_DARK, SCL_SHADOW = 0, 1, 2, 3
SCL_CLOUD_MED, SCL_CLOUD_HIGH, SCL_CIRRUS = 8, 9, 10

# 计入「云污染」的类别（只用于场景级判定，不用于逐像元剔除）
CLOUDY_CLASSES = (SCL_SHADOW, SCL_CLOUD_MED, SCL_CLOUD_HIGH, SCL_CIRRUS)
INVALID_CLASSES = (SCL_NODATA, SCL_SATURATED)

# processing baseline 04.00 生效日；之后的 L2A 带 -1000 偏移
OFFSET_CUTOVER = np.datetime64("2022-01-25")
BOA_OFFSET = 1000.0
BOA_SCALE = 10000.0


def bbox_from_center(lat: float, lon: float, half_width_m: float) -> tuple:
    """由中心点和半宽推 WGS84 bbox。粗略够用 —— AOI 本来就是暂定的方框。"""
    dlat = half_width_m / 111_320.0
    dlon = half_width_m / (111_320.0 * np.cos(np.radians(lat)))
    return (lon - dlon, lat - dlat, lon + dlon, lat + dlat)


def search_items(bbox, start: str, end: str, max_scene_cloud: int = 30) -> list:
    """按 bbox + 时间窗检索 Sentinel-2 L2A。

    max_scene_cloud 是**整景**云量（元数据里的 eo:cloud_cover），只用来粗筛，
    真正的判定在 AOI 尺度上做 —— 一景整体 40% 云但 AOI 上空恰好是晴的，很常见。
    """
    catalog = pystac_client.Client.open(STAC_URL, modifier=pc.sign_inplace)
    search = catalog.search(
        collections=[COLLECTION],
        bbox=bbox,
        datetime=f"{start}/{end}",
        query={"eo:cloud_cover": {"lt": max_scene_cloud}},
    )
    items = list(search.items())
    items.sort(key=lambda it: it.datetime)
    return items


def load_stack(items, bbox):
    """载入为 xarray Dataset，按 solar day 合并同日多片。"""
    ds = stac_load(
        items,
        bands=BANDS,
        bbox=bbox,
        resolution=RESOLUTION_M,
        crs="utm",
        groupby="solar_day",
        chunks={},
    )
    return ds


def harmonize(ds):
    """转成 0–1 反射率，并处理 baseline 04.00 的 -1000 偏移。

    不做这一步，2022-01-25 前后的影像不可比，时序会出现纯人为的台阶。
    """
    out = ds.copy()

    # 每个时间片该减多少偏移，交给 xarray 沿 time 维广播
    offset = xr.DataArray(
        np.where(ds.time.values >= OFFSET_CUTOVER, BOA_OFFSET, 0.0).astype("float32"),
        coords={"time": ds.time},
        dims=["time"],
    )

    for b in (b for b in BANDS if b != B_SCL):
        out[b] = ((ds[b].astype("float32") - offset) / BOA_SCALE).clip(0, 1)

    out[B_SCL] = ds[B_SCL]
    return out


def scene_quality(ds) -> pd.DataFrame:
    """逐景计算 AOI 内的云/阴影比例与有效像元比例。"""
    scl = ds[B_SCL]
    total = scl.isel(time=0).size

    cloudy = scl.isin(list(CLOUDY_CLASSES))
    invalid = scl.isin(list(INVALID_CLASSES))

    cloud_frac = (cloudy.sum(dim=("y", "x")) / total).compute().values
    valid_frac = (1 - (invalid.sum(dim=("y", "x")) / total)).compute().values

    return pd.DataFrame({
        "time": pd.to_datetime(ds.time.values),
        "aoi_cloud_frac": cloud_frac,
        "aoi_valid_frac": valid_frac,
    })


def aoi_mask(ds, geojson_path):
    """把 AOI 多边形栅格化到影像网格上。

    ⚠️ **必须用多边形裁，不能只靠 bbox。** Mount Pleasant 实测：Microsoft 名下
    32 块地散布在 5.8×4.9 km 的范围内，外接矩形和随手画的方框一样大 ——
    矩形会把地块之间的镇子、公路、别家的地全部计入。
    按多边形裁之后测的才是「这个主体拥有的土地上盖了多少屋面」。
    """
    import geopandas as gpd
    from rasterio.features import rasterize

    gbox = ds.odc.geobox
    gdf = gpd.read_file(geojson_path).to_crs(gbox.crs.epsg)
    m = rasterize(
        [(geom, 1) for geom in gdf.geometry if geom is not None],
        out_shape=(ds.sizes["y"], ds.sizes["x"]),
        transform=gbox.transform, fill=0, dtype="uint8", all_touched=False,
    )
    return xr.DataArray(m.astype(bool), dims=("y", "x"),
                        coords={"y": ds.y, "x": ds.x})


def indices(ds):
    """NDVI / NDBI。"""
    red, nir, swir1 = ds[B_RED], ds[B_NIR], ds[B_SWIR1]
    eps = 1e-6
    ndvi = (nir - red) / (nir + red + eps)
    ndbi = (swir1 - nir) / (swir1 + nir + eps)
    return ndvi, ndbi


def _drop_small_objects(mask_2d: np.ndarray, min_px: int) -> np.ndarray:
    """删掉小于 min_px 的连通块。

    为什么需要：光谱阈值分不开「大型屋面」和「公路 / 停车场 / 裸地」——
    它们在 NDBI/NDVI/亮度上几乎一样。但**形态**完全不同：
    10m 分辨率下公路只有 1–3 像元宽，而一栋超大规模数据中心是
    5–10 万 m² 的整块（500–1000 像元）。按连通块大小过滤，
    能一次性去掉路网和零散地块，且不需要更精细的光谱模型。

    这是本管线里信噪比提升最大的一步 —— 首轮 quicklook 显示
    误报几乎全部来自路网和农田碎块。
    """
    lbl, n = ndi.label(mask_2d)
    if n == 0:
        return mask_2d
    sizes = np.bincount(lbl.ravel())
    sizes[0] = 0  # 背景
    keep = sizes >= min_px
    return keep[lbl]


def built_mask(ds, thresholds: dict | None = None, min_object_px: int | None = None,
               mode: str = "albedo"):
    """建成屋面候选掩膜：光谱阈值 + 最小连通块过滤。

    两种模式，**默认 albedo**：

    - ``albedo`` —— 可见光+NIR 平均亮度高 & 低植被 & **NDBI 上限**。
      适合超大规模数据中心，它们几乎都是高反照率 TPO/PVC 白膜屋面。
    - ``ndbi``   —— 经典建成区指数。保留作对照，**但对本任务不合适**，原因见下。

    ⚠️ **实测发现（2026-07-27，Mount Pleasant 首轮标定）：NDBI 在这个目标上会漏掉
    最该抓到的东西。** NDBI = (SWIR1-NIR)/(SWIR1+NIR) 是为「不透水面 vs 植被」
    设计的；白色膜屋面的 NIR 反射极高，把 NDBI 压到负值，于是最亮、最新、
    最该被计入的屋面反而被阈值排除，而深色沥青和裸土被留下。
    这是**与信号反向的系统性偏差**，不是随机噪声 —— 越新的屋面越容易被漏掉。
    改用亮度判据后这一类漏检消失。这条必须写进方法说明。

    ✅ **但 NDBI 反过来当「裸土负过滤器」正合适**（2026-07-27 第二轮标定）。
    只用亮度判据时，干燥翻耕的农田会被误纳 —— 它同样亮、同样无植被。
    区分二者的物理量正是 SWIR：

        白膜屋面   亮度高 · NDBI 低/负（NIR 极高，压低 NDBI）
        干燥裸土   亮度高 · NDBI 高/正（土壤 SWIR 反射强）

    所以 albedo 模式加一条 ``ndbi < ndbi_max`` 的**上限**（不是下限）。
    实测 Mount Pleasant 2024-06：仅用亮度命中的像元里 NDBI 从 -0.15 到 +0.28
    连续分布，正是两个总体混在一起的形状；取 0.05 为界可去掉约 2/3。
    """
    t = {**THRESHOLDS, **(thresholds or {})}
    ndvi, ndbi = indices(ds)

    if mode == "ndbi":
        raw = (ndbi > t["ndbi_min"]) & (ndvi < t["ndvi_max"]) & (ds[B_RED] > t["red_min"])
    elif mode == "albedo":
        brightness = (ds[B_GREEN] + ds[B_RED] + ds[B_NIR]) / 3.0
        raw = ((brightness > t["albedo_min"])
               & (ndvi < t["ndvi_max"])
               & (ndbi < t["ndbi_max"]))      # 上限，用来剔除干燥裸土
    else:
        raise ValueError(f"unknown mode: {mode!r} (use 'albedo' or 'ndbi')")

    min_px = MIN_OBJECT_PX if min_object_px is None else min_object_px
    if min_px <= 1:
        return raw

    return xr.apply_ufunc(
        _drop_small_objects, raw, kwargs={"min_px": min_px},
        input_core_dims=[["y", "x"]], output_core_dims=[["y", "x"]],
        vectorize=True, dask="parallelized", output_dtypes=[bool],
    )


def persistent_built(ds, thresholds=None, mode="albedo", window=6, min_frac=0.7,
                     min_object_px=None):
    """时序一致性判定：只有**持续**满足光谱条件的像元才算建成屋面。

    为什么需要这一层 —— 光谱判据到此为止已经走到头了：

        白膜屋面   亮 · NDBI 低      ← 亮度判据抓得到
        灰色金属屋面 亮 · NDBI 高    ← 与裸土光谱几乎重合
        干燥裸土   亮 · NDBI 高      ← 同上

    NDBI 上限收紧到能滤掉农田时，灰色金属屋面也一起被滤掉了（实测 2026-07-27
    第二轮：ndbi_max=0.05 把建成面积从 187 ha 砍到 38 ha，厂房只剩最白的一栋）。
    **在单景光谱空间里这两类不可分。**

    可分的是时间：**屋面是永久的，农田是季节性的。** 一个像元如果在过去 N 景里
    有 ≥min_frac 的比例都满足「亮 + 无植被」，它就是永久硬化面；
    翻耕—播种—生长—收割循环的农田不可能通过。

    这样就不必再靠 NDBI 上限做主力过滤 —— ndbi_max 可以放宽回一个只挡极端裸土的值。

    window   参与投票的历史景数（含当前景）
    min_frac 通过票数比例
    """
    t = {**THRESHOLDS, **(thresholds or {})}
    ndvi, ndbi = indices(ds)

    if mode == "ndbi":
        raw = (ndbi > t["ndbi_min"]) & (ndvi < t["ndvi_max"]) & (ds[B_RED] > t["red_min"])
    else:
        brightness = (ds[B_GREEN] + ds[B_RED] + ds[B_NIR]) / 3.0
        raw = (brightness > t["albedo_min"]) & (ndvi < t["ndvi_max"]) & (ndbi < t["ndbi_max"])

    # 沿时间做滚动投票。min_periods=2 让序列开头也能出结果（票基小，注意早期不稳）
    votes = (raw.astype("float32")
                .rolling(time=window, min_periods=2)
                .mean())
    persistent = votes >= min_frac

    # 形态过滤放在时序之后：先去闪烁，再去路网
    min_px = MIN_OBJECT_PX if min_object_px is None else min_object_px
    if min_px <= 1:
        return persistent
    return xr.apply_ufunc(
        _drop_small_objects, persistent, kwargs={"min_px": min_px},
        input_core_dims=[["y", "x"]], output_core_dims=[["y", "x"]],
        vectorize=True, dask="parallelized", output_dtypes=[bool],
    )


def cleared_mask(ds, thresholds: dict | None = None):
    """M2 整地/清表候选：低植被 + 裸土光谱（亮度低于屋面）。"""
    t = {**THRESHOLDS, **(thresholds or {})}
    ndvi, ndbi = indices(ds)
    return (ndvi < t["ndvi_max"]) & (ndbi > -0.15) & (ds[B_RED] <= t["red_min"])


def summarize(ds, thresholds: dict | None = None, min_object_px: int | None = None,
              mode: str = "albedo", aoi=None, persist: bool = True,
              window: int = 6, min_frac: float = 0.7) -> pd.DataFrame:
    """逐景输出面积与质量指标。面积 = 像元数 × 分辨率²。

    aoi     — aoi_mask() 的 2D 布尔掩膜；传了就只统计多边形内的像元
    persist — 是否启用时序一致性判定（默认开；关掉就退回单景光谱，仅供对照）

    ⚠️ 时序投票只在**通过质控的景**之间进行 —— 把被云污染的景混进投票会
    污染整个滚动窗口。所以这里先筛 accepted，再算掩膜。
    """
    px_area = RESOLUTION_M ** 2

    qc = scene_quality(ds)
    keep = ((qc["aoi_cloud_frac"] <= MAX_AOI_CLOUD_FRAC)
            & (qc["aoi_valid_frac"] >= MIN_VALID_FRAC)).values
    ds = ds.isel(time=np.where(keep)[0])
    if ds.sizes["time"] == 0:
        return qc.assign(accepted=False, built_px=0, cleared_px=0,
                         built_area_m2=0, cleared_area_m2=0, ndbi_mean=np.nan)

    bm = (persistent_built(ds, thresholds, mode, window, min_frac, min_object_px)
          if persist else built_mask(ds, thresholds, min_object_px, mode))
    cm = cleared_mask(ds, thresholds)
    if aoi is not None:
        bm = bm & aoi
        cm = cm & aoi
    ndvi, ndbi = indices(ds)

    df = scene_quality(ds)
    df["accepted"] = True
    df["built_px"] = bm.sum(dim=("y", "x")).compute().values
    df["cleared_px"] = cm.sum(dim=("y", "x")).compute().values
    df["built_area_m2"] = df["built_px"] * px_area
    df["cleared_area_m2"] = df["cleared_px"] * px_area
    df["ndbi_mean"] = ndbi.mean(dim=("y", "x")).compute().values

    return df


def quarterly_best(df: pd.DataFrame) -> pd.DataFrame:
    """每季度取一景：只在 accepted 里选，取 AOI 云量最低的那景。

    固定「每季一景」是为了让环比可比 —— 同一季度多景平均会把建设中的
    快速变化抹平，反而降低信号。
    """
    ok = df[df["accepted"]].copy()
    if ok.empty:
        return ok
    ok["quarter"] = pd.PeriodIndex(ok["time"], freq="Q")
    idx = ok.groupby("quarter")["aoi_cloud_frac"].idxmin()
    out = ok.loc[idx].sort_values("time").reset_index(drop=True)
    out["built_area_qoq_m2"] = out["built_area_m2"].diff()
    out["cleared_area_qoq_m2"] = out["cleared_area_m2"].diff()
    return out
