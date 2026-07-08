from base import lister_connaissances_en_attente, valider_connaissance

en_attente = lister_connaissances_en_attente()
if not en_attente:
    print("Aucune connaissance en attente de validation.")
else:
    for id_c, contenu, contexte, date in en_attente:
        print(f"\n[{id_c}] proposé le {date}")
        print("   Contenu  :", contenu)
        print("   Contexte :", contexte)
        choix = input("   Approuver ? (o/n/passer) : ").lower()
        if choix == "o":
            sujet = input("   Sujet pour le savoir : ")
            valider_connaissance(id_c, True, notes="validé par l'administrateur", sujet=sujet)
            print("   ✓ Approuvée et ajoutée au savoir.")
        elif choix == "n":
            valider_connaissance(id_c, False, notes="rejeté par l'administrateur")
            print("   ✗ Rejetée.")