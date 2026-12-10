from db import ecrire, get_connection, lire

# Chaque fonction reçoit "compte" : le niveau d'accès de la personne connectée
# ("lecteur", "gestionnaire" ou "admin"). La base refuse elle-même ce que ce
# compte n'a pas le droit de faire, même si une route était mal protégée.


# ---------- Utilisateurs ----------
def trouver_utilisateur(login, compte="auth"):
    lignes = lire(
        compte,
        "SELECT id, login, mot_de_passe, role FROM utilisateurs WHERE login = %s",
        (login,),
    )
    return lignes[0] if lignes else None


def creer_utilisateur(login, hash_mot_de_passe, role):
    sql = "INSERT INTO utilisateurs (login, mot_de_passe, role) VALUES (%s, %s, %s)"
    return ecrire("admin", sql, (login, hash_mot_de_passe, role))


def lister_utilisateurs():
    return lire("admin", "SELECT id, login, role FROM utilisateurs")


# ---------- Clients ----------
def lister_clients(nom, compte):
    if nom:
        return lire(
            compte,
            "SELECT id, nom, prenom, email, telephone FROM clients WHERE nom LIKE %s",
            (f"%{nom}%",),
        )
    return lire(compte, "SELECT id, nom, prenom, email, telephone FROM clients")


def trouver_client(id_client, compte):
    lignes = lire(
        compte,
        "SELECT id, nom, prenom, email, telephone FROM clients WHERE id = %s",
        (id_client,),
    )
    return lignes[0] if lignes else None


def creer_client(nom, prenom, email, telephone, compte):
    sql = "INSERT INTO clients (nom, prenom, email, telephone) VALUES (%s, %s, %s, %s)"
    return ecrire(compte, sql, (nom, prenom, email, telephone))


def modifier_client(id_client, nom, prenom, email, telephone, compte):
    sql = "UPDATE clients SET nom=%s, prenom=%s, email=%s, telephone=%s WHERE id = %s"
    ecrire(compte, sql, (nom, prenom, email, telephone, id_client))


def supprimer_client(id_client, compte):
    ecrire(compte, "DELETE FROM clients WHERE id = %s", (id_client,))


# ---------- Comptes et transactions ----------
def lister_comptes(compte):
    return lire(compte, "SELECT id, client_id, iban, solde FROM comptes")


def trouver_compte(id_compte, compte):
    lignes = lire(
        compte,
        "SELECT id, client_id, iban, solde FROM comptes WHERE id = %s",
        (id_compte,),
    )
    return lignes[0] if lignes else None


def lister_transactions(compte_id, compte):
    if compte_id:
        return lire(
            compte,
            "SELECT * FROM transactions WHERE compte_id = %s ORDER BY date_operation DESC",
            (compte_id,),
        )
    return lire(compte, "SELECT * FROM transactions ORDER BY date_operation DESC")


def virement(source, destination, montant, compte):
    """Virement atomique. Retourne "ok", "introuvable" ou "solde_insuffisant"."""
    conn = get_connection(compte)
    try:
        with conn.cursor() as cur:
            # Verrouille les deux comptes (dans l'ordre des id, pour éviter les blocages)
            cur.execute(
                "SELECT id, solde FROM comptes WHERE id IN (%s, %s) ORDER BY id FOR UPDATE",
                (source, destination),
            )
            soldes = {ligne["id"]: ligne["solde"] for ligne in cur.fetchall()}
            if source not in soldes or destination not in soldes:
                conn.rollback()
                return "introuvable"
            if soldes[source] < montant:
                conn.rollback()
                return "solde_insuffisant"
            cur.execute("UPDATE comptes SET solde = solde - %s WHERE id = %s", (montant, source))
            cur.execute("UPDATE comptes SET solde = solde + %s WHERE id = %s", (montant, destination))
            cur.execute(
                "INSERT INTO transactions (compte_id, montant, libelle) VALUES (%s, %s, %s)",
                (source, -montant, "Virement émis"),
            )
            cur.execute(
                "INSERT INTO transactions (compte_id, montant, libelle) VALUES (%s, %s, %s)",
                (destination, montant, "Virement reçu"),
            )
        conn.commit()
        return "ok"
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
