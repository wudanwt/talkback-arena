# V0.7 美术资产
- characters/cast-sheet.png：AI生成1536×1024透明全身素材板，8格，按行：player_b、sarcastic、moralist、arguer、director、credit、borrower、player_alt。
- concept/ui-reference.png、concept/visual-reference.png：AI生成的综合视觉设定参考，不是实际界面截图或交付证明；其中数字、按钮、技能等级和资产统计均为画面中的示例，不能当作实现结果。不得直接切割为可交互UI。
- scenes/home.svg、scenes/cafe.svg：独立原创程序化矢量背景，非AI高清背景，作为可编辑游戏素材使用。
- ui/：9个技能图标及1个语音主题标识，原创SVG。
- source-manifest.json：三张AI源图原始字节校验。
运行 tools/sync_assets.py 生成20张额外运行贴图（8张全身静态角色、2张背景、10张图标）。新角色只有一个真实绘制姿态，不能冒充多表情；旧5角色仍使用之前头像，缺少资源时回退SVG。player_alt 暂为备用立绘未开放选择。旧启动概念稿保留但不加载。正式独立启动封面、AI高清家庭/社交背景、全身表情序列、骨骼拆件、口型、图集与资源分包仍待制作及真机验证。
