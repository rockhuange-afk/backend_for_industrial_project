from transformers import AutoProcessor, AutoModelForImageTextToText, DataCollatorWithPadding
import torch
from peft import get_peft_model, LoraConfig, TaskType
from trl import SFTTrainer, SFTConfig
from datasets import load_dataset

MODEL_ID = "Qwen/Qwen3.5-0.8B"
DATA_PATH = "ai_training_data.jsonl"
OUTPUT_DIR = "./qwen-08b-lora"

processor = AutoProcessor.from_pretrained(MODEL_ID)
tokenizer = processor.tokenizer
tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "right"

model = AutoModelForImageTextToText.from_pretrained(
    MODEL_ID,
    dtype=torch.bfloat16,
    device_map="auto"
)

def preprocess_training_data(example, tokenizer):
    messages = example["messages"]
    full_input_ids = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=False,
        padding=False,
        truncation=True,
    )
    prompt_messages = messages[:2]
    prompt_input_ids = tokenizer.apply_chat_template(
        prompt_messages,
        tokenize=True,
        add_generation_prompt=True,
        padding=False,
        truncation=True,
    )
    prompt_len = len(prompt_input_ids)
    full_len = len(full_input_ids)
    labels = list(full_input_ids)
    labels[:prompt_len] = [-100] * prompt_len
    attention_mask = [1] * full_len

    return {
        "input_ids": full_input_ids,
        "attention_mask": attention_mask,
        "labels": labels
    }

raw_dataset = load_dataset("json", data_files=DATA_PATH, split="train")
dataset = raw_dataset.map(
    preprocess_training_data,
    fn_kwargs={"tokenizer": tokenizer},
    batched=False,
    remove_columns=raw_dataset.column_names,
    desc="Applying completion-only labels"
)

# 抽样检查
sample = dataset[0]
print(f"Total tokens: {len(sample['input_ids'])}")
print(f"Masked tokens (-100 count): {sample['labels'].count(-100)}")

# 解码查看模型实际学习的部分
learning_tokens = [t for t in sample['labels'] if t != -100]
print("--- 模型将学习生成的文本部分 ---")
print(tokenizer.decode(learning_tokens))