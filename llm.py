import os
from functools import lru_cache
from typing import Any

import torch
from dotenv import load_dotenv
from transformers import pipeline
from transformers.pipelines.base import Pipeline


load_dotenv()

MODEL_ID = os.getenv("LLM_MODEL_ID", "meta-llama/Llama-3.2-3B-Instruct")
MAX_NEW_TOKENS = int(os.getenv("LLM_MAX_NEW_TOKENS", "256"))
BEATRIZ_MAX_NEW_TOKENS = int(os.getenv("BEATRIZ_MAX_NEW_TOKENS", "96"))


class LlamaService:
    def __init__(self) -> None:
        self._pipeline: Pipeline | None = None

    def _load_pipeline(self) -> Pipeline:
        if self._pipeline is None:
            model_options: dict[str, Any] = {
                "model": MODEL_ID,
                "dtype": torch.bfloat16 if torch.cuda.is_available() else torch.float32,
                "device_map": "auto",
            }

            hf_token = os.getenv("HF_TOKEN")
            if hf_token:
                model_options["token"] = hf_token

            self._pipeline = pipeline("text-generation", **model_options)
            self._pipeline.model.eval()

            if self._pipeline.tokenizer.pad_token_id is None:
                self._pipeline.tokenizer.pad_token_id = (
                    self._pipeline.tokenizer.eos_token_id
                )

        return self._pipeline

    def generate(self, user_message: str) -> str:
        generator = self._load_pipeline()
        messages = [
            {
                "role": "system",
                "content": (
                    "Você é MiniAtlas, um assistente de inteligência artificial. "
                    "Responda em português do Brasil com clareza e objetividade."
                ),
            },
            {"role": "user", "content": user_message},
        ]

        outputs = generator(
            messages,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
            repetition_penalty=1.05,
            use_cache=True,
            pad_token_id=generator.tokenizer.eos_token_id,
        )

        generated_message = outputs[0]["generated_text"][-1]
        return generated_message["content"].strip()


@lru_cache
def get_llm_service() -> LlamaService:
    return LlamaService()
