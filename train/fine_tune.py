# train/fine_tune.py
"""
Fine-tune stub (QLoRA/LoRA). No training is executed in this stub.
It prints the resolved arguments and exits with 0 to satisfy CI.
If you install the deps later, you can flesh it out.
"""
from __future__ import annotations
import argparse, json, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base_model", default="TinyLlama/TinyLlama-1.1B-Chat-v1.0")
    ap.add_argument("--train_file", required=True)
    ap.add_argument("--output_dir", default="outputs/lora")
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--qlora", action="store_true")
    args = ap.parse_args()
    print("[STUB] Fine-tune args:", json.dumps(vars(args), indent=2))
    print("[STUB] Skipping actual training (per project scope).")
    sys.exit(0)

if __name__ == "__main__":
    main()
