"""Streamlit frontend for LiA Phase1."""

import uuid

import requests
import streamlit as st
from dotenv import dotenv_values


# Load BACKEND_URL from .env without exposing API keys in the UI.
config = dotenv_values(".env")
BACKEND_URL = config.get("BACKEND_URL", "http://localhost:8000")


st.set_page_config(
    page_title="LiA - Personal AI Secretary",
    page_icon="🤖",
    layout="wide",
)


# -----------------------------
# Session state initialization
# -----------------------------
# Streamlit reruns this file after each user interaction.
# st.session_state keeps values between reruns.
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "こんにちは。私はAI秘書のLiAです。今日は何をお手伝いしましょうか？",
        }
    ]


# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    st.title("LiA")
    st.caption("Personal AI Secretary - Phase1")
    st.write("このPhaseでは、AIチャット・会話履歴・SQLite保存を実装しています。")

    st.divider()
    st.write("**Session ID**")
    st.code(st.session_state.session_id)

    if st.button("会話をリセット", use_container_width=True):
        try:
            requests.delete(f"{BACKEND_URL}/chat/{st.session_state.session_id}", timeout=10)
        except requests.RequestException:
            # Even if backend reset fails, reset the visible frontend messages.
            pass

        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "会話をリセットしました。新しく始めましょう。",
            }
        ]
        st.rerun()


# -----------------------------
# Main chat UI
# -----------------------------
st.title("LiA - Personal AI Secretary")
st.caption("OpenRouter APIを使ったAI秘書チャットアプリです。")

# Display conversation messages.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# User input box.
user_input = st.chat_input("LiAに相談したいことを入力してください")

if user_input:
    # Add user message to the frontend immediately.
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Ask backend to generate a reply.
    with st.chat_message("assistant"):
        with st.spinner("LiAが考えています..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={
                        "message": user_input,
                        "session_id": st.session_state.session_id,
                    },
                    timeout=60,
                )
                response.raise_for_status()
                data = response.json()
                reply = data["reply"]

            except requests.RequestException as exc:
                reply = (
                    "バックエンドまたはOpenRouter APIとの通信でエラーが発生しました。\n\n"
                    "確認してください：\n"
                    "1. FastAPIバックエンドが起動しているか\n"
                    "2. .envにOPENROUTER_API_KEYが設定されているか\n"
                    "3. OpenRouterの無料モデル名が現在利用可能か\n\n"
                    f"エラー詳細: `{exc}`"
                )

            st.markdown(reply)

    # Save assistant reply to frontend session state.
    st.session_state.messages.append({"role": "assistant", "content": reply})
