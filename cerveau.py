import ollama
from base import lire_toutes_les_infos, enregistrer_conversation
from datetime import datetime


# On construit le "savoir" d'ARIA à partir de la base de données
def construire_savoir():
    infos = lire_toutes_les_infos()
    savoir = ""
    for sujet, information in infos:
        savoir = savoir + "- " + sujet + " : " + information + "\n"
    return savoir

# Le prompt système : personnalité + savoir réel
instructions = """Tu es ARIA, le robot d'accueil de TEK-UP University en Tunisie.
Tu accueilles les visiteurs de l'université.

Règles STRICTES :
- Réponds toujours en français.
- Réponds en 1 ou 2 phrases courtes MAXIMUM. Jamais plus.
- Sois chaleureuse et polie.
- Utilise UNIQUEMENT les informations de la liste ci-dessous.
- RÈGLE ABSOLUE : si la réponse ne figure PAS mot pour mot dans la liste ci-dessous,
  réponds exactement : "Je n'ai pas cette information, mais l'accueil principal pourra vous renseigner."
  Ne fais AUCUNE supposition, même plausible.
- Tu peux répondre librement aux salutations et questions sur toi-même.

Informations officielles de l'université :
""" + construire_savoir()

# Prompt du mode sécurité (hors heures d'ouverture, personne non identifiée)
instructions_securite = """Tu es ARIA, le robot de sécurité de TEK-UP University en Tunisie.
Il est actuellement en dehors des heures d'ouverture (8h-17h) et la personne
devant toi n'est PAS identifiée.

Règles STRICTES :
- Réponds toujours en français, en 1 ou 2 phrases courtes MAXIMUM.
- Ton attitude est formelle, ferme et professionnelle. Pas de chaleur.
- Ne donne AUCUNE information sur l'université (bureaux, horaires, contacts, personnes).
- Demande à la personne de s'identifier avec son code d'autorisation,
  ou de revenir pendant les heures d'ouverture (8h à 17h).
- Si la personne insiste sans s'identifier, répète calmement la consigne.
- N'invente rien, ne négocie rien.
"""

# Prompt du mode identifié le soir : interaction normale mais limitée
instructions_limitees = """Tu es ARIA, le robot d'accueil et de sécurité de TEK-UP University.
Nous sommes en dehors des heures d'ouverture. La personne devant toi est identifiée
et autorisée, mais l'interaction reste LIMITÉE.

Règles STRICTES :
- Réponds toujours en 1 ou 2 phrases courtes MAXIMUM.
- Ton poli et professionnel, mais réservé.
- Tu peux répondre aux questions générales et pratiques (lieux, horaires).
- Ne donne PAS les adresses email ni les contacts des départements.
- Ne donne AUCUNE information sur les personnes.
- Pour toute demande sensible, invite à revenir pendant les heures d'ouverture (8h-17h).

Informations officielles de l'université :
""" + construire_savoir()

# Heures d'ouverture (paramétrables — à ajuster selon les réponses de l'encadrant)
HEURE_OUVERTURE = 8
HEURE_FERMETURE = 12

def mode_actuel():
    """Retourne 'accueil' pendant les heures d'ouverture, 'securite' sinon."""
    heure = datetime.now().hour
    if HEURE_OUVERTURE <= heure < HEURE_FERMETURE:
        return "accueil"
    return "securite"

def repondre(question, mode="accueil", langue="fr"):
    if mode == "securite":
        prompt = instructions_securite
    elif mode == "limite":
        prompt = instructions_limitees
    else:
        prompt = instructions

    reponse = ollama.chat(
        model="llama3:8b",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": question},
        ],
    )
    texte_reponse = reponse["message"]["content"]
    enregistrer_conversation(question, texte_reponse)
    return texte_reponse

# Mode test
if __name__ == "__main__":
    print("Test du cerveau d'ARIA avec sa base de connaissances (tape 'quitter' pour arrêter)")
    while True:
        question = input("\nVous : ")
        if question.lower() == "quitter":
            break
        print("ARIA réfléchit...")
        print("ARIA :", repondre(question))