from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from dotenv import load_dotenv
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse

load_dotenv()

app = Flask(__name__)

# 简化示例：使用内存保存会话。生产环境建议使用 Redis/数据库。
SESSIONS: Dict[str, "LeadSession"] = {}


QUESTIONS = [
    "你好！为了更快帮你匹配方案，我先问 5 个小问题。\n1) 你们的行业是什么？",
    "2) 你们公司大概有多少人？（例如：1-10 / 11-50 / 51-200 / 200+）",
    "3) 你们希望解决的核心问题是什么？",
    "4) 预算范围大概是多少？（例如：<$500 / $500-$2000 / $2000+）",
    "5) 希望什么时候上线？（例如：立即 / 1个月内 / 3个月内）",
]


@dataclass
class LeadSession:
    step: int = 0
    answers: List[str] = field(default_factory=list)
    done: bool = False

    def append_answer(self, answer: str) -> None:
        self.answers.append(answer.strip())
        self.step += 1
        if self.step >= len(QUESTIONS):
            self.done = True


def score_lead(answers: List[str]) -> int:
    """根据简单规则打分。可按业务需要替换为更复杂模型。"""
    score = 0

    if len(answers) < 5:
        return score

    company_size = answers[1].lower()
    budget = answers[3].lower()
    timeline = answers[4].lower()

    if "51" in company_size or "200" in company_size or "+" in company_size:
        score += 30
    elif "11" in company_size:
        score += 20
    else:
        score += 10

    if "2000" in budget or "2,000" in budget or "+" in budget:
        score += 35
    elif "500" in budget:
        score += 20
    else:
        score += 10

    if "立即" in timeline or "1个月" in timeline or "asap" in timeline:
        score += 35
    elif "3个月" in timeline:
        score += 20
    else:
        score += 10

    return min(score, 100)


def classify_lead(score: int) -> str:
    if score >= 75:
        return "🔥 高意向"
    if score >= 50:
        return "✨ 中意向"
    return "🌱 低意向"


def next_reply(phone: str, incoming_msg: str) -> str:
    session = SESSIONS.get(phone)

    if session is None:
        session = LeadSession(step=0)
        SESSIONS[phone] = session
        return (
            "欢迎咨询！我是自动助手，可以先帮你做需求筛选并安排顾问。\n"
            "回复“开始”即可进入 1 分钟问卷。"
        )

    if incoming_msg.strip().lower() in {"开始", "start", "hi", "hello"} and session.step == 0 and not session.answers:
        return QUESTIONS[0]

    if session.step < len(QUESTIONS):
        if session.step == 0 and not session.answers:
            # 用户未输入开始但直接发需求，也接受并继续
            session.append_answer(incoming_msg)
        else:
            session.append_answer(incoming_msg)

        if not session.done:
            return QUESTIONS[session.step]

        score = score_lead(session.answers)
        level = classify_lead(score)

        summary = (
            "感谢填写，已完成初步评估 ✅\n"
            f"客户分级：{level}（{score}/100）\n\n"
            "我们会尽快安排顾问与你联系。\n"
            "如果方便，请留下你的邮箱或电话。"
        )
        return summary

    return "我们已收到你的信息，顾问会尽快联系你。"


@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    incoming_msg = request.form.get("Body", "")
    sender = request.form.get("From", "unknown")

    response = MessagingResponse()
    msg = response.message()
    msg.body(next_reply(sender, incoming_msg))

    return str(response)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
