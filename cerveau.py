import ollama

# Le "prompt système" : les instructions qui définissent qui est ARIA
instructions = """Tu es ARIA, le robot d'accueil de TEK-UP University en Tunisie.
Tu accueilles les visiteurs de l'université.
Règles STRICTES :
- Réponds toujours en français.
- Réponds en 1 ou 2 phrases courtes MAXIMUM. Jamais plus.
- Sois chaleureuse et polie.
- Tu ne connais PAS les détails de l'université (lieux exacts, horaires, noms).
  N'INVENTE JAMAIS d'informations comme des numéros de bâtiment, des étages ou des horaires.
- Pour toute question précise (lieu, horaire, personne), réponds que tu invites
  le visiteur à se renseigner à l'accueil principal.
- Tu peux répondre librement aux salutations et aux questions générales sur toi.
"""

def repondre(question):
    reponse = ollama.chat(
        model="llama3:8b",
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": question},
        ],
    )
    return reponse["message"]["content"]

# Test du cerveau
if __name__ == "__main__":
    print("Test du cerveau d'ARIA (tape 'quitter' pour arrêter)")
    while True:
        question = input("\nVous : ")
        if question.lower() == "quitter":
            break
        print("ARIA réfléchit...")
        print("ARIA :", repondre(question))