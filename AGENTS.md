# 本地 Agent 协作规则
## 开始工作
1. 先读 README.md、docs/LOCAL_AGENT_HANDOFF.md、TODO.md、docs/QA.md。
2. 查看 git status、HEAD、分支；保留用户未提交修改。基线 4d7aea8 已通过 CI，但不代表 Cocos 可运行。
3. 当前优先 P0-01：资源导出、真实 Cocos 导入/编译、H5离线与mock闭环。不要先扩展功能或重写技术栈。
4. 可自主分批修复、测试、提交与更新文档；遇到真实密钥、AppID、费用、签名、外部部署或破坏性操作时由用户明确授权。不得擅自强推、删原画或覆盖用户工作。

## 技术不变量
- Cocos Creator 3.8.8 目标版本 + TypeScript，微信小游戏/H5 P0，iOS/Android P1；不引入 Godot。普通小程序是不同运行时。
- Domain.ts 保持纯业务逻辑；wx、浏览器及原生API置于 Platform 或适配层。Boot.ts 现为程序化UI原型，渐进拆分。
- 服务端独立 NPC 和裁判；模型仅产结构化建议，确定性代码计算分数/状态。没有计时就不评分 reaction；mock 必须明确标注，真实评分非能力认证。
- 真实事件匿名化、可退出、可删除；不奖励辱骂、威胁或操控；不把真实人物进行定向复刻。
- 原画在 assets/ 下保留，生成的 art/art_v2 PNG 由工具重建；概念稿不作为运行UI；稳定的项目 scene/meta 需要提交，忽略 library/temp/build 等。
- 本地数据不是服务端权威成长。开发API无生产身份认证，绑定 localhost，禁止直接公网开放。
- 不提交密钥、音频、真实对话或个人资料；日志和测试样例脱敏。不要自行调用付费模型；仅在用户配置并授权后实测。

## 完成标准
- 每个修复有可重复验证命令，记录通过/失败/未运行，更新 TODO 和 QA 证据。编译失败优先修复，不把问题掩盖为通过。
- Python pytest + 资源导出 + TypeScript/Node领域回归为最低要求；涉及 Cocos/平台必须增加真实编辑器、浏览器/设备证据，无法运行则清楚写明。
- 修改API同时更新 docs/PROTOCOL.md；修改资源同时更新清单/导出与测试；修改里程碑更新 README/CHANGELOG。
- 不用进度百分比、Mock、截图概念图代替真实验收。
