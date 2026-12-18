# 跨赛区与国际赛覆盖核验

2026-12-18。目标用户是任意队伍的职业分析组。四大赛区的国际赛参赛队可供参考，不能据此宣称四大联赛全覆盖。下表区分实际逐事件输入和外部赛程、比分证据。

| 时间与范围 | 官方 starter 固定版本中的覆盖 | 本轮实际使用 |
|---|---|---|
| 2025 Americas | Kickoff 22、Stage 1 和 Stage 2 各 42 系列 | 全索引筛选，逐事件取两支不同队伍各自的同阵容样本，合计 14 系列 |
| 2025 EMEA、CN、Pacific | 未见这三个 VCT 地区联赛的完整事件目录 | 利用多伦多国际赛作跨区试验，不能估计各赛区平均风格 |
| 2025 曼谷、多伦多、巴黎 | 仅多伦多 24 个系列索引 | 23 个含有效完赛场次的系列实际读取，余下一个未用。57 张有效图、1,235 回合，回滚隔离后 21 系列、53 图、1,144 回合 |
| 2026 Americas、EMEA、CN、Pacific | 未见当年四个 VCT 联赛的逐事件记录 | 核对官方赛历。禁止拿同区域 Game Changers 替代 |
| 2026 圣地亚哥、伦敦、上海 | 本版本无上述三赛逐技能文件 | 核实下列公开对阵，单独作录像候选，不参与时差计算 |
| 2025–26 Game Changers | 共 727 系列索引 | 仅用其中 NA 的 7 个系列单独检验，不与 VCT 合并 |

[2025 官方赛季回顾](https://valorantesports.com/en-GB/news/vct-2025-season-wrap-up)与[多伦多官方参赛名单](https://valorantesports.com/en-US/news/masters-toronto-everything-you-need-to-know)对应。已用 12 支队伍核对分区，CN 为 XLG、BLG、Wolves，Pacific 为 RRQ、Gen.G、PRX，Americas 为 G2、Sentinels、MIBR，EMEA 为 Fnatic、Heretics、Liquid。简称与数据名称人工核对，算法内部用 ID。仅同版 10.10，多伦多有效图为 Lotus 12、Sunset 11、Icebox 10、Split 9、Haven 6、Ascent 6、Pearl 3。覆盖表使用隔离前分母。

[2026 官方赛历](https://valorantesports.com/en-US/news/vct-2026)与 VLR 公开决赛结果交叉定位赛事。[圣地亚哥](https://www.vlr.gg/event/2760/) Nongshim RedForce 3–0 Paper Rex，[伦敦](https://www.vlr.gg/event/2765/) LEVIATÁN 3–2 Paper Rex，[上海冠军赛](https://www.vlr.gg/event/2766/) LOUD 3–1 Team Vitality。前两场可以提出 PRX 在不同时间和对手下的同图起手是否改变这一问题。尚未核对同图与阵容，不能据比分回答。上海冠军赛与另一个 Shanghai Esports Masters 分开。

可扩展数据入口为 [GRID 官方 VDP](https://grid.gg/get-valorant/) 和[授权方案](https://grid.gg/plans/)。职业队申请权限与黑客松 starter 许可分立，本项目没有获得额外权限或代表用户申请。外部录像只在允许范围内人工核查并保留链接与时间码。没有逐事件授权时，仅用独立的赛程上下文，不把外部选手身份与受限数据拼接。

## 参照样本的可用深度

多伦多按队 ID、地图、侧别、选手集合、特工集合、版本拆为 120 组。64 组只有一场、28 组两场、20 组三场、8 组四场。54 组、涉及 9 队有至少一个跨两系列重复的有向技能对。此处只要求跨两场出现，没有校正多重筛选，不能称稳定依赖。没有组满足训练四场再留出一场。Americas 同队同图同人员同特工、不分版本和侧别的 264 组中仅 18 组有至少五张图。赛区粒度适合浏览和寻找参考录像，训练基准仍以队伍为单位。
