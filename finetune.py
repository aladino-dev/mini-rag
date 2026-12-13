"""Étape 4 : fine-tuning LoRA d'un petit modèle (tri de tickets -> JSON).

python finetune.py            # évalue, entraîne, réévalue
python finetune.py --rapide   # 20 pas, pour vérifier que tout tourne
"""
import json
import random
import sys
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = "HuggingFaceTB/SmolLM2-135M-Instruct"
HERE = Path(__file__).parent
SYSTEM = "Classe le message du client. Réponds uniquement en JSON avec les clés categorie et priorite."


def load(name):
    return [json.loads(l) for l in (HERE / "data" / name).read_text(encoding="utf-8").splitlines()]


def prompt_ids(tok, message):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": message}]
    text = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
    return tok(text, add_special_tokens=False)["input_ids"]


@torch.no_grad()
def evaluate(model, tok, data):
    model.eval()
    valid = exact = 0
    for ex in data:
        ids = torch.tensor([prompt_ids(tok, ex["message"])])
        out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=30,
                             do_sample=False, pad_token_id=tok.eos_token_id)
        txt = tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()
        try:
            got = json.loads(txt)
            valid += 1
            exact += got == json.loads(ex["reponse"])
        except json.JSONDecodeError:
            pass
    print(f"  JSON valide : {valid}/{len(data)}   réponse exacte : {exact}/{len(data)}")


def main():
    torch.manual_seed(0)
    random.seed(0)
    quick = "--rapide" in sys.argv
    tok = AutoTokenizer.from_pretrained(BASE)
    model = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.float32)
    train, test = load("train.jsonl"), load("test.jsonl")

    print("Avant entraînement :")
    evaluate(model, tok, test)

    # LoRA : le modèle est gelé, on n'entraîne que de petites matrices ajoutées.
    model = get_peft_model(model, LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05,
                                             target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-3)

    steps = 20 if quick else 250
    model.train()
    for step in range(steps):
        batch = random.sample(train, 4)
        seqs = []
        for ex in batch:
            p = prompt_ids(tok, ex["message"])
            a = tok(ex["reponse"], add_special_tokens=False)["input_ids"] + [tok.eos_token_id]
            seqs.append((p + a, [-100] * len(p) + a))  # -100 : la question ne compte pas dans la perte
        n = max(len(s) for s, _ in seqs)
        x = torch.tensor([s + [tok.eos_token_id] * (n - len(s)) for s, _ in seqs])
        y = torch.tensor([l + [-100] * (n - len(l)) for _, l in seqs])
        mask = torch.tensor([[1] * len(s) + [0] * (n - len(s)) for s, _ in seqs])
        loss = model(input_ids=x, attention_mask=mask, labels=y).loss
        loss.backward()
        opt.step()
        opt.zero_grad()
        if step % 10 == 0:
            print(f"pas {step:3d}  perte {loss.item():.3f}")

    print("Après entraînement :")
    evaluate(model, tok, test)
    model.save_pretrained(HERE / "adaptateur-lora")
    print("Adaptateur enregistré dans adaptateur-lora/")


if __name__ == "__main__":
    main()
