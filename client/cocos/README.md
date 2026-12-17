# Cocos 客户端（V0.8 原型）
目标 Cocos Creator 3.8.8；尚未实际编辑器导入、编译或构建。先读 [本地联调手册](../../docs/LOCAL_AGENT_HANDOFF.md)。
1. 根目录安装 tools/requirements.txt，执行 python tools/sync_assets.py。输出63张 SVG 回退及41张新版运行贴图（20头像+1职场背景+8全身静态+2矢量背景+10图标），不直接纳入Git。
2. Dashboard 导入本目录，打开 assets/Main.scene，检查 Canvas/Camera/Boot。手写 scene 不兼容时通过编辑器重建并提交真实 scene/meta。
3. 预览 H5：不填服务地址为离线文字 mock；同机填 http://127.0.0.1:8000 为开发 API。
4. 已有角色、关卡、战斗、复盘、成长、专项、匿名事件、每日、擂台、成就、战报。UI为程序化原型，未验证响应式和所有交互。
5. TTS、ASR、LLM 需配置服务端；字幕保留、播放与录音互斥设计、手动重听。语音动画仅提示状态，不是精准口型。H5/微信适配代码已有，未真机验证；原生目前文字退路。
6. 微信小游戏须使用真实 AppID、安全 HTTPS 测试服务、合法域名及隐私授权。服务端加固前不可直接公网暴露。
7. CI 仅检查 Domain.ts、Platform.ts 类型及领域逻辑，不包含 Boot.ts 的 Cocos 实际编译。具体测试和记录见 QA。
