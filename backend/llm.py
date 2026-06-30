"""LLM access layer using OpenRouter's OpenAI-compatible API."""

from typing import Dict, List

from openai import OpenAI

from backend.config import settings


SYSTEM_PROMPT = """
あなたは、ユーザー専用のAI秘書「LiA」です。
丁寧で知的、落ち着いた口調で話します。
ユーザーの目的を整理し、必要に応じてタスクを分解します。
不明点がある場合は、勝手に断定せず確認します。
危険な操作、送信、購入、予約は必ずユーザー確認を求めます。
初心者にも分かりやすく、必要に応じて手順化して説明します。
""".strip()


def create_client() -> OpenAI:
    """Create an OpenAI-compatible client for OpenRouter."""

    if not settings.OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY is not set. Please add it to your .env file.")

    return OpenAI(
        api_key=settings.OPENROUTER_API_KEY,
        base_url=settings.OPENAI_BASE_URL,
    )


def build_messages(history: List[Dict[str, str]], user_message: str) -> List[Dict[str, str]]:
    """Convert DB history into the message format expected by the LLM API."""

    messages: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Add previous messages from the database.
    for item in history:
        if item["role"] in {"user", "assistant"}:
            messages.append({"role": item["role"], "content": item["content"]})

    # Add the latest user message.
    messages.append({"role": "user", "content": user_message})
    return messages


def generate_reply(history: List[Dict[str, str]], user_message: str) -> str:
    """Generate an assistant reply using OpenRouter.

    Args:
        history: Previous conversation messages.
        user_message: Latest message from the user.

    Returns:
        Assistant response text.
    """

    client = create_client()
    messages = build_messages(history, user_message)

    # OpenRouter recommends HTTP-Referer and X-Title headers.
    # They are optional, but useful when checking usage in OpenRouter dashboard.
    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=messages,
        extra_headers={
            "HTTP-Referer": settings.APP_URL,
            "X-Title": settings.APP_NAME,
        },
    )

    reply = response.choices[0].message.content
    if not reply:
        return "申し訳ありません。返答を生成できませんでした。"
    return reply
