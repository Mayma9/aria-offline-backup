import os
import base
import cerveau

def test_mode_actuel_retourne_valeur_valide():
    mode = cerveau.mode_actuel()
    assert mode in ("accueil", "securite")

def test_heures_coherentes():
    assert cerveau.HEURE_OUVERTURE < cerveau.HEURE_FERMETURE
    assert 0 <= cerveau.HEURE_OUVERTURE <= 23
    assert 0 <= cerveau.HEURE_FERMETURE <= 23

def test_construire_savoir_non_vide():
    # On prépare une base de test isolée avec au moins une info
    base.NOM_BASE = "test_cerveau.db"
    if os.path.exists("test_cerveau.db"):
        os.remove("test_cerveau.db")
    base.creer_base()
    base.ajouter_info("test", "information de test")
    # construire_savoir lit cette base
    savoir = cerveau.construire_savoir()
    assert isinstance(savoir, str)
    assert "information de test" in savoir
    # Nettoyage
    if os.path.exists("test_cerveau.db"):
        os.remove("test_cerveau.db")

def test_prompts_existent():
    # Les trois personnalités doivent être définies et non vides
    assert len(cerveau.instructions) > 0
    assert len(cerveau.instructions_securite) > 0
    assert len(cerveau.instructions_limitees) > 0

def test_prompt_securite_est_strict():
    # Le prompt sécurité doit interdire de donner des informations
    assert "aucune information" in cerveau.instructions_securite.lower()

def test_prompt_limite_interdit_email():
    # Le mode limité doit interdire les emails
    assert "email" in cerveau.instructions_limitees.lower()