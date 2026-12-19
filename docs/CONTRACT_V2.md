# Phase 2A · 离线分析契约 2.0.0

冻结于源码提交 `6ffce03`。结构见 [JSON Schema Draft 2020-12](../faultline-2.0.schema.json)，跨字段规则见 [validate](../contract.py)。Schema 按 UTF-8、LF 计算的 SHA-256 为 `11c25c56ff7348533f15a1c67ab4d94d76fb927c62bda17a72bd264fd284ddcc`。任何破坏兼容性的改动另发主版本。消费者只接受已支持的精确版本。不得把开发缓存当作契约文件。

## 导入与来源

- 根字段 `version`、`source`、`shift_ms`、`tolerance_ms`、`cases` 全部必填。v2.0.0 冻结 +1,000 ms 压测快照和 ±250 ms 近邻容差。数值单位均为毫秒，坐标为厘米。缺测用 null，禁止以零代替。
- `synthetic` 由纯代码生成，可在无授权数据环境独立复现。合成回合必须持续标为 Synthetic。只可将自行生成、经审核的合成内容用于公开包。标签与摘要都不能证明上传内容的来源。
- `licensed_local` 仅供本机离线导入。禁止遥测、网络上传、公开打包或写入仓库。文件去掉了原始事件 ID，仍含可还原的逐局派生信息。具体比赛指针只在本机 validation_v2.json 留存，按全库 examples 顺序、再按 lotus 和 pearl 各自 discovery/later 顺序匹配，逐条对应 evidence.examples。
- 先校验 Schema，再执行跨字段验证。将所有标签作纯文本处理。未知字段、混合来源、错版、规则摘要变化、样本分母不符、时序越界、曲线及对照不一致、余量或近邻不匹配时拒绝消费。不能仅凭 JSON 校验证明统计真实性，完整性复核需在本机重放并执行 phase2_gate.py。

## 规则和统计

| 字段 | 定义 |
|---|---|
| label / side / phase | 描述性标签、侧别及留出或试点阶段。不同阶段独立计算。列表位置为本快照内引用，不以队名或标签合并样本。 |
| rule | `version=2.0`。来源、触发、技能、相邻闭区间、截止、可选三步总预算、可观测性、策略、确认状态及放宽量。两人三事件为同一选手承担 A 与 C。 |
| scope | opponent_hypothesis 只允许 confirmed=false。own_confirmed 要求 true。此位不能替代真实的教练确认记录，当前导出全是分析假设。 |
| rule_hash | Python 按键排序、ASCII 转义、无额外空格的 JSON 编码做 SHA-256。用于检测界面编辑后的陈旧快照，无认证能力。 |
| exploratory | 恒 true。界面必须显示 EXPLORATORY。测试原假设只检验时间关联。 |
| statistics | 固定检验对象始终是 `tested_skills` 前两个动作。首个 A 与最近严格正序 B，1–5,000 ms。三步压力测试与两步检验分开。 |
| n / triggers / full / hits / censored | 合格队伍回合、有触发、完整观察、完整命中、未跟进前删失。已跟进但窗短只进全触发曲线。未触发回合仅计入 n 和曝光供体。 |
| exposure / conditional | 同系列、整条 B 流无放回指派。各自报告 n、observed、expected、p、q。精确指派数 assignments 为十进制字符串。任一供体块超过 16 时该项 method=not_computed，统计量与 p/q 置空，BH 内按 1 占位。无检验族的试点与合成数据 q=null。 |
| curves / rotation | km 与 complete_only 分别列时间、风险集、跟进、删失、行政截止及累计跟进。rotation 在同系列、20 秒完整可见且坐标有效的子集循环移动整局 B 流。组内保持输入顺序。 |

编辑策略、窗口、截止或预算时，建立独立的 What-if 副本。界面标出检验窗口和冻结统计来源。不得将原 p/q、曲线、历史匹配当成编辑后的重算结果。改动窗口要重新抽取机会和供体，浏览器端只有触发子集，无法重算原曝光检验。

## 回合与压力测试

`rounds` 仅保存触发记录。series 是案例内从零开始的系列代号。times_ms 按 A、B、可选 C 排列，limit_ms 为右开观察边界。xy_cm 和 origins 仅指 Cast Origin 与 10 米 Origin Zone，坐标缺测不影响可靠时间。b_stream 保留全部可见 B 充能。has_tie 表示存在同毫秒线索，选中的相邻事件同毫秒则拒判。contact_ms 中 damage 在边界前，boundary_damage 与首个减员边界重合，post_damage 和 post_losses 仅作背景，losses 为本队在边界上的减员。各类接触均限触发后 5 秒、20 秒前且判胜前。

仅 baseline=feasible 时输出边级余量、固定及自适应最大延迟和 stress。边级 lead=d−L，follow=U−d，二者和为常数。网络余量允许受扰动作自由延迟，其他动作按权限锁定，由闭包取最晚可行时刻。两步扰动 A，三步扰动 B。截止为冻结结束后的独立假设时刻，三步总预算仅约束 C−A 的上限。

| 策略 | 末步行为 |
|---|---|
| fixed | 固定原时间 |
| min_shift | 不提前，求满足所有约束的最早时间。min_shift_ms 是该时刻减原时间，只有此策略有可行解才给数值 |
| rigid_follow | 严格后移与扰动相同的毫秒数 |
| relaxed | 保持末步时间，仅将最后一段下界放宽到原下界与负放宽量的较小值 |

`rule_status` 为纸面约束结果，`within_horizon` 表示提议时间是否在历史观察范围内。没有可提议的末步时可为 null。超界时 status=unknown，不能把纸面解或冲突当成可观察事实。explanation 只解释约束。旧版 1.5 的 follow 仍可在 Python 显式选择，含义为至少等量推迟，不进入新契约。

`matches` 按策略给出其他触发记录的零基数组下标。基于 proposed_ms 对每段有符号时差逐一比较，缺测或无解且末步未知时不匹配。固定时刻冲突仍可查找类似的实际反序。空数组仅表示没有满足容差的记录。检索限案例内同一阶段，跨补丁时必须显示两侧 patch。历史近邻仅用于复核，不能当成干预验证。
