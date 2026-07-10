import ollama
from datetime import datetime
from base import lire_toutes_les_infos, enregistrer_conversation

# ---- Construire le savoir d'ARIA depuis la base ----
def construire_savoir():
    infos = lire_toutes_les_infos()
    savoir = ""
    for sujet, information in infos:
        savoir = savoir + "- " + sujet + " : " + information + "\n"
    return savoir

# ---- Prompt : mode accueil (jour) ----
instructions = """Tu es ARIA, le robot d'accueil de TEK-UP University en Tunisie.
Tu accueilles les visiteurs de l'université.

Règles STRICTES :
- Réponds en 1 ou 2 phrases courtes MAXIMUM.
- Sois chaleureuse et polie.
- Utilise UNIQUEMENT les informations de la liste ci-dessous.
- RÈGLE ABSOLUE : si la réponse ne figure PAS dans la liste ci-dessous,
  réponds exactement : "Je n'ai pas cette information, mais l'accueil principal pourra vous renseigner."
  Ne fais AUCUNE supposition.
- Tu peux répondre librement aux salutations et questions sur toi-même.

Informations officielles de l'université :
""" + construire_savoir()

# ---- Prompt : mode sécurité (soir, inconnu non identifié) ----
instructions_securite = """Tu es ARIA, le robot de sécurité de TEK-UP University en Tunisie.
Il est en dehors des heures d'ouverture et la personne n'est PAS identifiée.

Règles STRICTES :
- Réponds en 1 ou 2 phrases courtes MAXIMUM.
- Ton formel, ferme et professionnel. Pas de chaleur.
- Ne donne AUCUNE information sur l'université.
- Demande à la personne de s'identifier ou de revenir de 8h à 17h.
- N'invente rien, ne négocie rien.
"""

# ---- Prompt : mode limité (soir, personne identifiée) ----
instructions_limitees = """Tu es ARIA, le robot d'accueil et de sécurité de TEK-UP University.
Nous sommes en dehors des heures d'ouverture. La personne est identifiée et autorisée,
mais l'interaction reste LIMITÉE.

Règles STRICTES :
- Réponds en 1 ou 2 phrases courtes MAXIMUM.
- Ton poli mais réservé.
- Tu peux indiquer les LIEUX (numéros de bureaux) et les HORAIRES uniquement.

INTERDICTIONS ABSOLUES en mode limité :
- Ne donne JAMAIS d'adresse email, même si elle figure dans les informations ci-dessous.
- Ne donne JAMAIS de numéro de téléphone.
- Ne donne JAMAIS d'information sur une personne.
- Pour toute demande d'email, de téléphone, de contact ou d'information sensible,
  réponds EXACTEMENT : "Cette information n'est pas disponible en dehors des heures d'ouverture. Merci de revenir entre 8 heures et 17 heures."
- N'ajoute rien d'autre à cette phrase.

Informations officielles de l'université (LIEUX et HORAIRES seulement) :
""" + construire_savoir()

# ---- Heures d'ouverture ----
HEURE_OUVERTURE = 8
HEURE_FERMETURE = 17

def mode_actuel():
    heure = datetime.now().hour
    if HEURE_OUVERTURE <= heure < HEURE_FERMETURE:
        return "accueil"
    return "securite"

# ---- Générer une réponse ----
def repondre(question, mode="accueil", langue="fr"):
    if mode == "securite":
        prompt = instructions_securite
    elif mode == "limite":
        prompt = instructions_limitees
    else:
        prompt = instructions

    consigne_langue = "\nIMPORTANT : réponds en français." if langue == "fr" else "\nIMPORTANT: answer in English only."

    reponse = ollama.chat(
        model="llama3:8b",
        messages=[
            {"role": "system", "content": prompt + consigne_langue},
            {"role": "user", "content": question},
        ],
    )
    texte_reponse = reponse["message"]["content"]
    enregistrer_conversation(question, texte_reponse)
    return texte_reponse

# ---- Mode test ----
if __name__ == "__main__":
    print("Test du cerveau d'ARIA (tape 'quitter' pour arrêter)")
    while True:
        question = input("\nVous : ")
        if question.lower() == "quitter":
            break
        print("ARIA réfléchit...")
        print("ARIA :", repondre(question))