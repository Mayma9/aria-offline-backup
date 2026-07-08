import sounddevice as sd
import numpy as np
import time
from faster_whisper import WhisperModel
from piper import PiperVoice
from cerveau import repondre, mode_actuel
from base import verifier_code

frequence = 16000

# ---- Écran de démarrage ----
print("=" * 45)
print("                A R I A")
print("     Robot d'accueil et securite")
print("       Fonctionnement HORS-LIGNE")
print("=" * 45)
print()

# ---- Chargement des briques, avec confirmation ----
print("Chargement des composants...")
print("   Reconnaissance vocale ...", end=" ", flush=True)
modele = WhisperModel("modele-whisper")
print("OK")
print("   Synthese vocale .........", end=" ", flush=True)
voix = PiperVoice.load("voix-piper/fr_FR-siwis-medium.onnx")
print("OK")
print()
print(">>> Mode hors-ligne actif : aucune connexion Internet requise <<<")
print()

# ---- Fonction pour faire parler ARIA ----
def parler(texte):
    for morceau in voix.synthesize(texte):
        donnees = np.frombuffer(morceau.audio_int16_bytes, dtype=np.int16)
        sd.play(donnees, samplerate=morceau.sample_rate)
        sd.wait()

# ---- Fonction pour écouter jusqu'à la touche Entrée ----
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
    segments, info = modele.transcribe(audio, language="fr",
        initial_prompt="Conversation à TEK-UP University en Tunisie. Mots fréquents : TEK-UP, GLSI, SSIR, SDIA, DMWM, PFE.")
    texte = ""
    for segment in segments:
        texte = texte + segment.text
    texte = texte.strip()
    duree_calcul = time.time() - debut

    # Gestion des ratés : rien entendu ou phrase trop courte
    if len(texte) < 2:
        print("   (rien entendu de clair)")
        parler("Je n'ai pas bien entendu, pouvez-vous repeter ?")
        continue

    print("👤  Vous avez dit :", texte, "   (transcrit en", round(duree_calcul, 1), "s)")

    # Condition de sortie
    if "au revoir" in texte.lower():
        parler("Au revoir et a bientot !")
        print("\n=== ARIA s'arrete. ===")
        break

    # --- Protocole de sécurité (conforme au robot officiel) ---
    if etat_securite == "sans_nom":
        # Ce que dit la personne est traité comme son nom
        nom_visiteur = texte.strip().rstrip(".")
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
            print("🔒  Code refuse. Incident trace.")
            parler("Ce code n'est pas valide. Veuillez revenir pendant les heures d'ouverture, de 8 heures à 17 heures.")
        continue

    # --- Choix du mode de réponse selon l'état ---
    print("💭  Je genere une reponse...")
    if etat_securite == "jour":
        reponse = repondre(texte, mode="accueil")
    elif etat_securite == "identifie_limite":
        reponse = repondre(texte, mode="limite")
    else:
        reponse = repondre(texte, mode="securite")
    print("🤖  ARIA :", reponse)
    print("🔊  Je reponds...")
    parler(reponse)