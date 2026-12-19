# 原型结构与环境

**Phase 2A** · 以 [离线契约 2.0.0](CONTRACT_V2.md) 为新消费者入口。Python 负责原始数据重放、精确统计、时间网络闭包和近邻检索。contract.py 负责结构及语义校验，phase2_gate.py 在本机比较旧快照。timing_engine.mjs 仅实现两种已定义拓扑的独立区间算法。parity.py 和 check_engine.cjs 通过纯合成输入核对 Python、Node 与 Edge。网页不得直接消费内部缓存。

**Phase 1.5 更新。** 项目使用稳定 CPython 3.14.11，版本见 .python-version。原 3.15 预览版保留在系统中，未用于本轮验证。ingest.py 每系列一次流式解压，校验双队视角，timing.py 处理曝光、KM 与精确置换，constraints.py 处理时间网络，validate_v2.py 和 review_cases.py 输出本机复核材料。以 [V2 报告](VALIDATION_V2.md) 为准。以下为第一阶段历史记录。

本机 Windows、北京时间，Git 2.54.0、Node 24.15.0、Python 3.15.0a7（显式路径，py 启动器未发现安装，python 命中商店别名）。标准库 compression.zstd 可用。建议交付前再在稳定版 3.14 测试。未依赖 Docker、LLM、云端数据库。

| 模块 | 输入与产物 | 责任 |
|---|---|---|
| fetch.ps1 | 项目外固定版本目录 | 按索引取选定系列与补充，保留许可。已有同名文件跳过，复现时用新目录 |
| grid.py、audit_val.py | 压缩流 → 本机 cache.json、audit.json | 按行读取、校验会话、回合、比分、连接与质量。cache 含第一批输入散列 |
| faultline.py | 回合字典 → 候选边、统计、偏离 | 独立纯 Python 计算。不发起网络调用 |
| run.py、review.html | 研究模板 → local/review.html、summary.json | GC 案例、时间线、历史回合引用 |
| international.py、replicate.py | 通用索引筛选 → toronto.json、replication.json、pearl.html | 四赛区国际赛可用深度与 VCT 外推试验 |
| contrast.py、verify.cjs、test_faultline.py、check_ui.cjs | 本机核验 | 反例、独立重放、回归测试与页面检查 |

本机隔离目录为用户临时目录下 faultline-grid-1218 和 faultline-ide-1218。PyCharm 便携版经官方 SHA-256 校验，使用其 inspect 命令只扫描临时副本的自有 Python 文件。未安装为系统服务，未激活 AI 试用。浏览器报告无外部资源，含原始引用，不能公开分享。仓库保留无数据模板。

当前同场双方可能重复解压，最多五个分析进程，适合小批量。下一步如获批准，按系列单次流式解析、缓存本机列式中间表、按字段白名单导出汇总。每批绑定版本、代码提交、过滤参数、输入摘要与排除原因，输入变更后拒用旧缓存。现有 --cached 不会自行校验新旧版本。禁止将真实记录嵌入演示包。
