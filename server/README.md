# 本地开发 API
在仓库根目录执行：
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r server/requirements.txt
cd server
uvicorn app:app --host 127.0.0.1 --port 8000
```
默认内存会话、规则模拟（非AI），不需要密钥。/health 显示模式。通过环境变量 LLM_BASE_URL（兼容 /chat/completions）、LLM_MODEL、LLM_API_KEY 启用独立裁判和 NPC；通过 ASR_BASE_URL（兼容 /audio/transcriptions）、ASR_MODEL、ASR_API_KEY 启用语音转写。示例 .env 不会自动加载，需手动 export 或使用 uvicorn --env-file 并安装 python-dotenv。密钥勿提交。
模型 API 可能收费；未进行实际调用。服务未实现身份认证、持久化、限流、生产隐私策略，禁止直接暴露公网。微信真机需要经过安全加固的 HTTPS 测试网关。
```sh
cd ..
python -m pytest -q tests server
```

## V0.5 NPC 语音
设置 TTS_BASE_URL、TTS_MODEL、TTS_VOICE 与可选 TTS_API_KEY、TTS_VOICE_MAP（JSON）连接兼容 /audio/speech 的服务。使用 MP3 返回值；音色名称需由部署者按供应商支持配置，不内置密钥，不默认发起收费调用。GET /v1/sessions/{sid}/speech/{revision}.mp3 只朗读服务器已有NPC台词，不能提交任意文本。会话内短期缓存（10分钟、总24MiB、单条3MiB），删除会话清除缓存。未配置或失败不阻断字幕及对话。服务仍无生产认证或请求限流，禁止公开暴露。

## V0.6 临时剧情
手动创建无需模型，AI辅助需LLM配置。临时草稿内存存放，30分钟后不能开启新会话；主动删除同时清除关联会话。已开启会话仍需主动删除；不得提交真实识别信息。开发接口不具备生产认证。

## V0.8 只读运营台
设置随机 OPS_TOKEN（至少24字符）后，在本机打开 http://127.0.0.1:8000/ops，输入令牌，查看30关、10 NPC 和模型配置状态。令牌不保存于浏览器，不显示密钥，不提供修改或用户记录读取。仅开发环境使用；配置状态不等于连通验证。

## 接手说明
实际端点以 app.py、运行中的 /docs、/openapi.json 为准。完整 curl 烟测、模型环境变量和安全边界见 [本地接手手册](../docs/LOCAL_AGENT_HANDOFF.md)。V0.8 基线CI成功；无真实模型调用记录。现为内存会话，进程重启丢失，尚无 SQLite/用户鉴权/服务端成长/限流。临时草稿过期不清理已创建会话。
