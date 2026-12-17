# 多平台与小程序适配 ADR-002
## 发布优先级
P0 微信小游戏 + 浏览器H5；P1 iOS/Android 原生；P2 其他小游戏平台及普通小程序轻量入口。不是 Godot。工程声明 Cocos Creator 3.8.8 目标版本；编辑器/SDK、审核与账号资质需现场验证。
## 适配契约
PlatformAdapter: capabilities(), requestMic(), startRecording(), stopRecording(), cancelRecording(), playAudio(), stopAudio(), getSafeArea(), storageGet/Set(), login(), share(), onLifecycle(), uploadAudio()。禁止业务层直接调用 wx、window、原生桥接。统一错误：DENIED/UNSUPPORTED/INTERRUPTED/TIMEOUT/NETWORK/QUOTA。
## 微信小游戏
通过 Cocos 对应平台构建，平台适配器封装录音管理器、授权、临时文件、上传、播放、分享和前后台生命周期；配置 HTTPS 合法域名和上传/下载域名，按现行官方文档验证。游戏首包仅包含 Boot、UI 基础图集及角色首发资源；场景资源按包/远程资源分组，核对平台当期包限制，不写死过时限额。真实体验需有开发者工具和至少两种真机。
## H5
在安全上下文中使用浏览器麦克风权限与 MediaRecorder/可用录音能力；格式协商、用户手势触发播放、Safari 兼容测试；如果不可用，退回文字。避免依赖微信 SDK。
## 原生
通过 Cocos 原生构建及受控桥接处理麦克风声明、系统权限、音频焦点、来电和后台中断；实际签名、隐私申报与商店审核待验证。首次录音前明确说明用途。
## 普通小程序
普通小程序不是小游戏运行时。可独立提供账号、成绩、分享、训练入口，是否跳转小游戏及实现方式根据平台规则验证，不能承诺同一构建包。
## 共同规则
平台不支持流式录音时，整段上传也可完成回合；音频容器和编码由 capabilities 协商，服务端解码归一为 ASR 所需格式。录音取消不上传；未授权不录音；文本模式无惩罚。跨平台账号绑定需显式授权。
## 验收矩阵
每平台：首次授权/拒绝、重复授权、取消、录音中断、后台恢复、断网重试、播放结束、上传失败、中文输入法、安全区、低端机帧率、资源分包及实际审核。未实测不得标记支持。

## V0.8 实际适配
Platform.ts 已有 record/stop/cancel、play/stopPlayback、post/upload、copyReport 及文字退路。前述完整适配契约为目标，capabilities、安全区、登录、原生分享、原生音频尚未实现。Boot 使用 Cocos 本地存储与生命周期。CI仅核心类型检查，无设备运行证据；执行步骤见 LOCAL_AGENT_HANDOFF.md。
