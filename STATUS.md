STATUS.md — 跨 session 运行记忆

做完就改本文件，一条一句话，写完即止。最后更新：2026-12-07 CST

## TODO

### P0.5 个股（数据层已通，剩三件）

- [ ] 公司变坏分档 0/1/2：按公司质地分档，不看 ERP 分位；字段还没建
- [ ] 成本回撤 −15%：只在报告打标志，不接交易链
- [ ] 个股价复权：现用不复权（与券商成本同口径），除权日回撤/均线信号可能失真

### P0.6 档位口径（2026-11-27 落地 10%，2026-12-08 改等比）

- [x] 档距统一到 10%：`grid/grid.py`、`grid/grid_plan.py` 的 `STEP` 由 5.0 改 10.0
- [x] 2026-12-08 等差→等比：第 n 档 = `基准 ×(1−10%)^(n−1)`，基准取 `last_buy`（上次成交价，缺省回落 `anchor`）；档数由 −40% 反推，等比 10% 为 6 档（最深 −40.95%）
- [x] 回归脚本 `grid/grid_check.py`：A1 深度 / A2 档数 / A3 不跳档 / A4 单调；无 `grid_state` 时用合成基准价（1.0、3.36）自检，当前 PASS
- [ ] 云端 Secret `GRID_STATE` 需补 `last_buy` 列（不补也能跑，档位会从首笔 `anchor` 起算，与已成交档数不符）
- [ ] 手动在桌面留一份新档位表，替换 2026-11-12 那份 5% 版

### T1–T5 双仓待办（2026-12-07 状态）

- [x] T1 日报顶部结论行：fd `generate_report.py` 首行出「今日 N 只到价 / 今日无动作」；2026-12-07 补排版（段落空行分隔，Server酱 单换行会折成空格）
- [x] T2 两仓融合：ERP 侧 18 组 `target_price`/`gap_pct` 旧字段物理删除（`0b180d7`）；候选池价位表上线（`45d730d`），运行时读 fd 正本缓存
- [x] T3 个股价位两档：有作者目标价用作者价、利差只做门槛；无作者价用利差隐含价 `DPS/(10Y+3pt)`（`e7f03bd`）
- [ ] T4 ETF 价位层：仍待用户拍板「能否不设目标价、只设档间距」，暂挂起，不做设计
- [ ] T5 价格体系回测：ERP 侧 208 份快照已完；缺 8-01 起成交与 19 只基金，三路径 A/B/C 未跑

### P1 建议可验证性（2026-11-27 新增）

- [ ] 每日建议结构化留档：生成端直接追加 CSV（日期/标的/分位/动作/买点/还差%），不再靠事后解析 HTML——报告模板已换过 3 轮，8 月以前的快照大多解析不出来
- [ ] 动作类建议评估：现仅 11-10 起 17 个交易日，样本不足；攒满 2~3 个月后跑 `analysis/advice_validation.py`
- [ ] 个股分位加绝对水平约束：603833 在 ERP 0.02%（绝对值极低）仍被判 98 分位"极低估"，随后 250 日跌 63%——个股上分位需叠加绝对水平或质量分档

### P2 数据质量

- [ ] 新鲜度校验：抓取失败会覆盖旧值，且只覆盖部分列
- [ ] EWQ / EWG / EWJ / EEM 历史 PE 是估算值，需更准数据源
- [ ] akshare 升级：现锁 1.20.40，升级前先适配 4 组旧名——`stock_zh_index_hist_csindex`→`index_hist_csindex`、`fund_etf_fund_info_em`→`fund_exchange_nav_hist_em`、`stock_zh_a_hist`→`stock_zh_a_hist_em`、`stock_info_global_em`→`stock_news_global_em`；`index_zh_a_hist` 新名待定位

### P3 待评估

- [ ] 加其他信号指标——先想清楚解决什么问题，别为加而加
- [ ] `feature/pe-band-demo` 未同步 main
- [ ] AI API 迁移后观察 1–2 天日志
- [ ] 日报「历史体检」一行——结论一致且规则已写明，重复是噪音，暂不做

## 变更日志

| 日期 | 变更 |
| 2026-12-08 CST | 档位成本表主本迁移：由 Secret `GRID_STATE` 改落库 `fund-daily-report/config/grid_state.csv`（private 仓，字段 code/name/anchor/etf_code）；`daily_trade.yml` 与 `verify.yml` 改为 `FD_GH_TOKEN` + raw API 拉取，Secret 仅作兜底；本地 `data/grid_state.csv` 仍 gitignore。改成本只需改主本一行并 commit |
| 2026-12-08 CST | 档位引擎等差→等比（定稿）：`grid/grid.py` 与 `grid/grid_plan.py` 第 n 档改为 `anchor ×0.9^k`；基准 `anchor` 按持仓状态两种来源（持仓=券商买入均价，未持仓=分位首触价），定了不改、做 T 不影响；10% 档距档数由 5 改 6（最深 −40.95%）；`grid/grid_check.py` 四条断言按等比重写，且无 `grid_state` 时用合成基准价自检公式；README「仓位框架」段删掉已废止的冻结锚/等差说明，改为正式等比口径与选型依据；`grid_state.csv` 不引入成交价列，档位只依赖冻结的 anchor。依据：fd 仓同口径等差 vs 等比对照，等比 1/2/3 年高 0.4/0.6/0.9 点、平均成本低 0.5 点，且等差深档价格归零失效 |
| 2026-12-08 CST | 删除 `backtest/`（backtest_grid / backtest_stoploss / backtest_check 与 results/），回测口径统一到 `fund-daily-report` 仓 `backtest/lt/`；本仓只算分位与仓位 |
|---|---|
| 2026-12-07 CST | 个股移出 ERP 分位：详情页改「分红口径」唯一决策块（股息率−10Y 利差、DPS、作者目标价或利差隐含价、6% 余量），分位块/评级/trend 移出，个股不再上条形图；`build_candidate_price_block()` 给 18 只候选补「距买点」视图；config 18 组旧 target 字段物理删除 |
| 2026-11-15 CST | akshare 止血：19 只 A 股指数 PE/收盘连续 3 交易日空行。根因 `requirements.txt` 未锁版本，云端每次装新版；1.20.41 起接口批量改名，旧名报 AttributeError 静默断链。锁 `akshare==1.20.40`（旧名保留的最后一版，1.20.43 已缺 ETF 净值与全球快讯），代码不动，新版适配列入待办 |
| 2026-11-12 CST | 黄金接实际利率（TIPS）：518880 是商品 ETF 无 PE，ERP 用错工具，改用名义 − 隐含通胀预期。新建 `fetch/fetch_tips.py`（DFII10 + DGS10，15 秒 timeout + 3 次重试，失败不覆盖旧文件且 exit 0）；`prepare_all_data.py` 加调度；`grid.py` 加 `_gold_context()` 表尾背景段（不新增列，样本 <500 条不输出）。判定用历史分位（2.66%，98.6 百分位，中位 1.07%）。不做：分位体系、告警、黄金 ERP、买卖动作 |
| 2026-11-12 CST | 网格锚统一「买入均价」：13 只取券商持仓页买入均价并冻结（「本价」含历史卖出盈亏，不是成本）；补 518880（9.0280），移 600600 青啤（已清仓，TOTAL → 429,301.91）；黄金并入 `etf_price.csv` 取价链（`PRICE_ONLY_LIST`） |
| 2026-11-12 CST | EEM 利率口径：`config.json` 的 `bond_code` 改 US10Y，Bond_Yield_10Y 与 ERP 按 SPY 文件的 US10Y 逐行重算（5037 行）；ERP 5.08%→1.56%、分位 78.2%→14.8%，增量重跑不回退 |
| 2026-11-12 CST | 海外 7 只补齐长历史：`erp_SPY.csv` 5619 条（2005-01 起）、`erp_EEM.csv` 5348 条（2006-03 起），七只价格序列全覆盖 |
| 2026-11-27 CST | 档位档距 5%→10% 统一（T6）：系统口径与实际东财条件单对齐；档数改由 −40% 深度反推，8 档固定改为 5 档；新增 `grid_check.py` 四条断言 |
| 2026-12-10 CST | 网格档位改为「锚（冻结）+ 等比 10%」，且不再单独占段：接在决策仪表盘每只判据行末尾（`锚 X（冻结） · 下一买点 Y（第 n 档，还差 Z%）`），Markdown 与 HTML 同源；anchor 存 Secret `GRID_STATE`，workflow 每天还原；ERP 分位 <25% 的持仓置顶汇总。执行侧手工设东财条件单 |
| 2026-11-11 CST | 个股接入：600585 / 601006 / 600600 进 config，PE 走百度源（`pe_source=baidu_stock`，周频），日线收盘填 `IndexClose`；单档 5,000（`describe_zone` 按 source 分流，指数/ETF 3,000）；个股动作改分红口径，不再用 ERP 分位，避免两套结论打架；云端 dry_run（run 42963711231）验证三只出档位行 |
| 2026-11-11 CST | 6% 单只上限接真实分母：`tools/portfolio_snapshot.py` 解析月度复盘总资产 → `data/portfolio_total.csv` → Secret `PORTFOLIO_TOTAL`；日报给「6% 上限 / 占比 / 还可加或已超」，超 45 天标基准偏旧；ETF 代码经 `_load_etf_map()` 回退，13 只全覆盖。基准 429,301.91，海螺 6.64% 曾超限 |
| 2026-11-11 CST | 修个股 ERP 历史缺失：增量只拉近 30 天国债 → 仅 31 条，P25 与 P10 几乎重合；改为首次建库/历史不足 500 条借 000300 的 CN10Y 全历史，修复后 2834 条 |
| 2026-11-11 CST | 网格脚本移入 `grid/`（`grid.py` 出表、`grid_plan.py` 供日报），与 `backtest/` 并列；`erp_position.py` 导入改 `grid.grid_plan` |
| 2026-11-10 CST | 间距回测按等差口径复算（首笔 −5%/−10%/−15%）：一致 12 / 偏离 5，标的与几何版相同；港股通互联网差距 5.1→3.9 个点不再算偏离，结论不变 |
| 2026-11-10 CST | 回测代码与结果收进 `backtest/`（3 个脚本 + `results/`），路径改基于仓库根的绝对路径；根目录只留主流程脚本 |
| 2026-11-10 CST | 批量体检国内 20 只：一致 12 / 偏离 5，偏离标的（科创50、中证医疗、军工龙头、中证旅游、新能电池）全为回测期深跌的行情产物 → 维持统一标准；路线图并入本文件，删 TODO.md |
| 2026-11-10 CST | 新增 `backtest_stoploss.py`、`backtest_grid.py`，结论：不设价格止损、维持 5% 间距；只作规则体检，不接日报 |
| 2026-11-10 CST | 按投资规则重构：删热榜人气信号；仓位改「ERP 分位 → 档位 → 一档定额」；减仓/清仓/止盈不再产出（summary 强制 level 0） |
| 2026-11-10 CST | ETF 执行质量删价格/量背离与资金加速度，成交额分位改归 A 段下单成本口径；README 清理停用模块 |
| 2026-11-25 17:15 CST | 告警链路加固：新增 `scripts/notify.sh`（校验 PushPlus 返回体 code，非 200 写 `logs/alert_delivery_fail.log` + 桌面通知兜底）；新增 `scripts/dailypull.sh` 替代 plist 内联命令（冲突必告警，`data/` 内冲突自动取远端版本后继续，非 `data/` 冲突 exit 2 交人工）。实测：data 冲突自动清理 exit 0、README 冲突 exit 2、无效令牌 code=903 被捕获 |
| 2026-11-25 17:20 CST | 本地抓取任务真正停用：11-09 只做了 unload、plist 仍留在 LaunchAgents，重启后被自动重载复活，11-25 17:00 撞上 11-12 `git stash pop` 残留的 5 个 UU 冲突并推「工作区冲突」假告警；已 bootout 并把 plist 移到 `~/Library/LaunchAgents/_disabled/`，冲突按「数据文件以远端为准」清掉，前复权仍由云端 18:30 产出（实测已到 11-24） |
| 2026-11-09 14:55 CST | 前复权改云端产出：入 `QUANTDASH_API_KEY` + quantdash 依赖，`etf_price_adj.csv` 补到 11-09；本机 `fetch_and_push.sh` 停用，云端成唯一写入方 |
| 2026-11-09 13:10 CST | 价格源按新鲜度选（前复权滞后 >5 交易日回退未复权并标注）；价格过期时减仓/止盈/清仓降为「信号暂停」；新鲜度按内容日期校验，error/warn 两级 |
| 2026-11-09 11:20 CST | CI 改 python 3.11（3.10 遇 504）；修 980032 `timedelta` 报错；单标的异常写入 freshness |
| 2026-10-14 | 修 freshness `.normalize()` 异常；980032 改理杏仁源；930794 streak 误报重置；加 ERP 条形图并嵌入微信推送 |
| 2026-09-08 | QQQ PE 改由 Grok 定时任务写 Actions Variable `QQQ_PE_TODAY` |
| 2026-09-03 14:15 CST | 前复权接入 QuantDash（`adjust=forward`，Key 在仓库外，本地节流 9 次/分钟） |
| 2026-09-03 10:24 CST | 价格风险模块加安全回退：无前复权缓存时用未复权价并提示信号失真 |
| 2026-09-02 16:17 CST | 前复权改本地 `fund_etf_hist_em(adjust=qfq)` 产出，云端只消费缓存；删 Actions 回填 workflow |
| 2026-08-31 15:02 CST | 云端兜底粒度：本地完整成功只跳过 `simple_etf_metrics`；下行失败标的留旧值并标 stale |
| 2026-08-31 14:44 CST | 定「本地优先、云端兜底」：先拉干净基线再抓，四个文件一次提交；云端延后 18:00 |
| 2026-08-28 | ETF 指标请求日期统一 Asia/Shanghai |
| 2026-08-07 | `fetch_and_push.sh` 改本地优先；修并发崩溃（MAX_WORKERS=1）与 akshare 版本过低 |
| 2026-08-06 | 净值/指数改增量拉取（缓存 + 5 天缓冲）；行情受新浪限制仍全量 |
| 2026-08-05 | 报告精简（仓位建议加 ERP 值、表格折叠、换行修复）；决策仪表盘估值分档下加「胜率×赔率」标签 |
| 2026-08-04 | 修 ETF 价格 8/2 起冻结；云端定时恢复；HSTECH 估值口径改 PS/PSY |
| 2026-08-02 | 修微信推送不校验响应体（200 但未送达）；目录重组为 `fetch/` + `analysis/` |
| 2026-07-06 | 弃用 pi-mobile；QQQ PE 改 Claude Cowork 定时；指数数 21 个口径修正 |
| 2026-07-02 | 新增有色 512400、半导体材料设备 588710，回填历史 |
| 2026-06-10 | 删无效 plist；`gh auth login` 完成；QQQ PE 改 `gh variable set` |
| 2026-06-08 | launchd 上线（17:00 触发）；初始化 CLAUDE.md / STATUS.md / KEYS.md |
| 2025 | 持仓分类映射、稀土/中美互联网等指数、HSTECH PSY 口径、ERP 历史采集 |
| 早期 | 胜率赔率仓位框架、ETF 执行质量、Shiller CAPE、ERP 斜率、三级止损/止盈、基本面暴雷预警、决策仪表盘、Pages 部署、AI 趋势解读 |
| 早期 | 修 SPY 全量重建冲掉增量数据；修胜率分位未剔空值偏低；修红利两只 ETF 代码重复映射 |

> launchd / plist 相关记录仅作审计轨迹，已停用。

### 2026-11-27 个股「合理买入价」接入报告（价位层）
- 正本唯一：fund-daily-report/target_price/config.json（56 只，updated 2026-11-17），ERP 只读不维护第二份。
- 新增 `fetch/stock_target_price.py`：三级来源（本地 → raw → GitHub API 需 FD_GH_TOKEN），失败沿用缓存并 WARN，无缓存才 exit 1；产出 `data/stock_target_price.json`。
- 新增 `report/target_price.py`：`build_target_price_suffix(code, price, zone_pct)` → 行尾并列提示（已到价/未到价/分位偏便宜但高于买入价 ⚠️），无目标价返回空串。
- `erp_position.py`：个股（is_stock）在观察池摘要行与持仓 md 尾部追加该后缀；动作层完全不变，到价判定唯一＝现价≤买入价，价用不复权收盘（erp_*.csv 的 IndexClose）。
- `.github/workflows/daily_trade.yml`：Prepare 之前新增 Fetch stock target price（注入 FD_GH_TOKEN）。
- 未做：微信推送不含目标价（按批准口径）；非持仓 ETF 价位层待定口径；不做目标价反推分位阈值。
