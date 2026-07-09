import sqlite3
from datetime import datetime

NOM_BASE = "aria.db"

def creer_base():
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()

    # Table du savoir (propre à mon projet standalone)
    curseur.execute("""
        CREATE TABLE IF NOT EXISTS infos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sujet TEXT,
            information TEXT
        )
    """)

    # --- Tables officielles (schéma fourni par l'encadrant) ---
    curseur.execute("""
        CREATE TABLE IF NOT EXISTS visitors (
            visitor_id TEXT PRIMARY KEY,
            name TEXT,
            has_name INTEGER,
            encoding BLOB,
            first_seen TIMESTAMP,
            last_seen TIMESTAMP,
            visit_count INTEGER,
            preferences TEXT,
            security_flag INTEGER,
            last_topic TEXT,
            vip_mode INTEGER,
            custom_context TEXT,
            sensitive_data TEXT
        )
    """)

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_id TEXT,
            timestamp TIMESTAMP,
            role TEXT,
            message TEXT,
            emotion TEXT,
            FOREIGN KEY (visitor_id) REFERENCES visitors(visitor_id)
        )
    """)

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_id TEXT,
            start_time TIMESTAMP,
            end_time TIMESTAMP,
            purpose TEXT,
            satisfaction INTEGER,
            FOREIGN KEY (visitor_id) REFERENCES visitors(visitor_id)
        )
    """)

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS auth_codes (
            code TEXT PRIMARY KEY,
            name TEXT,
            valid_from TIMESTAMP,
            valid_until TIMESTAMP,
            created_at TIMESTAMP,
            used_count INTEGER,
            last_used TIMESTAMP
        )
    """)

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS pending_knowledge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT,
            context TEXT,
            visitor_id TEXT,
            status TEXT DEFAULT 'pending'
                CHECK (status IN ('pending', 'approved', 'rejected')),
            timestamp TIMESTAMP,
            reviewed_at TIMESTAMP,
            reviewer_notes TEXT,
            FOREIGN KEY (visitor_id) REFERENCES visitors(visitor_id)
        )
    """)

    connexion.commit()
    connexion.close()

def ajouter_info(sujet, information):
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    curseur.execute("INSERT INTO infos (sujet, information) VALUES (?, ?)",
                    (sujet, information))
    connexion.commit()
    connexion.close()

def lire_toutes_les_infos():
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    curseur.execute("SELECT sujet, information FROM infos")
    resultats = curseur.fetchall()
    connexion.close()
    return resultats

def enregistrer_conversation(question, reponse, visitor_id="anonyme"):
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    maintenant = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    curseur.execute("INSERT INTO conversations (visitor_id, timestamp, role, message, emotion) VALUES (?, ?, ?, ?, ?)",
                    (visitor_id, maintenant, "user", question, None))
    curseur.execute("INSERT INTO conversations (visitor_id, timestamp, role, message, emotion) VALUES (?, ?, ?, ?, ?)",
                    (visitor_id, maintenant, "assistant", reponse, None))
    connexion.commit()
    connexion.close()

# ---------- Gestion des codes d'autorisation (sécurité) ----------

def creer_code(code, nom, jours_validite=30):
    """Crée un code d'autorisation valide à partir de maintenant."""
    from datetime import timedelta
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    maintenant = datetime.now()
    fin = maintenant + timedelta(days=jours_validite)
    curseur.execute("""
        INSERT INTO auth_codes (code, name, valid_from, valid_until, created_at, used_count, last_used)
        VALUES (?, ?, ?, ?, ?, 0, NULL)
    """, (code, nom,
          maintenant.strftime("%Y-%m-%d %H:%M:%S"),
          fin.strftime("%Y-%m-%d %H:%M:%S"),
          maintenant.strftime("%Y-%m-%d %H:%M:%S")))
    connexion.commit()
    connexion.close()

def verifier_code(code):
    """Vérifie un code : retourne le nom si valide, None sinon.
    Si valide, met à jour le compteur d'utilisation."""
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    maintenant = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    curseur.execute("""
        SELECT name FROM auth_codes
        WHERE code = ? AND valid_from <= ? AND valid_until >= ?
    """, (code, maintenant, maintenant))
    resultat = curseur.fetchone()
    if resultat is not None:
        curseur.execute("""
            UPDATE auth_codes SET used_count = used_count + 1, last_used = ?
            WHERE code = ?
        """, (maintenant, code))
        connexion.commit()
    connexion.close()
    if resultat is not None:
        return resultat[0]
    return None

# ---------- Gestion des connaissances en attente (sécurité) ----------

def proposer_connaissance(contenu, contexte="", visitor_id="anonyme"):
    """Enregistre une nouvelle connaissance en attente de validation humaine."""
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    maintenant = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    curseur.execute("""
        INSERT INTO pending_knowledge (content, context, visitor_id, status, timestamp)
        VALUES (?, ?, ?, 'pending', ?)
    """, (contenu, contexte, visitor_id, maintenant))
    connexion.commit()
    connexion.close()

def lister_connaissances_en_attente():
    """Retourne les connaissances en statut 'pending'."""
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    curseur.execute("SELECT id, content, context, timestamp FROM pending_knowledge WHERE status = 'pending'")
    resultats = curseur.fetchall()
    connexion.close()
    return resultats

def valider_connaissance(id_connaissance, approuve, notes="", sujet=""):
    """Approuve ou rejette une connaissance en attente.
    Si approuvée, elle est ajoutée au savoir officiel (table infos)."""
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    maintenant = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    nouveau_statut = "approved" if approuve else "rejected"
    curseur.execute("""
        UPDATE pending_knowledge SET status = ?, reviewed_at = ?, reviewer_notes = ?
        WHERE id = ?
    """, (nouveau_statut, maintenant, notes, id_connaissance))
    if approuve:
        curseur.execute("SELECT content FROM pending_knowledge WHERE id = ?", (id_connaissance,))
        ligne = curseur.fetchone()
        if ligne is not None:
            curseur.execute("INSERT INTO infos (sujet, information) VALUES (?, ?)",
                            (sujet if sujet else "info validée", ligne[0]))
    connexion.commit()
    connexion.close()

    # ---------- Journal des incidents de sécurité ----------

def enregistrer_incident(nom_declare, code_tente):
    """Enregistre un incident de sécurité (code refusé) dans la table visitors."""
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    maintenant = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Identifiant unique basé sur la date, pour tracer chaque incident
    visitor_id = "incident_" + datetime.now().strftime("%Y%m%d%H%M%S")
    curseur.execute("""
        INSERT INTO visitors (visitor_id, name, has_name, first_seen, last_seen,
                              visit_count, security_flag, custom_context)
        VALUES (?, ?, 1, ?, ?, 1, 1, ?)
    """, (visitor_id, nom_declare, maintenant, maintenant,
          "Code refusé : " + code_tente))
    connexion.commit()
    connexion.close()

def lister_incidents():
    """Retourne tous les incidents de sécurité enregistrés."""
    connexion = sqlite3.connect(NOM_BASE)
    curseur = connexion.cursor()
    curseur.execute("SELECT visitor_id, name, first_seen, custom_context FROM visitors WHERE security_flag = 1")
    resultats = curseur.fetchall()
    connexion.close()
    return resultats


# Mode test : création de la base et remplissage avec des exemples
if __name__ == "__main__":
    creer_base()
    print("Base de données créée :", NOM_BASE)

    # --- Informations générales ---
    ajouter_info("université", "TEK-UP University est une école privée d'ingénierie en Tunisie, approuvée par le Ministère de l'Enseignement Supérieur depuis 2014.")
    ajouter_info("adresse", "TEK-UP se trouve à Z.I Chotrana II, Pôle Technologique El Ghazala, 2088 Ariana.")
    ajouter_info("téléphone", "Le numéro de téléphone de l'université est le +216 23 814 000.")
    ajouter_info("horaires", "L'université est ouverte de 8h à 17h.")
    ajouter_info("campus", "Le campus est composé de deux blocs : le bloc A et le bloc B.")

    # --- Études et diplômes ---
    ajouter_info("diplômes", "TEK-UP délivre deux diplômes nationaux d'ingénieur : en Informatique et en Télécommunications.")
    ajouter_info("études", "Les études comprennent un cycle préparatoire intégré de 2 ans, puis un cycle ingénieur de 3 ans.")
    ajouter_info("spécialisations", "Cinq spécialisations : génie logiciel (GLSI), développement mobile et web (DMWM), sécurité informatique (SSIR), data science et IA (SDIA), et systèmes embarqués et IoT.")
    ajouter_info("admission", "Pour être admis, il faut le Baccalauréat, deux années préparatoires, une licence ou un master. Renseignements auprès du service des admissions.")

    # --- Bureaux et services (rez-de-chaussée) ---
    ajouter_info("bureau des stages", "Le bureau des stages (Internship) se trouve au bureau numéro 015. Contact : Stages@tek-up.tn")
    ajouter_info("bureau PFE", "Le bureau des projets de fin d'études (PFE) se trouve au bureau numéro 015. Contact : PFE@tek-up.tn")
    ajouter_info("bureau certifications", "Le bureau des certifications se trouve au bureau numéro 016.")
    ajouter_info("communication interne", "Le département de communication interne se trouve au bureau numéro 027.")
    ajouter_info("clubs et vie étudiante", "Le bureau des clubs et de la vie étudiante se trouve au bureau numéro 027.")
    ajouter_info("bureau international", "Le bureau international (International Office) se trouve au bureau numéro 027.")
    ajouter_info("affaires académiques", "Le bureau des affaires académiques (Academic Affairs) se trouve au bureau numéro 011.")
    ajouter_info("département ING 1 et 2", "Le département ING-1 et ING-2 (années préparatoires) se trouve au bureau numéro 110.")
    ajouter_info("département ING 3", "Le département ING-3 se trouve au bureau numéro 037.")
    ajouter_info("département GLSI", "Le département GLSI se trouve au bureau numéro 037.")
    ajouter_info("département SSIR", "Le département SSIR se trouve au bureau numéro 110.")
    ajouter_info("département SDIA", "Le département SDIA se trouve au bureau numéro 110.")
    ajouter_info("département DMWM", "Le département DMWM se trouve au bureau numéro 037.")
    ajouter_info("logistique", "Le bureau de la logistique se trouve au bureau numéro 015.")
    ajouter_info("finance", "Le bureau des finances se trouve au bureau numéro 021.")
    ajouter_info("documents administratifs", "Les demandes de documents administratifs se font au bureau numéro 021, ou via la plateforme Edx, ou par email à Documents@mailing.tek-up.de.")

    # --- Vie étudiante ---
    ajouter_info("clubs", "Clubs étudiants : SecuriNets (cybersécurité), Gaming Lab, IEEE, Fortum Junior Entreprise, InnovLab, NextGen et le club de football.")
    ajouter_info("incubateur", "TEK-UP dispose d'un incubateur lancé en 2024 pour accompagner les étudiants entrepreneurs.")

    #creer_code("4729", "Oumaima")

    print("Informations ajoutées. Contenu actuel :")
    for sujet, info in lire_toutes_les_infos():
        print("-", sujet, ":", info)