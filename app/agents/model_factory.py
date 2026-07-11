from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel


load_dotenv()


def create_chat_model() -> BaseChatModel:
    enable_thinking = os.getenv("DASHSCOPE_ENABLE_THINKING", "false").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    return init_chat_model(
        model=os.getenv("DASHSCOPE_CHAT_MODEL", "qwen3.5-plus"),
        model_provider="openai",
        base_url=os.getenv(
            "DASHSCOPE_BASE_URL",
            "https://dashscope.aliyuncs.com/compatible-mode/v1",
        ),
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        streaming=True,
        extra_body={"enable_thinking": enable_thinking},
    )
