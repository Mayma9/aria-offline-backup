# ARIA — Robot d'accueil et sécurité (fonctionnement hors-ligne)

Projet réalisé dans le cadre de la **ROBOTEK Summer Academy** — TEK-UP University.

L'objectif est de rendre le robot d'accueil **ARIA** totalement autonome : il écoute,
comprend, répond et mémorise **sans aucune connexion Internet**, en utilisant
uniquement des outils qui fonctionnent en local sur la machine.

**Auteur :** Oumaima Hafiane — 1ère année Cycle Ingénierie en Informatique
**Encadrants :** Yosri Jerbi, Mohamed Amine Mansour

---

## Fonctionnalités actuelles

- **Reconnaissance vocale** locale (Faster-Whisper) : transforme la parole en texte.
- **Traitement IA** local (Ollama + Llama 3) : comprend la question et génère une vraie réponse.
- **Base de connaissances** locale (SQLite) : informations réelles de l'université
  (bureaux, contacts, horaires, formations). Le robot ne répond qu'avec ces informations
  et n'invente rien quand l'information manque.
- **Synthèse vocale** locale (Piper) : donne une voix au robot.
- **Mémoire des visites** : chaque conversation est enregistrée dans la base de données
  (schéma officiel du robot : tables visitors, conversations, visits, auth_codes,
  pending_knowledge).
- **Tests unitaires** (pytest) couvrant la couche base de données.
- **100 % hors-ligne** : après l'installation, aucune connexion Internet n'est nécessaire.

---

## Prérequis

- **Python 3.10 ou plus** installé sur la machine.
- **Ollama** installé (https://ollama.com) avec le modèle Llama 3 :
  `ollama pull llama3:8b`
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
pip install faster-whisper piper-tts sounddevice numpy ollama pytest
```

Sous **Linux / Jetson** :

```bash
python3 -m venv venv
source venv/bin/activate
pip install faster-whisper piper-tts sounddevice numpy ollama pytest
```

---

## 3. Télécharger les modèles (obligatoire)

Les modèles ne sont pas inclus dans le dépôt (fichiers trop volumineux).

### a) Modèle de reconnaissance vocale (Faster-Whisper)

1. Créer un dossier nommé `modele-whisper` à la racine du projet.
2. Télécharger les **4 fichiers** depuis :
   https://huggingface.co/Systran/faster-whisper-base/tree/main
   - `config.json`, `model.bin`, `tokenizer.json`, `vocabulary.txt`
3. Les placer dans le dossier `modele-whisper`.

### b) Voix de synthèse vocale (Piper)

1. Créer un dossier nommé `voix-piper` à la racine du projet.
2. Télécharger les **2 fichiers** depuis :
   https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium
   - `fr_FR-siwis-medium.onnx` et `fr_FR-siwis-medium.onnx.json`
3. Les placer dans le dossier `voix-piper`.

### c) Modèle d'IA (Ollama)

```bash
ollama pull llama3:8b
```

---

## 4. Initialiser la base de données (obligatoire)

Avant le premier lancement, créer la base de données locale avec les
informations de l'université :

```bash
python base.py
```

Un fichier `aria.db` est créé (il n'est pas versionné : chaque installation
génère le sien).

---

## 5. Lancer ARIA

```bash
python aria.py
```

**Utilisation :**
- Appuyez sur **Entrée** pour parler, puis de nouveau sur **Entrée** pour arrêter.
- ARIA transcrit la question, génère une réponse avec ses connaissances de
  l'université, et répond à voix haute.
- Dites **« au revoir »** pour quitter.

---

## Lancer les tests unitaires

```bash
pytest test_base.py -v
```

---

## Structure du projet

| Fichier | Rôle |
|---|---|
| `aria.py` | Programme principal : boucle complète écoute → IA → voix |
| `cerveau.py` | Traitement IA (Ollama) + connaissances issues de la base |
| `base.py` | Base de données SQLite (schéma officiel + savoir de l'université) |
| `test_base.py` | Tests unitaires de la couche base de données |
| `ecoute.py`, `micro.py`, `parle.py` | Tests individuels des briques |
| `perf.py` | Mesure des performances (temps, RAM) |

---

## Remarque sur le "hors-ligne"

Une connexion Internet est nécessaire **une seule fois**, pour installer les
bibliothèques et télécharger les modèles. Une fois cette étape terminée, le
programme fonctionne **entièrement hors-ligne**.