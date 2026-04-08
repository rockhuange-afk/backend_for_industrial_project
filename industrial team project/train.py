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

peft_config = LoraConfig(
    task_type = TaskType.CAUSAL_LM,
    inference_mode = False,
    r=8,
    lora_alpha=16,
    lora_dropout=0.1,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
)

model = get_peft_model(model, peft_config)
model.print_trainable_parameters()

def preprocess_training_data(example):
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
    labels = list(full_input_ids)
    labels[:prompt_len] = [-100] * prompt_len
    attention_mask = [1] * len(full_input_ids)

    return {
        "input_ids": full_input_ids,
        "attention_mask": attention_mask,
        "labels": labels
    }

raw_dataset = load_dataset("jsonl", data_files=DATA_PATH, split="train")
dataset = raw_dataset.map(
    lambda x: preprocess_training_data(x, tokenizer),
    batched=False,
    remove_columns=raw_dataset.column_names,
    desc="Applying completion-only labels"
)
data_collator = DataCollatorWithPadding(tokenizer=tokenizer, padding=True)

training_args = SFTConfig(
    output_dir=OUTPUT_DIR,
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    learning_rate=1e-4,
    num_train_epochs=10,
    weight_decay=0.05,
    lr_scheduler_type="cosine",
    warmup_ratio=0.1,
    fp16=not torch.cuda.is_bf16_supported(),
    bf16=torch.cuda.is_bf16_supported(),
    logging_steps=10,
    save_strategy="epoch",
    dataset_text_field=None,
    packing=False,
    remove_unused_columns=True,
    report_to="none"
)

trainer = SFTTrainer(
    model=model,
    train_dataset=dataset,
    data_collator=data_collator,
    args=training_args,
)

trainer.train()

trainer.save_model(OUTPUT_DIR)
processor.save_pretrained(OUTPUT_DIR)

print("training completed")