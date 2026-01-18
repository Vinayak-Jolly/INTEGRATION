"""
hf_client.py

Thin wrapper around a Hugging Face causal language model.
This module provides a single function to call the LLM for reasoning.
"""
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from llm.model_config import MODEL_NAME, MAX_NEW_TOKENS, TEMPERATURE

_tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

_model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    load_in_4bit=True,
    device_map="auto"
)

_model.eval()



def call_llm(prompt: str) -> str:
    """
    Sends a prompt to the local Hugging Face model and returns generated text.
    This function performs no validation or decision logic.
    """

    inputs = _tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
    )

    inputs = {k: v.to(_model.device) for k, v in inputs.items()}

    with torch.no_grad():
        output_ids = _model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            temperature=TEMPERATURE,
            do_sample=True,
        )

    generated_text = _tokenizer.decode(
        output_ids[0],
        skip_special_tokens=True,
    )

    # Return only the newly generated portion
    return generated_text[len(prompt):].strip()
