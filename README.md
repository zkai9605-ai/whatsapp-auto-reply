# WhatsApp 自动回复 + 客户筛选示例

这是一个可直接运行的最小示例：
- 使用 **Twilio WhatsApp Sandbox** 接收消息
- 自动提问 5 个问题做线索筛选
- 按规则给客户打分并分级（高/中/低意向）

## 1) 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) 启动服务

```bash
cp .env.example .env
python app.py
```

默认监听：`http://localhost:5000/whatsapp`

## 3) 配置 Twilio WhatsApp Sandbox

在 Twilio 控制台中把 **WHEN A MESSAGE COMES IN** 指向你的 webhook 地址：

```text
https://<你的公网域名>/whatsapp
```

本地调试可用 `ngrok` 暴露端口：

```bash
ngrok http 5000
```

## 4) 对话逻辑

用户首次发消息时会收到欢迎语。
- 输入 `开始`（或 `start/hi/hello`）进入问卷。
- 共 5 个问题：行业、人数、痛点、预算、上线时间。
- 回答完后返回评分与意向等级。

## 5) 生产化建议

- 把 `SESSIONS` 改成 Redis / 数据库，避免服务重启丢失状态。
- 将评分规则改为可配置（如 YAML 或后台管理）。
- 增加“转人工”关键词（如：`人工`/`sales`）。
- 接入 CRM（HubSpot、Salesforce、Notion 等）自动建档。

---

如果你愿意，我可以下一步帮你改成：
1. **多语言版本（中英切换）**
2. **带转人工与黑名单过滤**
3. **接入你的真实客户字段和打分规则**
