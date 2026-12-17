# 美术设定 · 纸上江湖
## 视觉主张
原创2D抽象线条漫画，不追求写实或复杂二次元。米白纸面、深墨描边、低饱和角色色、红色强调。人物大头、小躯干、长手臂、简洁轮廓；不同发型、眼镜、衣服和姿态区分角色。情绪由眉、眼、嘴和身体动作表达。
## 色板
paper #F5F0E5, ink #252525, muted #857C70, office #A8BDB0, family #D6B993, social #ABB6CE, accent #BC6150, success #6C9479, warning #C89A50。语义不能只用颜色区分。
## 比例与线条
角色透明画布 256×320，头部约宽92、高96，脚底 y=300；默认人物正面略侧，源资产统一锚点(128,300)。轮廓3px，内部2.5px，圆端。头像裁切头部可复用。场景1600×900，地平线/地面统一，角色脚底靠地线；主体留空，背景降低对比。概念界面720×1280竖屏，宽屏布局另见 UX。
## 表情与动作
neutral、annoyed、surprised、smile；待扩充 speaking、blink、thinking、sweat、defeated、concede。制作动画时拆分头、身体、四肢、眉眼、嘴、道具，保留原始路径和 pivot；idle 1–2s，blink 100–200ms，talk 随播放时序切换嘴型，impact 200–350ms。严禁靠高频闪烁反馈。
## 资产管线
assets/ 下为可编辑 SVG 源稿，非 Cocos 项目 assets 目录；导出统一透明 PNG/WebP（依目标平台支持情况选取）到实际项目 assets/art，设置 sprite frame、图集及导入参数；不依赖运行时 SVG 渲染。背景单图/分层、角色图集、UI 图集独立分包；不要将大型原画概念图打入首包。保留中文字体授权记录，不提交系统字体。
## 命名
characters/{npc_id}/{expression}.svg；scenes/{scene_id}.svg；ui/{icon}.svg；concept/ 为视觉设定稿；manifest.json 记录尺寸/锚点/类型。原画为本项目原创程序化矢量初稿，可继续用 Inkscape/Figma 精修。尚未验收 Cocos 导入及逐帧动画。
