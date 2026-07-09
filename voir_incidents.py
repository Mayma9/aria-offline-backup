from base import lister_incidents

incidents = lister_incidents()
if not incidents:
    print("Aucun incident de sécurité enregistré.")
else:
    print("=== Journal des incidents de sécurité ===")
    for visitor_id, nom, date, contexte in incidents:
        print(f"[{date}] Nom déclaré : {nom} — {contexte}")