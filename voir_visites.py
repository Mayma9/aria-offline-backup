import sqlite3

connexion = sqlite3.connect("aria.db")
curseur = connexion.cursor()
curseur.execute("SELECT date_heure, question, reponse FROM visites")
for date_heure, question, reponse in curseur.fetchall():
    print(f"[{date_heure}]")
    print("  Question :", question)
    print("  Réponse  :", reponse)
    print()
connexion.close()