# 大家一起来找茬 / Talkback Arena

嘴上不吃亏，做人有分寸。一个 AI 原生语音语言博弈 2D 游戏，不是找不同，也不是骂人比赛。

## 设计索引
- [游戏策划 GDD](docs/GDD.md) / [核心玩法与数值](docs/GAMEPLAY.md) / [叙事与关卡](docs/NARRATIVE.md)
- [美术设定](docs/ART_BIBLE.md) / [交互设计](docs/UX.md) / [素材目录](assets/README.md)
- [技术架构](docs/ARCHITECTURE.md) / [多平台适配](docs/PLATFORMS.md) / [AI设计](docs/AI_DESIGN.md) / [数据协议](docs/PROTOCOL.md)
- [质量验收](docs/QA.md) / [开发任务](TODO.md) / [代理协作](AGENTS.md)
- [NPC人格库](content/npcs.json) / [关卡库](content/scenarios.json) / [评分规则](content/rubric.json)
- [角色原画总览](assets/concept/cast-sheet.svg) / [职场战斗概念](assets/concept/battle-office.svg)

## 技术决定
Cocos Creator 3.x + TypeScript，微信小游戏优先，同时面向 Web、iOS、Android；具体编辑器版本在建立工程时锁定。拒绝绑定单一平台或单一 AI 服务。后端 FastAPI，支持可替换 ASR、LLM、TTS 和二狗 Agent Harness 适配。小程序产品入口与微信小游戏是不同发布形态，普通小程序壳不等同于小游戏引擎运行环境。

## 状态
v0.2 工程开发原型：已加入 Cocos Creator 3.8.8 目标版本的工程初稿、程序化 UI、规则演示、FastAPI API 与可配置 ASR/LLM 适配、资产导出脚本及 CI。尚未使用编辑器/真机编译运行或接入真实模型。数据与评分为设计初值，不是实证指标。

## 开发入口
- [Cocos 工程启动](client/cocos/README.md)
- [本地服务启动](server/README.md)
- [CI](.github/workflows/ci.yml)

## v0.3 美术落地
- [8张已校验高清原画](assets/original/README.md)
- [运行素材构建](tools/prepare_original_art.py)：20张独立表情头像和1张职场背景，可复现生成，Cocos 优先加载原画，缺少则回退旧矢量资产。
- 未经 Cocos 实机验证；全身拆件、骨骼动画、其他角色及场景尚待制作。

## v0.4 语言战斗与成长
独立裁判和NPC并行请求、六维结构化评价（普通模式五维计分）、原话证据校验、目标状态、找茬指数、风险、两类参考回复；客户端漫画反馈、分维复盘、逐轮详情、本机经验与九项技能记录。评分仍未经过真实模型校准；TTS、账号及服务端成长待开发。

## v0.5 NPC 语音
新增可配置 TTS、10个NPC音色/速度配置入口、按回合播放接口、微信/H5播放适配、字幕、重听/停止、语音开关、播放状态动画与录音互斥。未真实调用 TTS，未做精准口型和真机验证。

## v0.6 专属剧情与专项训练
六类专项练习、匿名真实事件复盘、虚构NPC原型和性格、难度、手动/AI辅助草稿、预览及删除。详见 [动态剧情设计](docs/DYNAMIC_SCENARIOS.md)。AI只辅助标题与训练方向，未实现全自动生成完整剧本；服务端仍是开发环境。

## v0.7 美术工程第一批
[新增美术资产](assets/v07/README.md)：3张校验后的AI源图（1张透明全身角色板、2张概念参考），8张静态全身角色切片、2张新版矢量背景、10张矢量图标由脚本生成并优先加载。10 NPC及2玩家均已有AI角色来源，但静态立绘与表情头像尚未统一；正式动画、高清独立背景和Cocos实机仍未完成。

## v0.8 活动与运营原型
每日一茬（UTC日期轮换）、连续练习记录、8项成就与动态称号、按难度连续擂台、本机匿名战报卡及复制、可选令牌保护的只读运营台。尚未实现云同步、原生分享海报导出、内容在线编辑、正式排行或生产鉴权。
