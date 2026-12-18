# GRID 实测验收与数据字典

2026-12-18。固定 [starter af23558](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/tree/af2355877299e99b27e247951415e6fb5a40fc82)，核对[格式](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/README.md)、[补充字段](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/val-ability-supplements/README.md)及[许可](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/LICENSE.md)。用户已确认注册、合资格、同意许可和本地解析。外部目录保存版本号、官方说明与索引、44 对压缩文件。只向报告输出不可还原汇总，单回合证据限本地。

## 五项硬问题

1. **计时与坐标可用，但精度有上限。** 11 个系列全图共有 16,636 条 player-used-ability，全部可读事件施放者二维坐标和整数秒游戏钟。16,619 条封包时间具有非零毫秒部分。用 occurredAt 减本回合冻结结束时刻得到相对毫秒；它是事件时间差，不能承诺服务器 tick 精度或校正暂停。补充表有插值三维释放点、视向和速度。无通用最终落点、作用范围或命中证明。214 ms 的先后尤其不能解释为人类反应延迟。
2. **无连续全员 tick 轨迹交付。** 主流中技能、伤害、击杀等离散事件可含位置，结构事件有较完整快照。技能补充文件仅给施放附近的采样帧。quality 为 ok 且双帧齐备时，2025 VCT Americas 5,417 条帧间隔中位 1,000 ms，GC NA 12,001 条为 201 ms。前者不适合精密投射复原。缺失侧帧、超限间隔一律不展示其插值。
3. **交互部分可复原。** 11 系列全部地图中，3,620 条击杀有 3,601 条落在冻结结束至判胜，双方队伍 ID 均可连接。若受害者另一名队友在同回合随后击杀原击杀者，按回应击杀去重，2/3/5 秒内分别为 529/648/798 次。候选补枪不能证明视野或即时协作。击杀的玩家差量合计 1,374 次普通助攻增量。未找到可靠闪光助攻、具体致盲对象和持续时间。全文 blind 命中对应 blindside 名称，非被致盲状态。抽样未见非空 statusEffects 列表或独立摧毁事件，不宜把 structuresDestroyed 当作道具摧毁日志。15,350 条玩家对玩家伤害都有来源条目，包含技能名与武器名，97 个来源条目标为 unknown。来源不等于能唯一对应到某次施放。
4. **单队单图通常只有几十回合。** 全量有效完赛索引 1,983 张图，比分合计 40,595 回合。按 team ID × map 排除未出场组合，1,094 个组合的四分位数为 24 / 56 / 93，249 个达到 100 回合。这里未拆年份、阵容、版本与攻守，拆分后样本更少。Cloud9 在 Lotus 为 289 回合，Cloud9 GC 为 147，禁止合并。局数按比分合计，一局算一次，转为队伍样本时双方各有一条。
5. **覆盖不均。** 857 个系列索引中，VCT Americas 106、多伦多大师赛 24、Game Changers 727。GC 包括 LATAM 229、NA 189、BR 130、EMEA 75、JPN 28、SEA 24、Championship 18、KR 和 Pacific 各 14、Oceania 6。详见[赛区与年份](COVERAGE.md)。

## 有效完赛图与版本清单

按元数据原始标识分组。Haven 396、Lotus 330、Split 221、Ascent 184、Pearl 174、Sunset 138、Bind 127、Icebox 115、Fracture 92、Corrode 78、Breeze 73、Abyss 52、Summit 3。保留 summit 原值，未擅自映射正式名称。32 个版本见下表，逐版图数可从本地 audit.json 复算。

| 主版本 | 实际出现的次版本 |
|---|---|
|10|00、01、03、04、05、06、07、08、09、10、11|
|11|00、04、06、07、09|
|12|01、02、03、04、05、06、07、08、09、10、11|
|13|00、01、02、04、05|

## 数据字典与限制

| 层 | 字段、量纲与具体用途 | 失败处理 |
|---|---|---|
| 索引 | series_id → event / file / ability_supplement。games 用 title、series_id、session、game_id、map、patch、started_at、两队 ID 和比分 | 必须为 val、session_valid 和 finished 均真。有效完赛也可能有回滚 |
| 人员 | rosters 通过同一对局键加 team_id 取 active 的 player_id 与 character_name | 标识符按字符串，人员及特工集合均锁定。未控制同一阵容内部换人操控特工 |
| 封包 | seriesId、sequenceNumber、occurredAt、events[]。每次 grid-started-feed 重新计数 | 序号间断停止。一个封包共享时间，不能用序号制造先后 |
| 事件 | id、type、actor.id、target.id、includesFullState、seriesState、seriesStateDelta | 仅在冻结结束完整快照取回合和装备。局部状态不作全量替换，未知回滚隔离 |
| 回合 | segments 的 sequenceNumber 与 teams.side，冻结结束 loadoutValue 取双方装备值，team-won-round 的 actor 为胜方 | 核对连续回合号、总数和己方得分。2 万阈值仅作敏感性分层 |
| 技能 | actor 为施放者，target 为技能标识；补充 grid_event_id 连接 events[].id，并核对时间、人员、技能、系列与目标游戏 | 不用技能名反推按键、落点或成功。在目标时窗内存在未归属的本队补充记录则隔离 |
| 位置 | interpolated.position 为厘米，view 为方向，frame_before/after.offset_ms 为相对时间差，quality 为质量 | 不合格时保留可核实的时间、隐藏位置。现阶段不估算落点 |
| 派生 | ms 为相对冻结结束毫秒，first_loss 为任一方首次消减事件，dirty 为数据排除标记，win 仅作事后描述 | 未成对不等于没放。复活、假死、临场意图和精确路线未建模 |

## 分母与质量

深审计只取首次 11 对文件的全部地图。41,139 个封包、42,810 个事件、17,985 条补充记录。16,615 / 16,636 个技能事件连接成功（99.87%），21 条缺补充；另有 1,370 条仅在补充内。已连记录中 16,536 条 ok、75 条 gap_exceeded、4 条 missing_after。不存在孤立的已标记连接，未发现重复事件 ID、序号断裂或连接字段冲突。10 个撤销事件来自开局结构回退，515 次回合开始只得到 513 次冻结结束和判胜。目标 Lotus 227 回合的两队样本分开处理，未触发数据排除。

其余 10 系列为独立 VCT 案例，23 系列用于多伦多普适性检查。全体 44 系列没有共用上段的质量率。多伦多 4 张有效图因未支持的撤销路径整图排除，双队任务共 8 次排除，存在选择偏差。核查脚本 audit_val.py、grid.py、replicate.py、international.py。临时文件夹可能被系统清理，可用 fetch.ps1 重取指定版本。
