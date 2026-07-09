import os
import sqlite3
import base

# Avant chaque test, on utilise une base de test séparée pour ne pas toucher la vraie
def setup_function():
    base.NOM_BASE = "test_aria.db"
    if os.path.exists("test_aria.db"):
        os.remove("test_aria.db")
    base.creer_base()

# Après chaque test, on nettoie
def teardown_function():
    if os.path.exists("test_aria.db"):
        os.remove("test_aria.db")

def test_creer_base():
    # La base doit exister après création
    assert os.path.exists("test_aria.db")

def test_ajouter_et_lire_info():
    base.ajouter_info("test_sujet", "test_information")
    infos = base.lire_toutes_les_infos()
    assert len(infos) == 1
    assert infos[0][0] == "test_sujet"
    assert infos[0][1] == "test_information"

def test_enregistrer_conversation():
    base.enregistrer_conversation("question test", "réponse test")
    connexion = sqlite3.connect("test_aria.db")
    curseur = connexion.cursor()
    curseur.execute("SELECT role, message FROM conversations ORDER BY id")
    resultats = curseur.fetchall()
    connexion.close()
    # Un échange = 2 lignes : la question (user) et la réponse (assistant)
    assert len(resultats) == 2
    assert resultats[0][0] == "user"
    assert resultats[0][1] == "question test"
    assert resultats[1][0] == "assistant"
    assert resultats[1][1] == "réponse test"

def test_tables_officielles_existent():
    connexion = sqlite3.connect("test_aria.db")
    curseur = connexion.cursor()
    curseur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [ligne[0] for ligne in curseur.fetchall()]
    connexion.close()
    for table in ["visitors", "conversations", "visits", "auth_codes", "pending_knowledge", "infos"]:
        assert table in tables

def test_code_valide():
    base.creer_code("1234", "Testeur")
    nom = base.verifier_code("1234")
    assert nom == "Testeur"

def test_code_inexistant():
    resultat = base.verifier_code("9999")
    assert resultat is None

def test_code_expire():
    # Un code créé avec 0 jour de validité est déjà expiré... 
    # presque : valid_until = maintenant. On le crée avec -1 jour pour être sûr.
    base.creer_code("5678", "Expiré", jours_validite=-1)
    resultat = base.verifier_code("5678")
    assert resultat is None

def test_compteur_utilisation():
    base.creer_code("4444", "Compteur")
    base.verifier_code("4444")
    base.verifier_code("4444")
    connexion = sqlite3.connect("test_aria.db")
    curseur = connexion.cursor()
    curseur.execute("SELECT used_count FROM auth_codes WHERE code = '4444'")
    compte = curseur.fetchone()[0]
    connexion.close()
    assert compte == 2

def test_proposer_connaissance():
    base.proposer_connaissance("Le bureau X a déménagé", "dit par un visiteur")
    en_attente = base.lister_connaissances_en_attente()
    assert len(en_attente) == 1
    assert en_attente[0][1] == "Le bureau X a déménagé"

def test_connaissance_approuvee_entre_dans_le_savoir():
    base.proposer_connaissance("Nouvelle info vraie", "test")
    id_c = base.lister_connaissances_en_attente()[0][0]
    base.valider_connaissance(id_c, approuve=True, notes="vérifié", sujet="test")
    # Elle n'est plus en attente
    assert len(base.lister_connaissances_en_attente()) == 0
    # Et elle est dans le savoir
    infos = base.lire_toutes_les_infos()
    assert any("Nouvelle info vraie" in info for _, info in infos)

def test_connaissance_rejetee_n_entre_pas():
    base.proposer_connaissance("Fausse info", "test empoisonnement")
    id_c = base.lister_connaissances_en_attente()[0][0]
    base.valider_connaissance(id_c, approuve=False, notes="information fausse")
    # Plus en attente, et surtout PAS dans le savoir
    assert len(base.lister_connaissances_en_attente()) == 0
    infos = base.lire_toutes_les_infos()
    assert not any("Fausse info" in info for _, info in infos)

def test_mode_selon_heure():
    import cerveau
    # On simule : pendant les heures d'ouverture
    assert cerveau.HEURE_OUVERTURE < cerveau.HEURE_FERMETURE

def test_enregistrer_incident():
    base.enregistrer_incident("Personne suspecte", "0000")
    incidents = base.lister_incidents()
    assert len(incidents) == 1
    assert incidents[0][1] == "Personne suspecte"
    assert "0000" in incidents[0][3]

def test_pas_d_incident_au_depart():
    incidents = base.lister_incidents()
    assert len(incidents) == 0