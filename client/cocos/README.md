# Cocos Creator 客户端（开发原型）
目标版本 Cocos Creator 3.8.8（3.8 LTS 系列；尚未实际打开编辑器验证）。
1. 仓库根目录安装 Python 依赖：pip install -r tools/requirements.txt；运行 python tools/sync_assets.py。生成63张非概念SVG对应的 PNG。CairoSVG 如缺系统 Cairo 库需先安装。
2. 在 Cocos Dashboard 导入 client/cocos；打开 assets/Main.scene，检查 Canvas 下 Boot 组件。若手写场景或序列化不兼容，创建2D场景，Canvas 挂载 assets/scripts/Boot.ts；保存编辑器生成的 scene/meta 并替换初稿。
3. 预览浏览器，按提示创建昵称、选择章节、开始挑战；不填服务地址可走规则模拟文字闭环。
4. 要使用服务端，先按 server/README.md 启动，设置地址 http://127.0.0.1:8000（同一台电脑）。语音需要 ASR 配置。微信小游戏必须使用经平台配置的 HTTPS 域名，不能直接使用本机地址。
5. 在编辑器构建面板选择 Web Mobile 或 WeChat Mini Game；填自己的 AppID，配置合法域名、录音/隐私授权，微信开发者工具和真机验证。iOS/Android 原生录音适配仍待实现。
目前程序化 UI、角色线条占位及导出的原画可选加载；尚未在 Cocos 编辑器运行、编译、导入或打包，不宣称可直接发布。无 TTS、完整安全区适配、骨骼动画、持久化成长、生产认证。
