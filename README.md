# 大家一起来找茬 / Talkback Arena

嘴上不吃亏，做人有分寸。AI 原生语音语言博弈 2D 游戏，不是找不同，也不是骂人比赛。

## 当前状态：V0.8 原型 / 本地 Agent 接手

**先读 [本地接手及联调手册](docs/LOCAL_AGENT_HANDOFF.md)、[TODO.md](TODO.md)、[AGENTS.md](AGENTS.md)。**

功能原型已提交 main；下一阶段 V0.9 首要任务是实际打开 Cocos 编辑器、修复导入/编译问题并验证 H5 与微信小游戏核心闭环，而不是继续堆功能。尚未完成真实模型调用、编辑器运行、真机构建或生产安全验收，不可公开发布。

最近一次功能基线：`4d7aea8e5eee2da459f7ea3eaa6bd9f23e8d42a2`；[GitHub Actions 50089214912](https://github.com/wudanwt/talkback-arena/actions/runs/50089214912) 两个 job 均通过：Python 测试、资源生成、内容同步、Platform.ts/Domain.ts strict 类型检查和 Node 领域测试。CI 不覆盖 Boot.ts 的真实 Cocos 编译、UI 或设备音频。

## 技术栈与发布优先级
- Cocos Creator 3.8.8 目标版本 + TypeScript；不采用 Godot。P0 微信小游戏与 H5；P1 iOS/Android 原生；普通小程序是独立产品入口，不是小游戏构建目标。
- FastAPI/Python 3.11；目前内存会话，无账号认证、数据库、服务端成长同步或生产限流。
- ASR、LLM、TTS 为独立可配置兼容接口；二狗 Agent Harness 尚未接入，需先审阅实际仓库/接口。
- 美术为抽象线条/纸感漫画；原画、运行贴图、概念稿分离。

## 快速启动（macOS / Linux）
从仓库根目录执行：
```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r server/requirements.txt -r tools/requirements.txt
python tools/sync_assets.py
python -m pytest -q tests server
```
如 macOS 缺 Cairo 动态库，使用 Homebrew 安装 cairo，必要时配置库搜索路径，详见接手手册。再启动本地 mock 服务（先不配置模型）：
```sh
cd server
uvicorn app:app --host 127.0.0.1 --port 8000
```
另一终端检查 `curl http://127.0.0.1:8000/health`。用 Cocos Dashboard 导入 `client/cocos`，打开 `assets/Main.scene` 检查 Canvas 的 Boot 组件，浏览器预览。游戏内地址留空可离线文字模拟；填写 `http://127.0.0.1:8000` 可使用本地 mock API。真实语音需配置 ASR/TTS。**仅绑定本机，禁止将现有开发服务直接暴露公网。**

## 现有功能边界
| 模块 | 已有原型 | 未完成/待验证 |
|---|---|---|
| 内容 | 30关、10 NPC、六类专项、真实事件匿名复盘 | 完全生成式剧本、正式内容审核 |
| 游戏 | 角色设置、地图、语音/文字接招、多轮结算 | Cocos 实际编译、页面可用性、响应式 |
| AI | 独立 NPC/裁判、六维结构化评分（反应未测）、教练建议 | 真模型、评分盲评、独立教练及安全层、Harness |
| 语音 | H5/微信录音及播放适配、确认转写、TTS缓存 | 真机、供应商音色、精确口型、原生适配 |
| 美术 | 67 SVG 源资产、11 AI PNG 源图；脚本产63回退+41新版运行贴图 | 角色视觉统一、骨骼动画、高清家庭/社交图、正式封面、图集分包 |
| 活动 | 本机 XP、9技能、每日挑战、连续练习、8成就、有限题库擂台、匿名文字战报 | 云同步、PNG分享、真正无限题库、排行 |
| 运营 | 可选令牌保护的只读内容清单/配置状态 | 在线编辑、发布版本、统计、生产 RBAC |

## 工程入口
- [客户端启动](client/cocos/README.md) · [服务端启动](server/README.md) · [CI](.github/workflows/ci.yml)
- [美术源资产](assets/README.md) · [第一批 AI](assets/original/README.md) · [V0.7 美术](assets/v07/README.md)
- [策划](docs/GDD.md) · [玩法](docs/GAMEPLAY.md) · [剧情](docs/NARRATIVE.md) · [动态剧情](docs/DYNAMIC_SCENARIOS.md)
- [美术规范](docs/ART_BIBLE.md) · [交互](docs/UX.md) · [架构](docs/ARCHITECTURE.md) · [平台](docs/PLATFORMS.md)
- [AI](docs/AI_DESIGN.md) · [协议](docs/PROTOCOL.md) · [验收](docs/QA.md) · [版本记录](CHANGELOG.md)
- [NPC](content/npcs.json) · [关卡](content/scenarios.json) · [评分](content/rubric.json) · [音色](content/voices.json)

## 接手顺序
本地复现 CI → Cocos 导入/编译 → H5 离线及 mock → 真实模型 → 安全持久化 → 微信真机 → 美术统一与发布验收。具体门禁见 TODO 和手册。
