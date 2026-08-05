# 站点登记表（Site Registry）

> 更新 2026-07-27：**5 个站点的街道地址已核定**（每个都有公开来源）。
> 坐标仍是**由地址推得的粗定位**，状态 `地址已核 / 坐标待定`。
> 升到 `已核` 需要再走两步：① 县级 parcel viewer 查地块边界 ② NAIP 目视确认。见文末流程。

选站原则：① 自建/自有而非纯租赁（capex 归属清楚）② 有公开时间线（有真值可对）③ 覆盖不同建设阶段。

---

## 首批 5 站点（地址已核）

### 1. `abilene-tx` — Stargate Site 1 / Lancium Clean Campus

| 字段 | 值 | 来源 |
|---|---|---|
| 地址 | **5502 Spinks Rd, Abilene, TX** | [datacentermap](https://www.datacentermap.com/usa/texas/abilene/abilene-clean-campus/) |
| 运营/建设 | Crusoe Energy（建设运营）· Lancium（园区）· Oracle / OpenAI / SoftBank（Stargate） | [DCD](https://www.datacenterdynamics.com/en/news/crusoe-begins-construction-on-second-phase-of-abilene-texas-data-center-campus-will-add-six-buildings/) |
| 规模 | 园区 1,100 acres；8 栋楼、约 **4M sq ft**、1.2 GW | DCD / DataCenterFrontier |
| 时间线 | 一期 2 栋 980,000 sq ft / 200MW+ 2025H1 通电；二期 6 栋 2026 年中完工；整体施工至 2027 初 | [KTXS](https://ktxs.com/news/local/lancium-crusoe-executives-brief-abilene-leaders-on-major-northside-investment) |
| 粗坐标（待定） | ~32.53°N, -99.71°W | 由地址推得，**精度未验证** |
| 归属注记 | ⚠️ **capex 不落在四大 hyperscaler 账上**（Crusoe/Oracle 体系）。**不进 `M_portfolio` 聚合**，但保留为方法验证站——公开时间线最密，最适合验证 M1 曲线形状对不对 |
| 状态 | `地址已核 / 坐标待定` |

### 2. `memphis-tn` — xAI Colossus 1

| 字段 | 值 | 来源 |
|---|---|---|
| 地址 | **3231 Paul R. Lowry Road, Memphis, TN 38109** | [Daily Memphian](https://dailymemphian.com/article/63250/spacex-buys-data-center-building-for-185-million) / [CoStar](https://www.costar.com/article/7380752/xai-lease-of-delta-industrial-park) |
| 运营 | xAI（原 Electrolux 厂房，2023 由 Phoenix Investors 购入后租予 xAI；后由 SpaceX 以 $1.85 亿购下建筑） | Daily Memphian |
| 规模 | 785,000 sq ft 既有厂房；另在洽 500+ acres | CoStar / AOL |
| 粗坐标（待定） | ~35.06°N, -90.11°W | 由地址推得 |
| 归属注记 | ⚠️ 非四大 hyperscaler，且是**改造而非新建** —— 屋面面积几乎不变而算力猛增。**保留为反例站**：专门用来暴露 M1 的失效边界（这条写进方法说明比多测一个站有价值） |
| 状态 | `地址已核 / 坐标待定` |

### 3. `new-albany-oh` — Meta New Albany（Prometheus）

| 字段 | 值 | 来源 |
|---|---|---|
| 地址 | **1500 Beech Road, New Albany, OH**（Licking County 一侧，SR-161 立交以南、Beech Rd 东侧） | [NBC4](https://www.nbc4i.com/news/local-news/new-albany/meet-prometheus-worlds-highest-capacity-data-center-slated-to-open-in-ohio-in-2026/) / [Meta 官方](https://datacenters.atmeta.com/ohio-new-albany/) |
| 运营 | **Meta**（自建自有 ✅） | Meta 官方 |
| 规模 | 970,000 sq ft，345 acres；Prometheus 号称首个 GW 级，2026 上线 | NBC4 |
| 粗坐标（待定） | ~40.06°N, -82.75°W | 由地址推得 |
| 归属注记 | ✅ **进 `M_portfolio`**。注意 Licking County 同时有 Microsoft（另购约 600 acres）和 Google 的地块 —— **AOI 必须严格限定在 Meta 的 345 acres 内**，否则会把三家的建设量混在一起。这是本站最大的操作风险 |
| 状态 | `地址已核 / 坐标待定` |

### 4. `mt-pleasant-wi` — Microsoft Mount Pleasant

| 字段 | 值 | 来源 |
|---|---|---|
| 地址 | **90th Street & County Road KR, Mount Pleasant, Racine County, WI**（原 Foxconn 地块） | [WPR](https://www.wpr.org/politics/mount-pleasant-approves-microsoft-deal-data-centers-foxconn-land) / [Construction Dive](https://www.constructiondive.com/news/walsh-1b-microsoft-data-center-former-foxconn-site-construction-mount-pleasant-wisconsin/693073/) |
| 运营 | **Microsoft**（自建自有 ✅，持有约 2,000 acres，首期项目约 315 acres） | WPR / CNBC |
| 规模/进度 | 首栋 >1M sq ft **2026-06 已完全投运**；2026-01 村议会批准**再建 15 座**；2024–2028 预计投入 $47 亿 | [Daily Reporter](https://dailyreporter.com/2026/06/24/microsoft-completes-supercomputer-data-center-mount-pleasant/) / [CNBC](https://www.cnbc.com/2026/01/26/microsoft-wins-approval-for-15-data-centers-at-wisconsin-foxconn-site.html) |
| **AOI（已核）** | **32 块 tax parcel，OWNERNME1 = MICROSOFT CORPORATION，合计 2,102 acres** | [Racine County tax parcels FeatureServer](https://arcgis.racinecounty.com/arcgis/rest/services/DataPortal/Parcels_NAD83_2011_STATEPLANE/FeatureServer/0) |
| 交叉校验 | 报道称 Microsoft「持有约 2,000 acres」→ 与 parcel 合计 2,102 ac 吻合 ✅ 几何面积（Albers）2,021 ac，与 stated area 差 3.8%（正常：stated 来自法律描述，几何来自数字化） | |
| AOI 文件 | `sites/mt-pleasant-wi.geojson`（溶解 + 500 m 缓冲，1,528 ha） | 本仓库 |
| 主要地址 | Louis Sorenson Rd / Frontage Rd E / Old Hwy 11 | parcel SITEADDRESS |
| 归属注记 | ✅ **进 `M_portfolio`，且是最优站点**：自有、单一主体、地方许可记录公开、正处「已投运 + 15 座待建」爆发期。**已作为 P1 管线的第一个站** |
| 状态 | **`已核`**（2026-07-27，parcel 边界 + 公开报道两个独立来源吻合） |

> ⚠️ **实测教训：外接矩形没用，必须按多边形裁。**
> 这 32 块地散布在 **5.76 × 4.88 km** 范围内 —— 外接矩形和「随手画的 5×5 km 方框」
> 一样大，中间夹着整个镇子、住宅区和别家的地。只有按多边形栅格化裁剪，
> 测的才是「这个主体拥有的土地上盖了多少屋面」。多边形只占外接矩形的 **59.7%**。
> 这条对其余四个站点同样适用，尤其 New Albany（同县有 Microsoft 和 Google 的地）。

### 5. `richland-parish-la` — Meta Hyperion

| 字段 | 值 | 来源 |
|---|---|---|
| 位置 | **Holly Ridge, Richland Parish, Louisiana**（无门牌号；场地约 5–6 英里长、1 英里宽，含 Entergy 电厂） | [Meta 官方](https://datacenters.atmeta.com/richland-parish-data-center/) / [nola.com](https://www.nola.com/news/business/meta-louisiana-ai-data-center-richland-parish/article_d1308014-c718-4c34-a75f-476a151ef1a7.html) |
| 运营 | **Meta**（自建自有 ✅） | Meta 官方 |
| 规模 | 园区约 3,500 acres（原 2,250 acres 扩容后）；近 **10M sq ft**、5 GW；承诺投入 **$500 亿+** | [LED](https://www.opportunitylouisiana.gov/news/meta-commits-more-than-50-billion-for-north-louisiana-project-becoming-one-of-the-largest-data-centers-in-history) |
| 时间线 | 预计 **2030** 全面投运 —— 目前处于早期/大规模整地 | Wikipedia / Fortune |
| 粗坐标（待定） | ~32.36°N, -91.70°W | 由 Holly Ridge 镇推得，**本站坐标最不可靠**，园区跨度大，必须用 parcel 或 Meta 官方场地图确定 |
| 归属注记 | ✅ **进 `M_portfolio`，是 M2 整地指标的主验证站**。3,500 acres 的清表在 Sentinel-2 上极其显著，是全组信噪比最高的 M2 信号 |
| 状态 | `地址已核 / 坐标待定` |

---

## 影像可用性（实测 2026-07-27，Sentinel-2 L2A via Planetary Computer）

整景云量 <10% 记为「晴空日」；同一 solar day 的多个处理版本只计一次。

| 站点 | AOI | 起始 | solar-days | 晴空日 | 覆盖季度 | 无晴空的季度 |
|---|---|---|---|---|---|---|
| `mt-pleasant-wi` | 5×5 km | 2022-01 | 123 items | — | — | — |
| `new-albany-oh` | 3×3 km | 2022-01 | 113 | 67 | 19 | **2**（2022Q1、2026Q3）|
| `richland-parish-la` | 12×12 km | 2023-01 | 188 | 115 | 15 | **0** |
| `abilene-tx` | 6×6 km | 2023-06 | 299 | 244 | 14 | **0** |
| `memphis-tn` | 3×3 km | 2023-01 | 102 | 70 | 15 | **0** |

**结论：「每季一景」的设计在所有站点都可行，没有需要绕过的空档。**
- `new-albany-oh` 的两个缺口都不是真问题：2026Q3 是当前未走完的季度；2022Q1 是基线最开头，起始日期改成 2022-04 即可。
- `abilene-tx` 晴空日 244/299（西德州半干旱气候），是全组影像条件最好的站点 —— 进一步支持把它作为**方法验证站**的定位。
- `richland-parish-la` 在路易斯安那的湿润气候下仍有 115 个晴空日、零缺口，比预期好。12×12 km 的大 AOI 也意味着它跨多个 MGRS 瓦片，单日多 item 属正常。

## 归属汇总（影响 `M_portfolio` 口径）

| 进聚合 ✅ | 仅作方法验证 ⚠️ |
|---|---|
| new-albany-oh（Meta）· mt-pleasant-wi（Microsoft）· richland-parish-la（Meta） | abilene-tx（Crusoe/Oracle 体系）· memphis-tn（xAI，且为改造） |

**这意味着 P1 命题要收窄**：原命题对照「MSFT+GOOGL+META+AMZN 合计 capex」，但聚合站点只覆盖 **MSFT 和 META**，且各只有 1–2 个站点。
**改为**：对照 **MSFT + META 两家合计 capex**，并在方法说明里写明覆盖率（这两家自建站点里我只观测了 N 个，占其自建组合的比例未知）。
GOOGL / AMZN 若要纳入，需另加站点 —— 记为 phase 1.5，不阻塞首轮。

---

## Parcel 查询配方（Mount Pleasant 已跑通，其余站点照搬）

美国各县基本都用 ArcGIS，**都有可直接查询的 REST 端点** —— 不用点网页地图，
按业主名直接查，一次拿到全部地块的几何。这比目视勾边快一个量级，且可复现。

**第一步：找端点。** 搜 `<County> County <State> ArcGIS REST services parcels FeatureServer`。
Racine 的是：
```
https://arcgis.racinecounty.com/arcgis/rest/services/DataPortal/Parcels_NAD83_2011_STATEPLANE/FeatureServer/0
```

**第二步：看字段名**（各县不统一，威斯康星用 WLIP 标准 schema）：
```bash
curl -s "<ENDPOINT>?f=json" | python3 -c "import json,sys;[print(f['name']) for f in json.load(sys.stdin)['fields']]"
```
Racine 的关键字段：`OWNERNME1`（业主）· `PARCELID` · `SITEADDRESS` · `STATEDAREA_1`（acres）

**第三步：按业主名查几何，直接要 GeoJSON**（ArcGIS 10.4+ 支持 `f=geojson`）：
```bash
curl -s -G "<ENDPOINT>/query" \
  --data-urlencode "where=OWNERNME1 LIKE '%MICROSOFT%'" \
  --data-urlencode "outFields=PARCELID,OWNERNME1,SITEADDRESS,STATEDAREA_1" \
  --data-urlencode "returnGeometry=true" --data-urlencode "outSR=4326" \
  --data-urlencode "f=geojson" -o parcels.geojson
```
注意：`UPPER()` 在这个服务上会报 400，直接用大写字面量匹配即可。

**第四步：溶解 + 缓冲 + 存盘**，并**用公开报道的持有面积做交叉校验**
（Racine 案例：parcel 合计 2,102 ac vs 报道「约 2,000 ac」→ 吻合，查询可信）。
面积对不上就说明业主名匹配错了或漏了子公司持股主体 —— 这一步不能省。

**各站点对应的县：**
Taylor County TX（Abilene）· Shelby County TN（Memphis）· Licking County OH（New Albany）·
~~Racine County WI~~ ✅ 已完成 · Richland Parish LA（路易斯安那用 parish，可能没有在线 parcel 服务，
需回退到 Meta 官方场地图或 Entergy 并网文件）

---

## 坐标核定收尾（每站还剩两步）

1. **Geocode 地址** → 得到初始点（前四站有门牌号或路口，直接可做；Holly Ridge 需用 Meta 官方场地图或 Entergy 并网文件）
2. **县级 parcel viewer 查地块**：Taylor County TX · Shelby County TN · Licking County OH · Racine County WI · Richland Parish LA。拿到 parcel 边界 = 权威依据
3. **NAIP 目视确认**（Planetary Computer 可取）：确认地块上确有大型工业建筑或大面积清表
4. QGIS 勾 AOI，外扩 500 m 缓冲，存 `sites/<slug>.geojson`，EPSG:4326
5. 地址 + parcel 两个独立来源指向同一地块 → 状态改 `已核`

**New Albany 是唯一需要格外小心的**：同县有 Microsoft 和 Google 地块，AOI 画大了会污染数据。

---

## 排除的站点类型

- **第三方 colo 代建**（Vantage / QTS / CyrusOne / Aligned）：capex 不落在 hyperscaler 账上，不进聚合
- **园区内多租户混用**：无法归到单一主体
- **中国站点**：见 PLAN.md —— 因竞争格局变化，已从 phase 2 提前考虑
