# 本地 Agent 接手与联调手册
交接基线：V0.8 功能原型，main 功能提交 `4d7aea8e5eee2da459f7ea3eaa6bd9f23e8d42a2`，文档交接提交在其后。
目标：在本地先打通可运行核心闭环，再继续 V0.9 工程加固，不承诺当前工程可直接发布。

## 1. 已验证与未验证
[CI 50089214912](https://github.com/wudanwt/talkback-arena/actions/runs/50089214912) 已确认 completed/success：
- Python job：安装依赖、pytest tests server、SVG/PNG导出、content.json 同步检查均成功。
- platform-types job：TypeScript 5.8.3 strict 检查 Domain.ts/Platform.ts，编译 Domain.ts 并执行 Node 领域测试成功。
- 未取得实际 Cocos 编译/构建、Boot.ts 类型检查、真实模型、音频听感、H5/微信真机、性能或安全验收证据。
- 原画11张AI PNG经过此前工作流字节校验；V0.7静态贴图脚本及测试通过，不代表最终视觉质量。

## 2. 环境及最短路径
建议 Python 3.11、Node 22、Cocos Creator 3.8.8（项目声明目标版本，具体安装/编辑器导入现场确认）、Git、微信开发者工具（微信阶段才需要）。Mac 上可先做 H5，无需 GPU 或付费密钥。
```sh
git clone https://github.com/wudanwt/talkback-arena.git
cd talkback-arena
git status --short
git log -1 --oneline
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r server/requirements.txt -r tools/requirements.txt
python tools/sync_assets.py
python -m pytest -q tests server
git diff --exit-code -- client/cocos/assets/resources/content.json
npx --yes --package typescript@5.8.3 tsc --noEmit --strict --target ES2020 --lib ES2020,DOM client/cocos/assets/scripts/Platform.ts client/cocos/assets/scripts/Domain.ts
npx --yes --package typescript@5.8.3 tsc --target ES2020 --module commonjs --outDir /tmp/talkback-domain client/cocos/assets/scripts/Domain.ts
node tests/domain.test.cjs /tmp/talkback-domain/Domain.js
```
已有仓库先检查本地修改再更新，不重新 clone 覆盖。macOS CairoSVG 若报缺 libcairo，可尝试 `brew install cairo`，确认 Python 与 Homebrew 架构一致；必要时在当前 shell 设置 `DYLD_FALLBACK_LIBRARY_PATH="$(brew --prefix cairo)/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}"` 后重跑。不要为修安装问题改动原画。

## 3. Cocos 首次导入（第一硬门禁）
1. Dashboard 导入 client/cocos（不是根目录）；确认 package.json 的 creator.version=3.8.8。
2. 资源生成后打开 assets/Main.scene。检查 Canvas/Camera、UITransform、Boot组件和 Boot.ts.meta UUID，查看 Console。
3. 若手写 scene 格式或组件 ID 不兼容，使用编辑器创建2D场景，设置720×1280参考设计，挂载 Boot 到 Canvas，保存真实 editor scene/meta，配置默认启动场景。不要硬改 UUID 掩盖导入问题。
4. 编译所有脚本（包括 Boot.ts，CI 未覆盖）；实际点选预览，核对引擎 API、字体/中文输入、Label/EditBox、Button、Graphics、Sprite、tween、资源路径。保留失败日志并逐个修复。
5. 检查生成资源下 png 的 SpriteFrame 是否导入；art_v2 优先，缺失回退 art。当前 UI 为程序化布局，安全区/小屏幕/长文本与键盘遮挡需要实测。
6. 游戏首页留空服务地址，离线通过：创建角色→地图→关卡背景→文字回复→多轮→复盘→返回/再练→成长；专项、每日、擂台、真实事件手动草稿/删除也要跑一遍。
7. 用编辑器构建 Web Mobile，验证实际产物（不是只看脚本）。记录版本、设备、截图、日志和未通过项。

## 4. 服务端 mock 联调
另开终端，从仓库根目录：
```sh
source .venv/bin/activate
cd server
uvicorn app:app --host 127.0.0.1 --port 8000
```
先不要设置任何 LLM/ASR/TTS_BASE_URL 环境变量；若 shell 已配置模型变量，先清理它们或用独立环境。另一终端：
```sh
curl -fsS http://127.0.0.1:8000/health
curl -fsS -X POST http://127.0.0.1:8000/v1/sessions -H 'Content-Type: application/json' -d '{"scenarioId":"office_01","profile":{"identity":"员工"}}'
```
health 应显示 mock、asr/tts=false、productionReady=false（无模型配置时）。从创建响应复制真实 sessionId：
```sh
SID='替换为实际sessionId'
curl -fsS -X POST "http://127.0.0.1:8000/v1/sessions/$SID/turns" -H 'Content-Type: application/json' -d '{"turnId":"turn-1","idempotencyKey":"test-1","revision":0,"text":"请明确任务优先级。"}'
curl -fsS "http://127.0.0.1:8000/v1/sessions/$SID/review"
curl -fsS -X DELETE "http://127.0.0.1:8000/v1/sessions/$SID"
```
实际交互接口以 [PROTOCOL](PROTOCOL.md)、server/app.py 和运行中的 /docs、/openapi.json 为准。H5 在同一台机器填写 localhost API；若预览端口不同，按真实 Origin 配置 CORS_ORIGINS（默认 localhost/127.0.0.1:7456）。未加固服务只绑定 loopback。

## 5. 真实模型联调（用户授权后）
server/.env.example 是配置参考，**不会自动加载**。可由用户在安全 shell 直接 export，或创建本地 server/.env 后安装 python-dotenv 并使用 uvicorn --env-file .env（从 server 启动）。不得提交 .env，禁止将模型密钥放进 Cocos。
- LLM_BASE_URL、LLM_MODEL、LLM_API_KEY：兼容 /chat/completions，JSON object 返回；并行请求独立裁判和NPC。
- ASR_BASE_URL、ASR_MODEL、ASR_API_KEY：兼容 /audio/transcriptions，multipart file 与中文转写。
- TTS_BASE_URL、TTS_MODEL、TTS_VOICE、TTS_API_KEY、TTS_VOICE_MAP：兼容 /audio/speech，MP3。音色/语速是否受支持以实际供应商为准。
- BASE_URL 填包含供应商所需版本前缀的 API 基地址，不填末尾操作路径。无现成兼容接口时新增 provider adapter，而非改业务评分。
- ASR/LLM/TTS 可独立配置，逐个验证后再进行完整语音对战。模型有成本或外部数据传输时需用户确认；使用匿名测试语料。
- 二狗 Harness 仍未接入：先在本地定位实际仓库与契约，检查 provider、prompt、权限及流式能力后设计适配。不要假设 API。
- 可选择本地算力服务（Mac 或 CUDA Worker），但现仓库不包含模型权重、部署或 GPU 测试结果。

## 6. 平台与发布
先 H5，再微信小游戏。Cocos 构建目标 Web Mobile / WeChat Mini Game；真实 AppID、平台账号、合法域名和 HTTPS 网关由用户配置；正式规则需以发布时官方文档核验。服务端账号鉴权、会话归属、限流、隐私与数据删除等硬门禁通过前，不要为了微信真机联调把开发服务直接暴露公网。iOS/Android 原生目前文字退路，不声称音频已适配。

## 7. 实际代码地图
| 路径 | 职责 |
|---|---|
| client/cocos/assets/Main.scene | 手写场景草稿，需编辑器验证 |
| client/cocos/assets/scripts/Boot.ts | 程序化页面、交互与流程编排；优先联调/拆分 |
| Domain.ts（同目录） | 回合、评分聚合、成长、每日、擂台、成就与匿名战报 |
| Platform.ts（同目录） | H5/微信录音播放、网络、剪贴板、文字退路 |
| server/app.py | HTTP、会话、独立NPC/裁判调用、ASR |
| server/evaluation.py | 评分验证、权重、目标、状态 |
| server/speech.py | TTS、缓存 |
| server/director.py | 匿名临时关卡草稿 |
| server/ops.py、ops.html | 可选令牌保护的只读运营台 |
| content/ | 关卡/NPC/评分/技能/语音配置 |
| assets/original、assets/v07 | AI高清源图、概念与新增SVG |
| tools/sync_assets.py、prepare_original_art.py、prepare_v07_art.py | 可重复导出，不直接提交生成PNG |
| tests/、server/test_*.py、.github/workflows/ci.yml | 已有自动化覆盖 |

## 8. 已知风险/本地核验目标（非已复现 bug 列表）
- 手写 scene 与真实 Cocos 序列化、Boot.ts 引擎编译尚未验证。
- Boot.ts 大文件内多处状态、回调及页面销毁；重点测双击、页面跳转、录音取消/后台、请求迟到、重复提交与恢复。H5 fetch 没有统一超时策略。
- 真实AI响应可能无效/慢；当前目标判断依据玩家原文，需评估是否充分体现NPC让步；模型评分与技能证据未经校准。
- 本机经验/成就非权威；当前临时草稿过期不等于关联活动会话自动删除；会话仍内存存储，重启丢失。
- 开发API无生产鉴权；ops令牌仅保护只读清单。没有跨账户隔离证明。
- 角色静态全身与旧头像混用；场景原画不足；语音提示不是真口型；战报仅展示和文字复制。
- 30关固定题库的擂台会耗尽；日期UTC，后续产品化可明确日界线政策。
- 运营页面只读；模型配置状态不是连通性。未完成图集/分包/实际包大小测试。

## 9. 交接后的汇报模板
每次任务完成记录：commit、改动文件、实跑命令与结果、Cocos/平台/模型版本、截图或日志位置、未测试与阻塞、下一优先任务。更新 TODO 和 QA。基线之后的第一个本地任务建议命名 P0-01-Cocos-bootstrap。

## 10. 可直接给本地 Agent 的指令
先阅读 AGENTS.md、README.md、TODO.md、docs/LOCAL_AGENT_HANDOFF.md 和 docs/QA.md。以当前 main 的 V0.8 原型为基础，不引入 Godot，不推翻 Cocos 多平台路线。先检查本地 Git 状态和工具链，生成资产，复现 CI，再使用本机 Cocos Creator 打开工程，修复真实导入和编译问题，完成 H5 离线与本地 mock 对战闭环，逐项记录证据。随后按 TODO 推进 V0.9，先稳定性和安全，再真实模型及微信设备，最后完善 UI/美术。可自主分批开发、测试、提交、更新文档，不要每次小改动都停下来确认；涉及费用、密钥、AppID、公开部署或破坏性操作时明确请求授权。未实测不能标记通过。
