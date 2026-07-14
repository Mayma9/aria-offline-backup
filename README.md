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


## Remarque sur le "hors-ligne"

Internet n'est nécessaire **qu'une seule fois**, pour installer les outils et
télécharger les modèles. Ensuite, ARIA fonctionne **entièrement hors-ligne**.