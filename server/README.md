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
python -m pytest -q tests server/test_app.py
```
