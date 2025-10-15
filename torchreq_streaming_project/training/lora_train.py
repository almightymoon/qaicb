# torchreq_streaming_project/training/lora_train.py
from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments
from peft import get_peft_model, LoraConfig, TaskType
from datasets import load_dataset

model_name = "tiiuae/falcon-7b-instruct"  # or mistral
dataset = load_dataset("Abirate/english_quotes")

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# LoRA config
peft_config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=["query_key_value"],
    lora_dropout=0.1,
    task_type=TaskType.CAUSAL_LM
)

model = get_peft_model(model, peft_config)

def tokenize(batch):
    return tokenizer(batch["quote"], truncation=True, padding="max_length", max_length=128)

dataset = dataset.map(tokenize)
training_args = TrainingArguments(
    output_dir="./models/lora_finetuned",
    per_device_train_batch_size=4,
    num_train_epochs=1,
    logging_dir="./logs",
    save_strategy="epoch"
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"],
)

trainer.train()
model.save_pretrained("./models/lora_finetuned")
