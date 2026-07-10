import sounddevice as sd
import numpy as np
import time
from faster_whisper import WhisperModel
from piper import PiperVoice
from cerveau import repondre, mode_actuel
from base import verifier_code, enregistrer_incident

frequence = 16000

# ---- Écran de démarrage ----
print("=" * 45)
print("                A R I A")
print("     Robot d'accueil et securite")
print("       Fonctionnement HORS-LIGNE")
print("=" * 45)
print()

# ---- Chargement des briques ----
print("Chargement des composants...")
print("   Reconnaissance vocale ...", end=" ", flush=True)
modele = WhisperModel("modele-whisper")
print("OK")
print("   Synthese vocale (FR) ....", end=" ", flush=True)
voix_fr = PiperVoice.load("voix-piper/fr_FR-siwis-medium.onnx")
print("OK")
print("   Synthese vocale (EN) ....", end=" ", flush=True)
voix_en = PiperVoice.load("voix-piper/en_US-lessac-medium.onnx")
print("OK")
print()
print(">>> Mode hors-ligne actif : aucune connexion Internet requise <<<")
print()

# ---- Faire parler ARIA (voix selon la langue) ----
def parler(texte, langue="fr"):
    voix = voix_en if langue == "en" else voix_fr
    for morceau in voix.synthesize(texte):
        donnees = np.frombuffer(morceau.audio_int16_bytes, dtype=np.int16)
        sd.play(donnees, samplerate=morceau.sample_rate)
        sd.wait()

# ---- Écouter jusqu'à la touche Entrée ----
def ecouter():
    input("   [Entree] pour parler, [Entree] a nouveau pour arreter...")
    enregistrement = sd.rec(int(30 * frequence), samplerate=frequence, channels=1, dtype="float32")
    input()
    sd.stop()
    return np.squeeze(enregistrement)

# ---- Accueil selon le mode (jour / sécurité) ----
print("=== ARIA est prete ! Dites 'au revoir' pour quitter. ===\n")

etat_securite = "jour"
nom_visiteur = None

if mode_actuel() == "securite":
    etat_securite = "sans_nom"
    print(">>> MODE SECURITE : hors heures d'ouverture <<<")
    parler("Bonsoir. Nous sommes en dehors des heures d'ouverture. Veuillez d'abord me donner votre nom.")
else:
    parler("Bonjour et bienvenue. Comment puis-je vous aider ?")

# ---- Boucle principale ----
while True:
    print("🎤  J'ecoute...")
    audio = ecouter()

    print("💭  Je reflechis...")
    debut = time.time()
    segments, info = modele.transcribe(audio,
        initial_prompt="Conversation at TEK-UP University in Tunisia. Frequent words: TEK-UP, GLSI, SSIR, SDIA, DMWM, PFE.")
    texte = ""
    for segment in segments:
        texte = texte + segment.text
    texte = texte.strip()
    duree_calcul = time.time() - debut

    # Langue détectée : français ou anglais.
    # Garde-fou : toute autre langue (ex. arabe, peu fiable) bascule sur le français.
    langue = info.language if info.language in ("fr", "en") else "fr"

    # Gestion des ratés : rien entendu ou phrase trop courte
    if len(texte) < 2:
        print("   (rien entendu de clair)")
        parler("Je n'ai pas bien entendu, pouvez-vous repeter ?", langue)
        continue

    print("🌍  Langue detectee :", langue)
    print("👤  Vous avez dit :", texte, "   (transcrit en", round(duree_calcul, 1), "s)")

    # Condition de sortie (fr + en)
    if "au revoir" in texte.lower() or "goodbye" in texte.lower() or "bye" in texte.lower():
        parler("Au revoir et a bientot !" if langue == "fr" else "Goodbye, see you soon!", langue)
        print("\n=== ARIA s'arrete. ===")
        break

    # --- Protocole de sécurité (conforme au robot officiel) ---
    if etat_securite == "sans_nom":
        # Extraire juste le nom (retirer les formules de politesse courantes)
        nom_brut = texte.strip().rstrip(".")
        for prefixe in ["je m'appelle ", "je m appelle ", "mon nom est ", "bonjour ", "bonsoir ", "je suis "]:
            if prefixe in nom_brut.lower():
                nom_brut = nom_brut.lower().split(prefixe)[-1]
        nom_visiteur = nom_brut.strip().capitalize()

        print("👤  Nom declare :", nom_visiteur)
        print("⌨️   Le code doit etre TAPE au clavier (jamais dit a voix haute).")
        parler("Merci " + nom_visiteur + ". Veuillez maintenant taper votre code d'autorisation.")
        code_tape = input("   Code d'autorisation : ").strip()
        nom_autorise = verifier_code(code_tape)
        if nom_autorise is not None:
            etat_securite = "identifie_limite"
            print("🔓  Code valide. Interaction limitee autorisee.")
            parler("Code accepté. Comment puis-je vous aider ? L'interaction reste limitée en dehors des heures d'ouverture.")
        else:
            etat_securite = "sans_nom"
            enregistrer_incident(nom_visiteur, code_tape)
            print("🔒  Code refuse. Incident enregistre dans la base.")
            parler("Ce code n'est pas valide. Veuillez revenir pendant les heures d'ouverture, de 8 heures à 17 heures.")
        continue

    # --- Choix du mode de réponse selon l'état ---
    print("💭  Je genere une reponse...")
    if etat_securite == "jour":
        reponse = repondre(texte, mode="accueil", langue=langue)
    elif etat_securite == "identifie_limite":
        reponse = repondre(texte, mode="limite", langue=langue)
    else:
        reponse = repondre(texte, mode="securite", langue=langue)

    print("🤖  ARIA :", reponse)
    print("🔊  Je reponds...")
    parler(reponse, langue=langue)