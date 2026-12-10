from db import lire, ecrire, get_connection


# ---------- Utilisateurs ----------
def trouver_utilisateur(login):
    lignes = lire(
        "SELECT id, login, mot_de_passe, role FROM utilisateurs WHERE login = %s",
        (login,),
    )
    return lignes[0] if lignes else None


def creer_utilisateur(login, hash_mot_de_passe, role):
    sql = "INSERT INTO utilisateurs (login, mot_de_passe, role) VALUES (%s, %s, %s)"
    return ecrire(sql, (login, hash_mot_de_passe, role))


def lister_utilisateurs():
    return lire("SELECT id, login, role FROM utilisateurs")

# ---------- Clients ----------
def lister_clients(nom=None):
    if nom:
        return lire(
            "SELECT id, nom, prenom, email, telephone FROM clients WHERE nom LIKE %s",
            (f"%{nom}%",),
        )
    return lire("SELECT id, nom, prenom, email, telephone FROM clients")


def trouver_client(id_client):
    lignes = lire(
        "SELECT id, nom, prenom, email, telephone FROM clients WHERE id = %s",
        (id_client,),
    )
    return lignes[0] if lignes else None


def creer_client(nom, prenom, email, telephone):
    sql = "INSERT INTO clients (nom, prenom, email, telephone) VALUES (%s, %s, %s, %s)"
    return ecrire(sql, (nom, prenom, email, telephone))


def modifier_client(id_client, nom, prenom, email, telephone):
    sql = "UPDATE clients SET nom=%s, prenom=%s, email=%s, telephone=%s WHERE id = %s"
    ecrire(sql, (nom, prenom, email, telephone, id_client))


def supprimer_client(id_client):
    ecrire("DELETE FROM clients WHERE id = %s", (id_client,))


# ---------- Comptes et transactions ----------
def lister_comptes():
    return lire("SELECT id, client_id, iban, solde FROM comptes")


def trouver_compte(id_compte):
    lignes = lire(
        "SELECT id, client_id, iban, solde FROM comptes WHERE id = %s",
        (id_compte,),
    )
    return lignes[0] if lignes else None


def lister_transactions(compte_id=None):
    if compte_id:
        return lire(
            "SELECT * FROM transactions WHERE compte_id = %s ORDER BY date_operation DESC",
            (compte_id,),
        )
    return lire("SELECT * FROM transactions ORDER BY date_operation DESC")


def virement(source, destination, montant):
    """Virement atomique. Retourne "ok", "introuvable" ou "solde_insuffisant"."""
    conn = get_connection()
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
