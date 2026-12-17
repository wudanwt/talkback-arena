# 第一批 AI 高清原画
独立于旧 SVG 占位素材。角色整张 RGBA 设定图尚需拆件、清理和导入 Cocos；不直接进入小游戏首包。启动界面和风格稿里的找不同符号易误导玩法，正式版需替换为语音博弈符号。

- concept/art-direction.png — 1448×1086
- characters/player_a/concept-sheet.png — 1086×1448
- characters/boss/concept-sheet.png — 1086×1448
- characters/blamer/concept-sheet.png — 1086×1448
- characters/relative/concept-sheet.png — 1086×1448
- characters/host/concept-sheet.png — 1086×1448
- scenes/office.png — 1672×941
- ui/splash-concept.png — 941×1672

manifest.json 在原始 PNG 重组且 SHA-256 验证通过后生成。

## v0.3 运行素材
五名角色各4张独立表情头像已建立裁切定义，使用 tools/prepare_original_art.py 从本目录原始 PNG 重建。先验证原始文件大小、SHA-256、尺寸、透明通道，再使用人工裁切坐标、局部遮罩及连通域清理，统一384×384透明画布。保留实际表情语义：甩锅侠有 worried 无 smile；热心亲戚有 curious 无 annoyed；缺失表情回退 neutral。其余 NPC、玩家B及非职场背景继续使用 SVG。原画文件保持不变。
启动界面仅为概念参考，未作为运行界面加载，避免误导为找不同以及虚假最高分。全身、骨骼拆件、动效和其他场景待后续制作。
