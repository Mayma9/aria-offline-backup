import ollama
from base import lire_toutes_les_infos, enregistrer_conversation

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

def repondre(question):
    reponse = ollama.chat(
        model="llama3:8b",
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": question},
        ],
    )
    texte_reponse = reponse["message"]["content"]
    # On enregistre la visite dans la base (la mémoire d'ARIA)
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