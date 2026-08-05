"""站点配置与处理参数。

坐标状态见 ../sites/registry.md。当前所有 AOI 都是「由地址推得的粗定位方框」，
标记 provisional=True。用 parcel 边界替换后把 provisional 改成 False。
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SITES_DIR = ROOT / "sites"

STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
COLLECTION = "sentinel-2-l2a"

# Sentinel-2 波段（MPC 命名）
B_GREEN, B_RED, B_NIR, B_SWIR1, B_SCL = "B03", "B04", "B08", "B11", "SCL"
BANDS = [B_GREEN, B_RED, B_NIR, B_SWIR1, B_SCL]

RESOLUTION_M = 10  # B11 原生 20m，会被重采样到 10m —— 面积口径按 10m 计


# --- 站点 ----------------------------------------------------------------

SITES = {
    "mt-pleasant-wi": {
        "name": "Microsoft Mount Pleasant (former Foxconn site)",
        "operator": "Microsoft",
        "in_portfolio": True,          # 自建自有，进 M_portfolio 聚合
        "center": (42.69, -87.92),     # (lat, lon) —— 90th St & County Rd KR 粗定位
        "half_width_m": 2500,          # 先放宽，看清楚再收窄
        "aoi_file": "mt-pleasant-wi.geojson",   # ✅ Racine County tax parcels, 32 块, 2,102 ac
        "provisional": False,          # 已用 parcel 边界确认（2026-07-27）
        "start": "2022-01-01",         # Microsoft 2024 起大规模建设，留两年基线
        "notes": (
            "首栋 >1M sq ft 2026-06 已投运；2026-01 批准再建 15 座。"
            "同地块曾属 Foxconn，历史影像里已有部分建筑 —— 基线不为零，看增量。"
        ),
    },
    "new-albany-oh": {
        "name": "Meta New Albany (Prometheus)",
        "operator": "Meta",
        "in_portfolio": True,
        "center": (40.06, -82.75),
        "half_width_m": 1500,          # ⚠️ 同县有 Microsoft / Google 地块，必须收窄
        "provisional": True,
        "start": "2022-01-01",
        "notes": "AOI 必须严格限定在 Meta 的 345 acres 内，否则会混入另两家的建设量。",
    },
    "richland-parish-la": {
        "name": "Meta Hyperion, Holly Ridge",
        "operator": "Meta",
        "in_portfolio": True,
        "center": (32.36, -91.70),
        "half_width_m": 6000,          # 园区约 3500 acres，跨度大
        "provisional": True,
        "start": "2023-01-01",
        "notes": "早期/整地阶段 —— M2（清表面积）是这里的主信号，M1 会接近零。",
    },
    "abilene-tx": {
        "name": "Stargate Site 1 / Lancium Clean Campus",
        "operator": "Crusoe / Oracle / OpenAI",
        "in_portfolio": False,         # capex 不落在四大 hyperscaler 账上
        "center": (32.53, -99.71),
        "half_width_m": 3000,
        "provisional": True,
        "start": "2023-06-01",
        "notes": "仅作方法验证站：公开时间线最密，用来检验 M1 曲线形状对不对。",
    },
    "memphis-tn": {
        "name": "xAI Colossus 1 (former Electrolux plant)",
        "operator": "xAI",
        "in_portfolio": False,
        "center": (35.06, -90.11),
        "half_width_m": 1500,
        "provisional": True,
        "start": "2023-01-01",
        "notes": "反例站：厂房改造，屋面几乎不变而算力猛增 —— 专门用来暴露 M1 的失效边界。",
    },
}


# --- 建成屋面判定阈值 -----------------------------------------------------
# ⚠️ 这些是起始值，不是标定值。第一轮必须看 quicklook 逐站点调。
# 大型数据中心屋面通常是高反照率 TPO 膜 —— 亮、无植被、SWIR 相对 NIR 偏高。

THRESHOLDS = {
    "ndbi_min": -0.05,   # 建成区指数下限
    "ndvi_max": 0.25,    # 排除植被
    "red_min": 0.13,     # 仅 ndbi 模式用：反射率下限
    "albedo_min": 0.22,  # albedo 模式主判据：(B03+B04+B08)/3 亮度下限
    "ndbi_max": 0.20,    # NDBI 上限：只挡极端裸土。主力裸土过滤已交给时序一致性
                         # （0.05 会连灰色金属屋面一起滤掉 —— 见 persistent_built 注释）
}

# 场景级质量控制
# 最小连通块（像元）。10m 分辨率下：
#   1,000 px = 10 ha —— 一栋超大规模数据中心的量级
#     200 px =  2 ha —— 宽松，保留较小的附属建筑，但会漏进宽路口/大停车场
# 公路只有 1–3 像元宽，任何 >100 的取值都能把路网清掉。
MIN_OBJECT_PX = 200

MAX_AOI_CLOUD_FRAC = 0.10   # AOI 内云 + 阴影比例超过此值 → 整景弃用
MIN_VALID_FRAC = 0.90       # AOI 内有效像元比例低于此值 → 整景弃用
