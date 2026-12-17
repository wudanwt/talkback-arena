# 开发协作约束
先读 README、docs/ARCHITECTURE.md、docs/PLATFORMS.md、docs/AI_DESIGN.md、TODO。只采用 Cocos Creator + TypeScript 客户端路线；不要引入 Godot。微信小游戏与 H5 首发，普通小程序单独评估。业务域与平台接口分离，禁止 wx/window 进入业务层。服务端独立控制数值及状态；禁止让 LLM 自评或直接写 XP。保留 assets 原始 SVG，不将概念图打入首包；导出位图由可复现工具完成。新增功能须有测试、清楚记录未验证事项；不得将 mock 或设计稿冒充实际联调。凭据禁止入库。先完成 P0 可运行闭环，再加模式和复杂动画。
