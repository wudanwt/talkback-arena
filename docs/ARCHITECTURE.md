# 技术架构 ADR-001
## 技术选择
Cocos Creator 3.x + TypeScript（项目目标版本3.8.8，未实际编辑器验证）。微信小游戏、H5、iOS、Android 优先；普通小程序作为独立入口/轻量功能评估，不声称可直接复用小游戏包。其他小游戏平台通过平台适配和构建验收后加入。后端 Python FastAPI；开发可 SQLite，生产 PostgreSQL；Redis 用于短期状态/限流/任务，音频临时对象存储可选。
## 模块
client/game/core：回合状态机、领域类型、事件总线；client/game/scenes：Boot/Profile/Map/Battle/Review/Skills；client/game/ui：组件、布局、字幕；client/game/platform：统一录音、文件、权限、登录、存储、分享、生命周期；client/game/network：API、上传、重连；client/game/art：导出图集/动画。引擎之外的 TypeScript 领域逻辑尽量纯函数便于单测。
server/api：认证、会话、turn、上传、复盘、删除；server/domain：确定性规则与任务；server/agents：导演、NPC、裁判、教练、成长、安全；server/providers：ASR、LLM、TTS、二狗 Agent Harness 适配；server/persistence；server/observability。游戏状态服务器权威。
## 数据流
创建场景→NPC 台词→TTS 音频或字幕→玩家录音→上传/ASR→必要时确认→裁判与 NPC 并行（读取同一固定事实和历史）→结构化验证→服务器计算状态→返回动作和语音→复盘/XP。教练可在结束时异步请求但客户端明确呈现等待；失败提供文字或规则降级，不伪造分数。
## Agent Harness
每个角色独立 prompt/context/schema，导演维护剧情事实，裁判不读取 NPC 自评。统一 provider interface，支持本地和云端。二狗现有代码需先审阅才能实现接口对接，不假定现有 API。仅服务端持有密钥，不内置客户端。
## 非功能
延迟目标（设计值）：转写完成后首个 NPC 文本 ≤3s p50；整轮反馈 ≤8s p95，需真机测试。采用幂等、超时、有限重试、事件版本、并发控制。服务端限流、上传尺寸/类型校验、签名短链、访问权限、审计脱敏；默认原始语音短期处理后清除。日志不写入对话全文和凭据。
## 仓库规划
设计阶段根目录 docs/content/assets；实施阶段创建 client/cocos、server、packages/contracts、tests、tools/art-export。Cocos 生成的缓存和构建物不入库；项目 .meta 文件与场景配置入库；环境配置示例不含密钥。

## V0.8 实际实现与目标架构区分
上述模块目录为目标架构，不是现存代码目录。实际客户端为 client/cocos/assets/scripts/{Boot,Domain,Platform}.ts；后端 server/{app,evaluation,director,speech,ops}.py；内容 JSON 与资源脚本见 [本地接手手册](LOCAL_AGENT_HANDOFF.md)。内存会话/客户端本地成长已实现，SQLite、Redis、PostgreSQL、认证、WebSocket、独立教练/Harness尚未实现。V0.9 应先修通真实编辑器，再逐步模块化，不做无依据整体重写。
