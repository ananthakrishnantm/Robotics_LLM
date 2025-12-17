import os
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_NAME = "qwen2.5-coder-7b-instruct-q4_k_m"
MODEL_DIR = Path("models") / MODEL_NAME

# Make sure the folder exists
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Automatically download if not already present
if not (MODEL_DIR / "config.json").exists():  # simple check
    print(f"Downloading model {MODEL_NAME}...")
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, cache_dir=str(MODEL_DIR))
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, cache_dir=str(MODEL_DIR))
else:
    print(f"Model already downloaded at {MODEL_DIR}")
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)

# Example: generate text
input_text = "def fibonacci(n):"
inputs = tokenizer(input_text, return_tensors="pt")
outputs = model.generate(**inputs, max_new_tokens=50)
print(tokenizer.decode(outputs[0]))
