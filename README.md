# ARIA — Robot d'accueil et sécurité (fonctionnement hors-ligne)

Projet réalisé dans le cadre de la **ROBOTEK Summer Academy** — TEK-UP University.

L'objectif est de rendre le robot d'accueil **ARIA** totalement autonome : il doit
écouter, comprendre et répondre **sans aucune connexion Internet**, en utilisant
uniquement des outils qui fonctionnent en local sur la machine.

**Auteur :** Oumaima Hafiane — 1ère année Cycle Ingénierie en Informatique
**Encadrants :** Yosri Jerbi, Mohamed Amine Mansour

---

## Fonctionnalités actuelles

- **Reconnaissance vocale** locale (Faster-Whisper) : transforme la parole en texte.
- **Synthèse vocale** locale (Piper) : donne une voix au robot.
- **Boucle de conversation** : le robot écoute, transcrit et répond à voix haute.
- **100 % hors-ligne** : après l'installation, aucune connexion Internet n'est nécessaire.

---

## Prérequis

- **Python 3.10 ou plus** installé sur la machine.
- Un **microphone** et des **haut-parleurs** fonctionnels.
- Système testé sur **Windows** (fonctionne aussi sur Linux / Jetson).

---

## 1. Cloner le projet

```bash
git clone -b oumaima-aria-offline https://github.com/ROB0-TEK/msbot-security-academy.git
cd msbot-security-academy
```

> Note : le projet se trouve sur la branche **oumaima-aria-offline**.

---

## 2. Créer l'environnement virtuel et installer les dépendances

Sous **Windows** :

```bash
python -m venv venv
venv\Scripts\activate
pip install faster-whisper piper-tts sounddevice numpy
```

Sous **Linux / Jetson** :

```bash
python3 -m venv venv
source venv/bin/activate
pip install faster-whisper piper-tts sounddevice numpy
```

---

## 3. Télécharger les modèles (obligatoire)

Les modèles ne sont pas inclus dans le dépôt (fichiers trop volumineux).
Il faut les télécharger et les placer dans les bons dossiers.

### a) Modèle de reconnaissance vocale (Faster-Whisper)

1. Créer un dossier nommé `modele-whisper` à la racine du projet.
2. Télécharger les **4 fichiers** depuis cette page :
   https://huggingface.co/Systran/faster-whisper-base/tree/main
   - `config.json`
   - `model.bin`
   - `tokenizer.json`
   - `vocabulary.txt`
3. Placer ces 4 fichiers directement dans le dossier `modele-whisper`.

### b) Voix de synthèse vocale (Piper)

1. Créer un dossier nommé `voix-piper` à la racine du projet.
2. Télécharger les **2 fichiers** depuis cette page :
   https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium
   - `fr_FR-siwis-medium.onnx`
   - `fr_FR-siwis-medium.onnx.json`
3. Placer ces 2 fichiers directement dans le dossier `voix-piper`.

---

## 4. Structure attendue du projet

Après ces étapes, le projet doit ressembler à ceci :

```
msbot-security-academy/
├── aria.py                  <- programme principal
├── ecoute.py                <- test : transcription d'un fichier audio
├── micro.py                 <- test : transcription du micro en direct
├── parle.py                 <- test : synthèse vocale
├── modele-whisper/          <- à télécharger (voir étape 3a)
│   ├── config.json
│   ├── model.bin
│   ├── tokenizer.json
│   └── vocabulary.txt
├── voix-piper/              <- à télécharger (voir étape 3b)
│   ├── fr_FR-siwis-medium.onnx
│   └── fr_FR-siwis-medium.onnx.json
├── README.md
└── .gitignore
```

---

## 5. Lancer ARIA

Avec l'environnement virtuel activé :

```bash
python aria.py
```

**Utilisation :**
- Appuyez sur **Entrée** pour commencer à parler, puis de nouveau sur **Entrée** pour arrêter.
- ARIA transcrit ce que vous avez dit et le répète à voix haute.
- Dites **« au revoir »** pour quitter le programme.

---

## Fichiers de test individuels

Chaque brique peut être testée séparément :

| Fichier | Rôle |
|---|---|
| `ecoute.py` | Transcrit un fichier audio (`test.wav` / `test.m4a`) en texte |
| `micro.py`  | Écoute le micro pendant 5 secondes et transcrit |
| `parle.py`  | Fait dire une phrase à ARIA |
| `aria.py`   | Programme complet : écoute + transcription + réponse en boucle |

---

## Remarque sur le "hors-ligne"

Une connexion Internet est nécessaire **une seule fois**, pour installer les
bibliothèques et télécharger les modèles. Une fois cette étape terminée, le
programme fonctionne **entièrement hors-ligne**, ce qui est l'objectif du projet.