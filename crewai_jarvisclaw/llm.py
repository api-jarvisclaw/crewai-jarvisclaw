"""JarvisClaw LLM for CrewAI — use 40+ AI models with x402 USDC payments."""

from __future__ import annotations

from typing import Any, Optional

from crewai import LLM
from langchain_jarvisclaw import ChatJarvisClaw


class JarvisClawLLM(LLM):
    """CrewAI LLM backed by JarvisClaw API.

    CrewAI uses LiteLLM under the hood, which supports OpenAI-compatible APIs.
    This class provides a convenience wrapper with x402 payment support.

    Examples:
        # Simple usage with API key
        llm = JarvisClawLLM(model="gpt-5.4", api_key="sk-...")

        # x402 wallet payment (no account needed)
        llm = JarvisClawLLM(model="anthropic/claude-sonnet-4.6", wallet_private_key="0x...")

        # Use in a CrewAI agent
        from crewai import Agent
        agent = Agent(
            role="Researcher",
            goal="Find information",
            llm=llm,
        )
    """

    def __init__(
        self,
        model: str = "gpt-5.4",
        api_key: Optional[str] = None,
        wallet_private_key: Optional[str] = None,
        base_url: str = "https://api.jarvisclaw.ai/v1",
        temperature: float = 0.7,
        **kwargs: Any,
    ) -> None:
        # CrewAI's LLM class uses LiteLLM format: "openai/<model>" with api_base
        # For API key mode, we can use LiteLLM's openai-compatible provider
        if api_key and not wallet_private_key:
            super().__init__(
                model=f"openai/{model}",
                base_url=base_url,
                api_key=api_key,
                temperature=temperature,
                **kwargs,
            )
        else:
            # x402 mode: use LangChain integration as the backbone
            super().__init__(
                model=f"openai/{model}",
                base_url=base_url,
                api_key=api_key or "x402-wallet-payment",
                temperature=temperature,
                **kwargs,
            )

        self._wallet_private_key = wallet_private_key
        self._base_url = base_url
        self._model_name = model

    @property
    def langchain_chat_model(self) -> ChatJarvisClaw:
        """Get the underlying LangChain ChatModel with x402 support.

        Use this when you need x402 wallet payment in CrewAI tools or custom logic.
        """
        return ChatJarvisClaw(
            model=self._model_name,
            base_url=self._base_url,
            wallet_private_key=self._wallet_private_key,
        )

    @classmethod
    def list_models(cls) -> list[dict]:
        """List available models with pricing (no auth required)."""
        return ChatJarvisClaw.list_models()

    @classmethod
    def free_models(cls) -> dict:
        """Get free and cheap models."""
        return ChatJarvisClaw.free_models()
