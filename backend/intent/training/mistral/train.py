import json
import torch
import os
import shutil
torch.backends.cuda.matmul.allow_tf32 = False
torch.backends.cudnn.allow_tf32 = False
from transformers import BitsAndBytesConfig
from backend.env import load_env
from train.mistral.generate_data import generate_data
from train.dataset import Dataset

from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model
from trl import SFTTrainer
import argparse

parser = argparse.ArgumentParser(description="Intent Trainder")
parser.add_argument("--epochs")
parser.add_argument("--records")
args = parser.parse_args()

env = load_env()

# MODEL_NAME = "ministral/Ministral-3b-instruct"
# OUTPUT_DIR = "./models/mistral3b/mistral3b-intent-model"
# merged_output_dir = "./models/mistral3b/mistral3b-intent-model-merged"
MODEL_NAME = env.get("MODEL_NAME")
OUTPUT_DIR = env.get("MODEL_PATH")
MERGED_OUTPUT_DIR = env.get("MODEL_MERGED_PATH")

DATASET_PATH = env.get("DATASET_PATH")

epochs = int(args.epochs) if args.epochs else 3
records = int(args.records) if args.records else 2400

print(f"Epocks: {epochs}")
print(f"Records: {records}")

if os.path.exists(OUTPUT_DIR):
    shutil.rmtree(OUTPUT_DIR)
if os.path.exists(MERGED_OUTPUT_DIR):
    shutil.rmtree(MERGED_OUTPUT_DIR)

generate_data(DATASET_PATH, records)
dataset = Dataset.load(DATASET_PATH)

print(json.dumps(dataset.intent_percentages()))

dataset = load_dataset("json", data_files=DATASET_PATH)

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
tokenizer.pad_token = tokenizer.eos_token

quantization_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16)
# Load model WITHOUT quantization - clean fp16
model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    quantization_config=quantization_config,
    dtype=torch.float16,
    device_map="auto"
)

# model = model.to('cuda:0')

# Apply LoRA (no k-bit preparation needed)
lora = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, lora)

trainer = SFTTrainer(
    model=model,
    train_dataset=dataset["train"],
    processing_class=tokenizer,
    args=TrainingArguments(
        output_dir=OUTPUT_DIR,
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        num_train_epochs=epochs,
        logging_steps=10,
        save_strategy="epoch",
        optim="adamw_torch",
        learning_rate=2e-4,
        report_to="none",
        bf16=False,
        fp16=False
    )
)

trainer.train()

# Merge and save the full model
print("Merging LoRA adapter with base model...")

trained_model = trainer.model
merged_model = trained_model.merge_and_unload()

# Save the merged model
print(f"Saving merged model to {MERGED_OUTPUT_DIR}")

merged_model.save_pretrained(
    MERGED_OUTPUT_DIR,
    safe_serialization=True
)

tokenizer.save_pretrained(MERGED_OUTPUT_DIR)

