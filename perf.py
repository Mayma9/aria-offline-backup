import time
import psutil
import os
import numpy as np
from faster_whisper import WhisperModel
from piper import PiperVoice

# Fonction pour connaître la RAM utilisée par le programme (en Mo)
def ram_utilisee():
    processus = psutil.Process(os.getpid())
    memoire_octets = processus.memory_info().rss
    return memoire_octets / (1024 * 1024)   # conversion en mégaoctets

print("RAM au démarrage :", round(ram_utilisee()), "Mo")

# --- Chargement des modèles ---
modele = WhisperModel("modele-whisper")
voix = PiperVoice.load("voix-piper/fr_FR-siwis-medium.onnx")
print("RAM après chargement des modèles :", round(ram_utilisee()), "Mo")

# --- Mesure de la transcription ---
debut = time.time()
segments, info = modele.transcribe("test.m4a", language="fr")
texte = ""
for segment in segments:
    texte = texte + segment.text
temps_transcription = time.time() - debut
print("Temps de transcription :", round(temps_transcription, 2), "s")
print("Texte reconnu :", texte.strip())

# --- Mesure de la synthèse vocale ---
debut = time.time()
morceaux = list(voix.synthesize("Bonjour, ceci est un test de performance."))
temps_synthese = time.time() - debut
print("Temps de synthèse :", round(temps_synthese, 2), "s")

print("RAM à la fin :", round(ram_utilisee()), "Mo")