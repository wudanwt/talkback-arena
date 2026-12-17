# API 与结构化契约 v0.1（设计）
POST /v1/sessions {scenarioId,profileId,mode,seed?} → {sessionId,revision,state,npcTurn}
POST /v1/audio {sessionId,turnId,format} multipart → {audioId,transcript,confidence,needsConfirmation}
POST /v1/sessions/{id}/turns {turnId,idempotencyKey,revision,text,audioId?} → {revision,state,judge,npcTurn?,finished}
GET /v1/sessions/{id}/review → {outcome,scores,evidence,coach,skills,xp}
DELETE /v1/sessions/{id} → 删除状态；GET/PUT /v1/profile；DELETE /v1/profile/data。
可选 WebSocket /v1/events：tokenized session, seq, type, payload；断线用 lastSeq 恢复，HTTP 轮询作为兼容路径。
## 类型
Judge: dimensions: Record<logic|counter|tact|boundary|expression|reaction, number|null>; evidence: [{dimension,quote,reason}]; tactics:[{tag,quote}]; goalEvidence:[{goalId,quote,status}]; risk:{level,reason}; uncertainty:boolean。
NpcTurn: {utterance,expression:neutral|annoyed|surprised|smile,animation, strategyTags, audioUrl?,concession?}。
State: {turn,revision,phase,stance,relationship,pressure,goalFlags,finished,outcome?}。
错误：401 未登录、403 无权、409 revision冲突、413 音频超限、422 格式/参数、429 限流、503 暂时不可用。统一 {code,message,retryable,traceId}。
## 约束
模型输出经 schema、枚举和长度验证，超时或畸形输出有限重试。客户端不可直接提交 XP/分数；重复 idempotencyKey 返回原结果；冲突先读取新状态。授权短期 audio URL，不记录明文密钥；每个会话只允许本人访问。实际 OpenAPI/JSON Schema 在实现时生成并契约测试。

## v0.4 原型实际接口补充
turn.dimensions 六维（reaction固定null）、evidence、tactics、skills、goalEvidence、risk、uncertainty、alternatives、findFaultIndex、source、rubricVersion。score由后端归一权重计算，不采信LLM总分。state返回stance、relationship、goals、finished、outcome。证据引文必须是当前相应台词的子串；这只验证引用存在，不代表语义正确。AI低置信不更新目标/状态，模拟不更新目标。客户端本地成长非服务端权威、不可用于排名。

## v0.5 语音协议
/health 与 session create 返回 tts 布尔值。GET /v1/sessions/{sid}/speech/{revision}.mp3 返回 MP3；revision=0为开场，后续为指定回合的NPC台词。结束回合不合成下一句。404无会话/台词，503未配置或失败。Cache-Control:no-store。只读服务器已有文本；客户端可关闭、停止或重听。暂不传音素/时间戳，音频开始/结束只驱动说话提示动画，不宣称精确口型。

## v0.6 临时剧情
POST /v1/scenarios/draft {scene,npcId,temperament,incident,opening,goal,difficulty,useAI} → {scenario,expiresIn:1800}。POST /v1/sessions 可使用返回的 custom_ ID；POST /v1/scenarios/{id}/discard 删除草稿及关联会话。AI仅辅助标题和训练方向，不修改玩家输入事实。422非法字段、503模型不可用、404草稿过期。临时挑战不计入成长。

## V0.8 本地活动及运营
本地 activity.v1：days、dailyDone、arenaBest、arenaRuns；UTC日期，最多保留366天记录。每日关卡按日期与稳定排序轮换；擂台按难度顺序、同级轮换，无重复，耗尽题库本轮结束。自定义关卡不计活动或战报。分享仅匿名摘要文字；战报卡为客户端页面，可截图，未实现PNG导出/平台原生转发。GET /v1/ops/inventory 需 X-Ops-Token，返回内置库及配置布尔值，禁用时404，不暴露玩家或密钥。

## V0.8 当前联调端点（覆盖上方早期设计中的不一致）
以 server/app.py / 实际 OpenAPI 为准；早期 WebSocket、profile API、audioId、统一错误 envelope、签名URL等均未实现。
| 方法及路径 | 当前输入/输出 |
|---|---|
| GET /health | status、mode、asr、tts、productionReady |
| POST /v1/sessions | scenarioId、profile(可选对象) → sessionId、revision、npc、tts、mode |
| POST /v1/sessions/{sid}/turns | turnId、idempotencyKey、revision、text → turn、revision、state、finished、mode |
| GET /v1/sessions/{sid}/review | turns、score、finished、outcome、goals |
| DELETE /v1/sessions/{sid} | deleted |
| POST /v1/audio | multipart file → transcript、needsConfirmation |
| GET /v1/sessions/{sid}/speech/{revision}.mp3 | MP3或错误；no-store |
| POST /v1/scenarios/draft | 见V0.6 |
| POST /v1/scenarios/{scenario_id}/discard | discarded |
| GET /ops | 可选本地只读运营台HTML |
| GET /v1/ops/inventory | X-Ops-Token；内置关卡/NPC与配置状态 |

当前 FastAPI 错误通常为 detail 字段；无生产身份认证，不能公网直接使用。真实语音/模型未验证。烟测见 LOCAL_AGENT_HANDOFF.md。
