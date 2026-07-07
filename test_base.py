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