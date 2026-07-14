# ARIA on Jetson (JetPack 6) — NanoLLM Setup & Test Guide

Guide to run ARIA's AI brain on the **NVIDIA Jetson (JetPack 6)** using **NanoLLM**
instead of Ollama. The Jetson has limited resources for large models (Llama 3 8B),
so we switch to NanoLLM with a **small model**.

Based on the official docs: https://dusty-nv.github.io/NanoLLM/install.html

> **This robot runs JetPack 6** -> the NanoLLM container is the `r36.2.0` series.

> **Key fact:** NanoLLM runs inside a **Docker container** (via jetson-containers),
> not as a simple `pip` package like Ollama. This changes how ARIA connects to it —
> see "Integration strategy" (Step 5).

---

## Strategy (read first — saves time)

Do it in this order, simplest first. Do **not** modify `cerveau.py` yet.

1. Get NanoLLM running **alone** and find a small model that fits the Jetson.
2. Measure resources / speed with that model.
3. Only then decide how to connect ARIA to NanoLLM (integration).

> Note (JetPack 6): the old name `local_llm` was renamed to `nano_llm`. If any tutorial
> or error mentions `local_llm` (e.g. "ModuleNotFoundError: local_llm"), it is outdated —
> use `nano_llm` everywhere.

---

## Step 1 — Install jetson-containers (one time)

```bash
git clone https://github.com/dusty-nv/jetson-containers
bash jetson-containers/install.sh
```

---

## Step 2 — Run NanoLLM + test a SMALL model (one command)

Start here. This launches the container (JetPack 6 image) AND opens a chat with a small
model, in one go. First run downloads a large image — be patient.

```bash
jetson-containers run $(autotag nano_llm) \
  python3 -m nano_llm.chat --api=mlc \
    --model microsoft/phi-2 \
    --quantization q4f16_ft \
    --max-new-tokens 128
```

> To pin the stable JetPack 6 version instead of the latest, replace
> `$(autotag nano_llm)` with `dustynv/nano_llm:24.5-r36.2.0`.

Once in the chat, type a question and check:
- [ ] The model loads **without running out of memory**.
- [ ] It answers in a **reasonable time**.
- [ ] It **follows an instruction** (ask: "answer in one short sentence").

### Small model candidates (try in this order if one is too heavy/slow)
- `microsoft/phi-2`  (~2.7B) — good balance, try first
- `google/gemma-2b-it`  (~2B, instruction-tuned — good for a chatbot)
- `princeton-nlp/Sheared-LLaMA-1.3B`  (very small — fallback if memory is tight)

> `--quantization q4f16_ft` compresses the model to use less memory (important on Jetson).
> `--max-new-tokens 128` keeps answers short (matches ARIA's 1-2 sentence style).
> Some models need a Hugging Face token: add `--env HUGGINGFACE_TOKEN=hf_xxx`
> to the `jetson-containers run` line.

**Write the model that works best here:** `________________`

---

## Step 3 — Measure resources (for the report)

Open a **second terminal** on the Jetson (leave the chat running) and run:

```bash
tegrastats
```

It shows live RAM and GPU usage. Note the values:

| Indicator | Value |
|---|---|
| Model used | ____________ |
| RAM used | ____________ |
| Response time (short answer) | ____________ |

This table is the evidence that justified moving from Ollama to NanoLLM.

---

## Step 4 — Inspect the NanoLLM API (to adapt the code correctly)

Inside the container, check the exact API of your installed version:

```bash
python3 -c "import nano_llm; help(nano_llm.NanoLLM)"
```

Copy the signature of `from_pretrained` and `generate` — they tell you the exact
arguments to use in `cerveau.py` (Step 6).

---

## Step 5 — Integration strategy (decide, then implement)

NanoLLM lives in a container; ARIA's audio (sounddevice, Whisper, Piper) lives in your
Python environment. Two ways to connect them — pick one:

### Option A — Run ARIA inside the NanoLLM container (all-in-one)
Add ARIA's dependencies (faster-whisper, piper-tts, sounddevice, numpy) on top of the
NanoLLM container, and run `aria.py` inside it. Then `cerveau.py` can `import nano_llm`
directly.
- (+) Simple communication (same process, direct `import nano_llm`).
- (-) Must install audio deps in the container and give it access to the USB mic /
  sound card (`--device` flags when starting the container).

### Option B — Run NanoLLM as a local server, ARIA calls it
NanoLLM can run as a server (see the NanoLLM "Webserver" docs). ARIA stays in its normal
environment and sends requests to the NanoLLM server on localhost.
- (+) Keeps ARIA's audio environment untouched.
- (-) Requires setting up and calling the NanoLLM API over the network.

> Try **Option A first** if audio can work in the container, otherwise **Option B**.

---

## Step 6 — Adapt `cerveau.py` (only after Step 5 is decided)

**Only the model loading + the `repondre()` generation call change.** The three prompts,
`mode_actuel()`, `construire_savoir()`, the language logic, and the memory call all stay
the same.

General shape (for Option A — running inside the container; adjust exact args to the
API you saw in Step 4):

```python
from nano_llm import NanoLLM   # available inside the NanoLLM container

# Load the model ONCE at import (like Whisper/Piper are loaded once)
model = NanoLLM.from_pretrained(
    "MODEL_THAT_WORKED",          # the model from Step 2
    api="mlc",
    quantization="q4f16_ft",
)

def repondre(question, mode="accueil", langue="fr"):
    # --- unchanged: pick prompt for the mode ---
    if mode == "securite":
        prompt = instructions_securite
    elif mode == "limite":
        prompt = instructions_limitees
    else:
        prompt = instructions

    # --- unchanged: language instruction ---
    if langue == "en":
        consigne_langue = "You MUST answer ONLY in English. Never answer in French. "
    else:
        consigne_langue = "Tu DOIS repondre UNIQUEMENT en francais. "

    # --- CHANGED: build the full prompt text and generate ---
    texte_complet = (consigne_langue + "\n\n" + prompt +
                     "\n\nVisiteur : " + question + "\nARIA :")

    reponse = model.generate(
        texte_complet,
        max_new_tokens=128,
        # other params as documented (temperature, etc.)
    )
    texte_reponse = str(reponse).strip()

    # --- unchanged: memory ---
    enregistrer_conversation(question, texte_reponse)
    return texte_reponse
```

> The exact NanoLLM Python API can vary by version — that's why Step 4 matters.
> The **structure** is the goal: load once, feed system+question, get a short reply,
> keep everything else identical.

---

## Step 7 — Test the brain, then the full robot

```bash
# 1) brain alone (no audio) — in the right environment/container
python3 cerveau.py
#    check: answers, short, correct language (FR/EN), no invention

# 2) full pipeline
python3 aria.py
#    check: welcome FR/EN, anti-invention, security protocol, refused code
```

---

## Keep the Ollama version too

The Ollama version works on PC for development. Keep it in Git history (or commented)
so ARIA can run on **either**: Ollama on PC, NanoLLM on the Jetson robot.

---

## If stuck — official resources

- NanoLLM install: https://dusty-nv.github.io/NanoLLM/install.html
- NanoLLM models: https://dusty-nv.github.io/NanoLLM/models.html
- NanoLLM chat API: https://dusty-nv.github.io/NanoLLM/chat.html
- Jetson AI Lab tutorials: https://www.jetson-ai-lab.com
- NVIDIA Jetson forums: https://forums.developer.nvidia.com

---

## Summary checklist

- [ ] Install jetson-containers (Step 1)
- [ ] Run NanoLLM container + test a small model (Step 2)
- [ ] Measure RAM / speed with tegrastats (Step 3)
- [ ] Inspect the NanoLLM API (Step 4)
- [ ] Decide integration: inside container (A) or server (B) (Step 5)
- [ ] Adapt only `cerveau.py` (Step 6)
- [ ] Test brain alone, then full robot (Step 7)
