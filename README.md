# Orbital Capex

用免费卫星影像测算重点 AI 数据中心站点的建设进度，把季度披露的 hyperscaler capex 变成一条**周频、可证伪、带时间戳**的先行指标。

**状态：Building（2026-07-27 立项，尚无结果）**
对外描述一律用「Building」/「正在搭建」，在 `predictions/` 里出现第一次已打分的预测之前，不得声称任何有效性。

---

## 它是什么

- 数据：Sentinel-2（10 m / 5 天）+ Landsat 8/9 热红外，全部免费
- 指标：M1 建成屋面面积 · M2 整地面积（先行）· M3 热排放代理（方向性）
- 站点：5 个美国自建超大规模数据中心站点（见 `sites/registry.md`）
- 校验：与 MSFT/GOOGL/META/AMZN 合计 capex 做方向与滞后对照

## 它不是什么

- 不是全行业 capex 估计（覆盖率有限，只声称所观测站点组合）
- 不是服务器采购的代理（测的是土建先行段，领先 capex 确认 2–4 个季度）
- 不是实时监控产品

## 与 ai-research-tracker 的关系

不是新框架，是给 tracker **指标 #1（AI 收入增速 vs 折旧/capex）补一条自采的一手数据源**。
tracker 的 capex 数据是季度的、公司给的；这条是周频的、自己采的。

## 目录

- `PLAN.md` — 完整项目方案（先读这个）
- `sites/registry.md` — 站点登记与坐标核定方法
- `predictions/TEMPLATE.md` — 事前预测卡模板（commit 时间戳即证据）
- `notebooks/` — 数据管线
- `data/` — 影像缓存与中间产物（应 gitignore）

## 铁律

**采集自动化，判断永不自动化。** 影像下载与指标计算可脚本化；站点取舍、曲线解读、预测撰写全部手动。
