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

    print("Informations ajoutées. Contenu actuel :")
    for sujet, info in lire_toutes_les_infos():
        print("-", sujet, ":", info)