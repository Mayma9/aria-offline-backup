# ARIA — Robot d'accueil et sécurité (fonctionnement hors-ligne)

Projet réalisé dans le cadre de la **ROBOTEK Summer Academy** — TEK-UP University.

L'objectif est de rendre le robot **ARIA** totalement autonome : il écoute, comprend,
répond, mémorise et sécurise l'accès **sans aucune connexion Internet**, en utilisant
uniquement des outils qui fonctionnent en local.

**Auteur :** Oumaima Hafiane — 1ère année Cycle Ingénierie en Informatique
**Encadrants :** Yosri Jerbi, Mohamed Amine Mansour

---

## Fonctionnalités

- **Reconnaissance vocale** locale (Faster-Whisper) : parole → texte.
- **Traitement IA** local (Ollama + Llama 3) : compréhension et génération de réponses.
- **Base de connaissances** locale (SQLite) : informations réelles de l'université ;
  le robot n'invente rien quand l'information manque.
- **Synthèse vocale** locale (Piper).
- **Mémoire** : chaque conversation est enregistrée (schéma officiel du robot).
- **Dimension sécurité** : hors des heures d'ouverture, le robot demande le nom
  puis un code d'autorisation (tapé au clavier), et passe en interaction limitée.
  Les tentatives d'accès refusées sont journalisées.
- **Validation des connaissances** : les nouvelles informations sont mises en attente
  et validées par un développeur avant d'entrer dans le savoir (anti-empoisonnement).
- **Multilingue** : détection automatique de la langue, réponse en français ou en anglais.
- **Tests unitaires** (pytest) couvrant la base de données et la sécurité.
- **100 % hors-ligne** après l'installation.

---

## Prérequis

- **Python 3.10 ou plus**.
- **Ollama** (voir installation détaillée ci-dessous).
- Un **microphone** et des **haut-parleurs**.
- Testé sur **Windows** (fonctionne aussi sur Linux / Jetson).

---

## 1. Cloner le projet

```bash
git clone -b oumaima-aria-offline https://github.com/ROB0-TEK/msbot-security-academy.git
cd msbot-security-academy
```

---

## 2. Installer Ollama et le modèle d'IA

Ollama est le moteur qui fait tourner le modèle d'IA en local.

**a) Installer Ollama**
- Windows / macOS : télécharger l'installateur depuis https://ollama.com/download
  et l'exécuter. Ollama démarre ensuite automatiquement en arrière-plan.
- Linux :
```bash
  curl -fsSL https://ollama.com/install.sh | sh
```

**b) Vérifier l'installation**
```bash
ollama --version
```

**c) Télécharger le modèle Llama 3 (≈ 4,7 Go)**
```bash
ollama pull llama3:8b
```

**d) Vérifier que le modèle est disponible**
```bash
ollama list
```
Le modèle `llama3:8b` doit apparaître dans la liste.

> Remarque : Ollama doit être lancé (en arrière-plan) quand on exécute ARIA.
> Sur Windows/macOS, il démarre tout seul après l'installation.

---

## 3. Créer l'environnement virtuel et installer les dépendances

Sous **Windows** :
```bash
python -m venv venv
venv\Scripts\activate
pip install faster-whisper piper-tts sounddevice numpy ollama pytest
```

Sous **Linux / Jetson** :
```bash
python3 -m venv venv
source venv/bin/activate
pip install faster-whisper piper-tts sounddevice numpy ollama pytest
```

---

## 4. Télécharger les modèles vocaux

### a) Reconnaissance vocale (Faster-Whisper)
1. Créer un dossier `modele-whisper` à la racine.
2. Télécharger les 4 fichiers depuis
   https://huggingface.co/Systran/faster-whisper-base/tree/main
   (`config.json`, `model.bin`, `tokenizer.json`, `vocabulary.txt`)
3. Les placer dans `modele-whisper`.

### b) Voix françaises et anglaises (Piper)
1. Créer un dossier `voix-piper` à la racine.
2. Voix française — depuis
   https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium
   (`fr_FR-siwis-medium.onnx` et `fr_FR-siwis-medium.onnx.json`)
3. Voix anglaise — depuis
   https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium
   (`en_US-lessac-medium.onnx` et `en_US-lessac-medium.onnx.json`)
4. Placer les 4 fichiers dans `voix-piper`.

---

## 5. Initialiser la base de données

```bash
python base.py
```
Crée le fichier `aria.db` avec les tables officielles et les informations de l'université.

---

## 6. Lancer ARIA

```bash
python aria.py
```

**Utilisation :**
- Appuyez sur **Entrée** pour parler, puis de nouveau sur **Entrée** pour arrêter.
- ARIA détecte la langue, répond avec ses connaissances, et parle.
- Dites **« au revoir »** (ou *« goodbye »*) pour quitter.

**Mode sécurité (hors 8h-17h) :** ARIA demande d'abord votre nom, puis un
code d'autorisation à taper au clavier, avant une interaction limitée.

---

## Lancer les tests unitaires

```bash
pytest test_base.py -v
```

---

## Outils d'administration

- `valider.py` : réviser et valider les connaissances en attente.
- `voir_incidents.py` : consulter le journal des incidents de sécurité.

---

## Structure du projet

| Fichier | Rôle |
|---|---|
| `aria.py` | Programme principal (écoute → IA → voix, avec sécurité et multilingue) |
| `cerveau.py` | IA (Ollama), prompts, modes de sécurité, connaissances |
| `base.py` | Base de données SQLite (schéma officiel + savoir + sécurité) |
| `test_base.py` | Tests unitaires (base de données et sécurité) |
| `valider.py`, `voir_incidents.py` | Outils d'administration |
| `perf.py` | Mesure des performances |

---

## Limites connues

- La détection automatique de langue peut occasionnellement se tromper sur des
  phrases très courtes.
- Le dialecte tunisien (derja) n'est pas pris en charge par les modèles actuels ;
  le français et l'anglais sont pleinement supportés (arabe standard possible en extension).

---

Step 0 — Prerequisites (10 min)

sudo nvpmodel -m 0 && sudo jetson_clocks   # max power mode — MLC quantization is heavy
df -h /                                     # need ~15 GB free (container ~10 GB + model)
free -h                                     # check swap
If swap is under 8 GB, add some — the one-time model quantization step is memory-hungry:


sudo fallocate -l 8G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
Step 1 — Install jetson-containers (one-time, online)
This is NVIDIA's tool that gives you the prebuilt NanoLLM image matched to your JetPack 6 (tag r36.x), so nothing gets compiled by hand:


git clone https://github.com/dusty-nv/jetson-containers
bash jetson-containers/install.sh
Everything it downloads (containers, models) lands under ~/jetson-containers/data, which is mounted as /data inside containers — that's your persistence across container restarts, and the key to offline operation later.

Step 2 — Hugging Face access (one-time, online)
Unlike Ollama, NanoLLM pulls models from Hugging Face, and Meta's Llama models are gated. Create a free account at huggingface.co, accept the license on the meta-llama/Llama-3.2-3B-Instruct page, create an access token, then:


export HUGGINGFACE_TOKEN=hf_xxxxxxxx
(If you want to skip the gating, unsloth/Llama-3.2-3B-Instruct is an ungated mirror of the same weights.)

Step 3 — First model load and quantization (one-time, online, ~20–40 min)

jetson-containers run --env HUGGINGFACE_TOKEN=$HUGGINGFACE_TOKEN \
  $(autotag nano_llm) \
  python3 -m nano_llm.chat --api=mlc --model meta-llama/Llama-3.2-3B-Instruct
First run: downloads the weights (~6 GB), then MLC compiles and quantizes the model to q4f16_ft (~2 GB) optimized for your exact GPU. This is slow once, then cached in /data/models/mlc forever. When the interactive chat prompt appears, test French immediately: ask it something in French and check the reply quality. This is your go/no-go gate before investing further.

This is the offline pivot point. After this step, the container image, weights, and compiled engine are all on disk. Everything below works with networking disabled.

Step 4 — The bridge server
Create ~/jetson-containers/data/serveur_cerveau.py. I've written it with only Python stdlib + NanoLLM (no Flask, nothing to pip-install) so the container needs zero additional downloads — consistent with your offline requirement:


# serveur_cerveau.py — pont entre cerveau.py et NanoLLM
# Tourne DANS le conteneur. Le modèle est chargé UNE fois au démarrage.
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from nano_llm import NanoLLM, ChatHistory

print("Chargement du modèle (une seule fois)...")
modele = NanoLLM.from_pretrained(
    "meta-llama/Llama-3.2-3B-Instruct",
    api="mlc",
    quantization="q4f16_ft",
)
print("Modèle prêt.")

class Requete(BaseHTTPRequestHandler):
    def do_POST(self):
        longueur = int(self.headers["Content-Length"])
        donnees = json.loads(self.rfile.read(longueur))

        # Un historique NEUF par requête : chaque question est indépendante,
        # exactement comme l'ancien appel ollama.chat()
        historique = ChatHistory(modele, system_prompt=donnees["system"])
        historique.append(role="user", msg=donnees["question"])
        embedding, position = historique.embed_chat()

        reponse = modele.generate(
            embedding,
            streaming=False,
            kv_cache=historique.kv_cache,
            stop_tokens=historique.template.stop,
            max_new_tokens=200,
        )

        corps = json.dumps({"reponse": str(reponse)}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(corps)

HTTPServer(("0.0.0.0", 5000), Requete).serve_forever()
One honest caveat: NanoLLM's docs are frozen at version 24.7, and the exact generate() signature can differ slightly between container tags. If it errors, run python3 -c "help(nano_llm.NanoLLM.generate)" inside the container and adjust — the pattern above follows the official docs example.

Launch it:


jetson-containers run -p 5000:5000 $(autotag nano_llm) python3 /data/serveur_cerveau.py
Step 5 — Modify cerveau.py
Only the middle of repondre() changes. Steps 1, 2, and 4 of your function (choosing the personality, the language instruction, saving to the database) stay identical:


import requests   # remplace: import ollama

def repondre(question, mode="accueil", langue="fr"):
    # 1. Choisir la personnalité selon le mode  (INCHANGÉ)
    if mode == "securite":   prompt = instructions_securite
    elif mode == "limite":   prompt = instructions_limitees
    else:                    prompt = instructions

    # 2. Consigne de langue au début  (INCHANGÉ)
    if langue == "en":
        consigne_langue = "You MUST answer ONLY in English. Never answer in French. "
    else:
        consigne_langue = "Tu DOIS répondre UNIQUEMENT en français. "

    # 3. Envoyer au serveur NanoLLM local (remplace ollama.chat)
    r = requests.post("http://localhost:5000/repondre",
                      json={"system": consigne_langue + "\n\n" + prompt,
                            "question": question},
                      timeout=60)
    texte_reponse = r.json()["reponse"]

    # 4. Mémoriser dans la base  (INCHANGÉ)
    enregistrer_conversation(question, texte_reponse)
    return texte_reponse
pip install requests on the host if it's not there (do it while still online). Then run pytest -v — all 20 tests should still pass, since none of them call the model.

Step 6 — Verify, offline
Start the container server, wait for "Modèle prêt".
Run python aria.py and test all three modes (day, evening-unknown, evening-identified) in both languages, plus a wrong-code incident.
Then disable Wi-Fi at the OS level and repeat. This is the proof your project needs. Watch jtop during a response — GPU should spike.
Step 7 — Autostart on boot
So the robot doesn't need a human to start the LLM server:


docker run -d --name aria_llm --restart unless-stopped --runtime nvidia \
  -v ~/jetson-containers/data:/data -p 5000:5000 \
  dustynv/nano_llm:r36.2.0 python3 /data/serveur_cerveau.py
(Check your exact tag with docker images | grep nano_llm.) Note the server takes ~1–2 min to load the model after boot; if aria.py starts faster, add a small retry loop around the first requests.post.

Two warnings before you start
Keep Ollama installed until step 6 passes. If NanoLLM fights you (frozen docs, container quirks), your fallback of llama3.2:3b on Ollama is a 5-minute revert — don't burn your demo timeline on runtime debugging.
Steps 1–3 need internet, so do them somewhere with good connectivity — the downloads total roughly 15 GB.

## Remarque sur le "hors-ligne"

Internet n'est nécessaire **qu'une seule fois**, pour installer les outils et
télécharger les modèles. Ensuite, ARIA fonctionne **entièrement hors-ligne**.