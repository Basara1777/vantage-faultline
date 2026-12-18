# FAULTLINE 工作约定

限 VALORANT。负责人已批准 Hybrid 方向的 Phase 1.5 核心引擎和验证，待审核 docs/VALIDATION_V2.md 后另行批准完整前端。使用稳定 Python 3.14。沟通和内部研究用中文，交给教练和评委的页面、报告与提交材料用英文。保留已有不相关文件，禁止顺手改动或提交。

共享可质疑规则，分开记录对手假设和教练确认的己方规则。诊断仅检查非因果一致性。压力测试仅报告假设约束可行性和未知状态。禁止胜率风险排行。01/03–06 的双人盲标与教练对照留待后期并行。

- 每轮先核对 [官方许可](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/LICENSE.md) 和 [官方数据约定](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/AGENTS.md)。仅限注册合资格参赛者赛期内使用。原始目录在项目外，缓存、报告、截图及证据只进 local/。不得向第三方发送受限材料。赛后停止使用。
- 禁止全量暂存。逐个列文件，提交前检查 git diff --cached --name-only 和实际差异，拒绝事件、索引、可还原摘录及密钥。发现误提交立刻停止发布并通报。不得擅自发布、向主办方发送消息或上传 Gemini。
- 先核实索引、有效会话和比分。按 title、series、session、game、team ID 连接。禁止队名模糊匹配后合并统计。分队伍、项目、阵容、版本、侧别，时间留出系列赛；不得对同一留出反复调参后称独立验证。
- 释放、朝向、落点、命中分开。无记录为未知，同时刻无方向。区分观测、教练定义、假设模拟与因果。优先揭示反例。每次改动跑 README 所列适用测试，记录真实工具、失败、人工决定与提交号。
