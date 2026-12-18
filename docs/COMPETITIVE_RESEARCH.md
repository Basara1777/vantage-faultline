# 竞争研究与创新性判定

核查日为 2026-12-18，范围限公开可查材料。对外宣传与路演前需要重查，参赛仍在进行。

## 结论

建议 **PIVOT 至多人技能执行偏差复核**。让教练从一个稳定出现的双人释放组合进入两条对齐的回合时间线，找出同一组人在哪些回合交换顺序、间隔拉长，看到例外和数据断点，再决定是否调录像。若只有单系列支持，只提供该场的探索性对照。暂缓推断「谁是单点故障」「破坏这一步胜率会降多少」。

- 「发现技能序列」已有同届明确主张。「识别战术漏洞」「给出训练优先级」在上届出现过。展示时间轴、回合证据、基准、留出验证和置信区间均有同届先例。
- 更近的竞争来自三种能直接读到代码的实现。Bait 把一串投放转成防守轮转触发器，Round Barcode 以单技能找重复时空热点，Cirrus 对特定防守布置比较对抗组和非对抗组结果。FAULTLINE 的增量要落在**同队不同释放者之间的相对时差、同类回合对照和可推翻的候选依赖**上。
- 在抽查范围内，未核实已有成熟工具将真实多人的重复技能链、经复核的战术约束、逐回合偏离定位与跨系列赛结果验证打通。私有队内系统、商业付费层及未公开作品均可能重叠。现阶段不能声称首创、独家或评奖优势已成立。

## 证据范围和成熟度

[本届官方图库](https://cloud9.devpost.com/project-gallery) 在核查时提示主办方尚未发布。下表将本届 Devpost 项目页、作者在 GitHub 自述参赛和往届材料分开。Devpost 挂名不能证明资格、评审或获奖，仓库存在也不能证明正式提交。

1. 用 Devpost 本届全称及 GRID、VALORANT、scouting、utility、sequence、各项目名检索。逐一对照项目页的赛事关联。Noise Floor 的直接页面读取不稳定，依据公开索引正文及 GitHub 文件。排除同名旧届比赛和其他赛道。
2. GitHub 公开仓库搜索均加 `created:>=2026-11-17`，按 [cloud9 valorant](https://github.com/search?q=cloud9+valorant+created%3A%3E%3D2026-11-17&type=repositories)、[valorant jetbrains](https://github.com/search?q=valorant+jetbrains+created%3A%3E%3D2026-11-17&type=repositories)、[valorant scouting](https://github.com/search?q=valorant+scouting+created%3A%3E%3D2026-11-17&type=repositories) 三组分别得到 67、59、62 条，按仓库全名去重后只读筛查 86 份 README，包含无关、未提交、重复作者及早期项目。**86 不是作品数。** 关键词覆盖 sequence、motif、chain、coordination、co-occurrence、combo、vulnerability、failure mode、dependency graph、anomaly、process mining 等。另以 in:readme 组合检索 utility sequence、ability sequence、sequences、utility chain、anomaly、coordination 等，补入 ORACLE、Tell。旧仓改版、非英语、未提关键词和未索引项目会漏检。
3. **源码**为静态阅读指定提交的公开文件，能确认局部算法。**自述**指项目页或 README 的主张。**上架 / 产品页**表示有分发、价格或使用入口。三者均未在本次独立运行、复算或验证实战效果。不以仓库自报的测试数量、场次数、时间节约和提升幅度打分。以下源码链接固定到核查提交，未将任何外部代码或比赛数据移入项目。

## 本届公开项目对照

| 项目 | 成熟度与可复核能力 | 与 FAULTLINE 的交叉和边界 |
|---|---|---|
| [Bait](https://devpost.com/software/bait-1avmr7) | [触发器](https://github.com/suganthikannan093-hue/bait/blob/4bb51c68cde0099e2ef5807a4403486652394629/bait/triggers.py)、[验证](https://github.com/suganthikannan093-hue/bait/blob/4bb51c68cde0099e2ef5807a4403486652394629/bait/validate.py#L10-L42)。区域内施放按相邻间隔默认 4 秒聚合，按数量构造触发器。按日期留出后段系列赛，计算 C-index 和 Brier。 | **高**。已从多次释放研究防守离点。触发器聚合处未强制不同选手，连续三次的总跨度也可能超过 4 秒。保留每一对释放者、技能身份和方向才有清晰增量。 |
| [Cirrus](https://devpost.com/software/cirrus) | [源码](https://github.com/zuhairhalawa/cirrus-scout/blob/1a224867a4db2fd9c1c41a5514f5394594c70c52/scout/analysis.py#L731-L779)。利用进攻施放点与方向近似判断有无早期对抗，同一防守热点下比较两组攻方胜率，设置组样本下限并计算两比例 z 值。 | **高**。已有条件结果差与回合复核。方向近似不能证明技能命中。新工作应在同队同类流程内区分偏离，并控制对手与经济结构。 |
| [Tell](https://devpost.com/software/tell-i5lbtc) | [源码](https://github.com/harishwaranvijayakumar-code/tell/blob/3509a0033c7d8f41a99c696be8f7f7642611e2d7/src/engine/analyzer.js#L25-L106)。合并提供的开始时间和持续时间区间，计算前 25 秒的空窗及两份配置差异。项目页明确示例为演示数据，官方事件自动适配列在后续。 | **高**。时间差比较本身已存在。不要把两次释放间隔显示为无人覆盖时长，后者需要有效持续期、覆盖区域和命中证据。 |
| [ORACLE](https://devpost.com/software/oracle-tactical-intelligence) | [自述](https://github.com/ObiwanKenobee/cloudx9/blob/29cfa7ed4d563c8d0f23fc1797dfd69c31f09525/README.md) 中 Tactical X-Ray 明列技能使用序列、进点和回防模式。[后端服务](https://github.com/ObiwanKenobee/cloudx9/tree/29cfa7ed4d563c8d0f23fc1797dfd69c31f09525/backend/app/services) 可见用首杀率、进攻下包率等阈值触发弱点提示。 | **高概念重叠**。在抽查的四个服务文件中未核实自动技能序列挖掘、多选手约束与样本外复现。不能把序列识别本身当作创新。 |
| [Noise Floor](https://devpost.com/software/noise-floor) | [源码](https://github.com/PravinrajV/noise-floor/blob/98c3fea81ef773d7f94c636323f709e23e1916c0/core/noise_floor/walkforward.py#L20-L105)。按类型、地图与场景滚动构造先验，同一时刻的结果在预测后才计入，比较队伍与总体预测，保留复核标签。 | **高验证重叠**。即使项目自报部分侦察项弱于联盟基线，也不能据此推断双人时差无效。需自行做同题基准比较。 |
| [SkyScout](https://devpost.com/software/skyscout-clmg1d) | 自述含按回合口径、聚类区间、单场集中度、证据类型和失效条件。核查版本明确使用合成演示，GRID 导入尚待接入。 | 已有可证伪卡片设计。建议把候选边在后续系列赛未复现、样本不足、遥测缺口分开显示。 |
| [Sightline](https://devpost.com/software/sightline-v1hjne) | [源码](https://github.com/chinesepowered2/hack-c9-sightline/blob/420ed3ef0b9f968392ecaa02551160f434c090fb/pipeline/src/sightline/counterplans.py#L114-L142)。按支持率及最低回合数生成规则式反制卡，输入含布置、狙击时间窗和手枪局。 | 自查、备战卡和门槛均有先例。规则建议不能替代跨人边的验证。 |
| [SiteSight](https://devpost.com/software/sitesight-valorant-3d-utility-operator-scout) | [源码](https://github.com/GGGODLIN/sitesight-c9/blob/dbbaf753f6db5f4d674b2bf220565f96e41153ba/etl/build_aggregates.py#L174-L196)。投影函数按水平瞄准向量归一化，沿给定距离外推并裁至边界。 | 三维展示有竞争，投影点仍属模型估计。只展示可追溯的释放位置和时间可避免混淆。 |
| [Prefire](https://devpost.com/software/prefire) | [源码](https://github.com/pineapplesour/prefire/blob/824f43f603da42a4c17a17bf6e8c4f9dd92fd50e/pipeline/aggregate.py)。按选手、技能、时段、位置累计，使用集合对回合中的重复项去重，另有 Operator 分期。 | 回合分母和分时呈现已常见。检验对象要从单项频率推进到跨角色联合分布。 |
| [Scout Sheet](https://devpost.com/software/scout-sheet) | [源码](https://github.com/jagadish2606/scout-sheet/blob/c6a28b0c455733fce2a6bb7f7f7dee8be916c84f/analysis/landing.py) 含基于区域可行走估计与射线推进的落点启发式。项目页提供热点、持枪与反制卡说明。 | 对手摘要已有覆盖。报告须保留观测类型和原始证据，不能把推算当实测。 |
| [Cloud9 Tactical Scouting](https://devpost.com/software/cloud9-tactical-scouting) | [源码](https://github.com/boowenchen/cloud9-val-tactical-scouting/blob/1060677ebd7424e2801ecdfb2e9a5f28a6fbe831/etl/build_val_scouting.py#L597-L642) 有按购买情境排名的自查与对手卡。项目页另述 Fisher 检验与多重比较校正，此处未独立复算。 | 已有相对联盟异常检测。需要回答某次执行在自己相似回合中偏离多少。 |
| [VALORANT Tactical Scouting & Operator Profiler](https://devpost.com/software/valorant-tactical-scouting-operator-profiler) | 自述应用事件与补充坐标联结、重复布置聚类和经济分组，托管预览为合成模式。 | 布置聚类与技能分时已有先例。未确认跨人依赖边。 |

### 补充公开仓库

以下只按代码或作者说明归类，无官方参赛名册背书。同名仓库保持分离。

| 项目 | 核查结果 |
|---|---|
| [Round Barcode](https://github.com/choiwjun/round-barcode/blob/17f739161666408d49a64cb34dc20b640533444a/web/model.js#L73-L114) | **最接近的展示基准**。按角色和事件并排多回合时间条。findHabits 在时间窗内按角色与技能找最密的空间邻域，给出去重回合数、时间中位数、胜率、来源场次及证据。单技能统计未编码两个不同释放者的先后关系。 |
| [Setpiece](https://github.com/sourishv/setpiece/blob/d6c449a23fb0643853ed8219f5f7a943174a07ae/README.md) | README 描述按选手、技能、释放位置与瞄准方向聚类并用多回合门槛筛选。已覆盖可识别的重复布置概念。 |
| [SkyScout / afei8732-hub](https://github.com/afei8732-hub/skyscout/blob/af034006755bef81c6defeb523a16c17d50b3d3f/skyscout/analytics.py) | 另一个同名仓库，代码提供布置、热图、对比与节奏查询，[作者链接](https://devpost.com/software/skyscout-kqousd) 指向另一条 Devpost 路径，该项目页未能独立读回。不能套用前述同名作品的合成数据结论。 |
| [SkyScout Tactics / cocvn157](https://github.com/cocvn157/skyscout-tactics/blob/ee22b82dce6a2ec96f6d5e5d610bef4a5d231ce1/src/engine/antiStrat.ts) | 检出时间类和下包后胜率类规则。由转化率推测阵容具体使用何种拖延技能仍需事件证明。 |
| [TellWindow](https://github.com/Zyan-Con/tellwindow-valorant/blob/95516a5a5014af88af5441a70a21fbc819f0721b/README.md) | 核查提交根目录只有简介、忽略文件和许可。其脆弱性分析定位值得跟进，尚无可核对的算法。 |

## 商业产品、公开工具及往届近邻

| 产品 | 可见成熟度与替代关系 |
|---|---|
| [ValoPlant](https://www.overwolf.com/app/valoplant) | 桌面平台已上架。说明含回放导入、逐回合技能与交战复原、AI 复盘、回合转战术。泛称「把失利变训练」难以区分。 |
| [ValStrat](https://valstrat.gg/) | 产品页可见人工编排角色、道具、时点和步骤图。计划约束可由教练提供，不能把战术本身的编排功能当自动挖掘。 |
| [statsIQ](https://statsiq.net/) | 团队产品及方案页，涵盖训练赛采集、POV 与语音同步、职业赛 2D 回放与备战。对证据浏览形成直接替代，私有算法不明。 |
| [Debrief](https://getdebrief.ai/pricing) | 以提供 VALORANT 回放功能的同名产品为核查对象。定价页描述回合位置、技能、经济、交战、改进优先级与跨回放模式确认。未核实职业五人协作约束。 |
| [Praccly](https://praccly.com/) 与 [kogni](https://kogni.pro/faq?lang=en) | 产品页分别覆盖训练赛进攻时间、补枪和回防分析，以及带队伍上下文的 AI 训练复盘和跟踪。 |
| [RIB.GG](https://rib.gg/stats) 与 [ValCoach](https://valcoach.gg/) | 前者提供可筛选的职业比赛回合查询入口，后者将录像时间戳、标签和战术手册连接。均是教练人工查证的替代路径。 |
| [Coach AI](https://devpost.com/software/coach-ai-u1qals) 与 [SkySim Tactical GG](https://devpost.com/software/skysim-tactical-gg) | 旧届页面分别宣称执行评分、失误优先级，以及由微观失误推导战术风险。不能把二者列为本届，也未验证其宣称的因果或胜率增幅。 |
| [Cloud9 Gameplan](https://c9-gameplan-frontend.vercel.app/docs) | 公开文档含模拟、历史回放和假设测试。仅靠 What-If 演示不足以区分，应限定为可核验的约束冲突。 |

## 可否证的切入点

| 候选卖点 | 现有重叠 | 进入产品前的关键验证 |
|---|---|---|
| 自动流程挖掘 | ORACLE 已宣称，Bait 聚合释放串，Round Barcode 提取单技能习惯。 | 在同队、地图、侧别、相近阵容和经济下，冻结训练期选出的不同选手 A、B。比较真实配对和分层打乱 B 回合归属后的时差集中程度，保留各自的开局偏好。分层太薄则不作显著性判断。 |
| 依赖图 | 常见卡片、时间条、触发器均能替代装饰性连线。抽查中未核实已验证的跨人必要依赖。 | 每条边能打开支持和反例，列出不同系列赛贡献、同秒无法排序和缺测。统计先后、教练定义、经验证因果分开，前两者均不自动升级。 |
| 协同异常 | Tell 的配置空窗和球队相对联盟离群均已存在。 | 做保留两人所有单独位置及时间分布、仅改变跨回合配对的对照。普通聚合热图保持相同，联合间隔分布应发生可解释变化。再查真实回合能否复现。 |
| 故障诊断 | Cirrus 已有条件结果差，旧届有失败叙事，Noise Floor 已验证朴素基线。 | 不看结果先定偏离规则，按日期和系列赛隔离。看偏离后仍赢、常态下仍输的回合。没有可比样本只出复核问题，禁止按损失或胜率影响排名。 |

**决策门槛**。若跨人信号不能超过各自固定开局习惯，保留历史回合对齐检索，撤下依赖推断。若能复现但胜负关联不稳定，保留执行偏差复核。只有跨系列赛复现、混杂分层和教练盲审均支持，才考虑升级故障候选排序。盲审应让教练使用单技能时间条和成对证据各找一次值得看录像的回合，记录耗时、误报及复核理由。此项尚未执行。
