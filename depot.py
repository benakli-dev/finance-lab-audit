from db import lire, ecrire


# ---------- Utilisateurs ----------
def trouver_utilisateur(login, mot_de_passe):
    sql = f"SELECT id, login, mot_de_passe, role FROM utilisateurs WHERE login = '{login}' AND mot_de_passe = '{mot_de_passe}'"
    lignes = lire(sql)
    return lignes[0] if lignes else None


def creer_utilisateur(login, mot_de_passe, role):
    sql = f"INSERT INTO utilisateurs (login, mot_de_passe, role) VALUES ('{login}', '{mot_de_passe}', '{role}')"
    return ecrire(sql)


def lister_utilisateurs():
    return lire("SELECT * FROM utilisateurs")


# ---------- Clients ----------
def lister_clients(nom=None):
    if nom:
        return lire(f"SELECT id, nom, prenom, email, telephone FROM clients WHERE nom LIKE '%{nom}%'")
    return lire("SELECT id, nom, prenom, email, telephone FROM clients")


def trouver_client(id_client):
    lignes = lire(f"SELECT id, nom, prenom, email, telephone FROM clients WHERE id = {id_client}")
    return lignes[0] if lignes else None


def creer_client(nom, prenom, email, telephone):
    sql = f"INSERT INTO clients (nom, prenom, email, telephone) VALUES ('{nom}', '{prenom}', '{email}', '{telephone}')"
    return ecrire(sql)


def modifier_client(id_client, nom, prenom, email, telephone):
    sql = f"UPDATE clients SET nom='{nom}', prenom='{prenom}', email='{email}', telephone='{telephone}' WHERE id = {id_client}"
    ecrire(sql)


def supprimer_client(id_client):
    ecrire(f"DELETE FROM clients WHERE id = {id_client}")


# ---------- Comptes et transactions ----------
def lister_comptes():
    return lire("SELECT id, client_id, iban, solde FROM comptes")


def trouver_compte(id_compte):
    lignes = lire(f"SELECT id, client_id, iban, solde FROM comptes WHERE id = {id_compte}")
    return lignes[0] if lignes else None


def lister_transactions(compte_id=None):
    if compte_id:
        return lire(f"SELECT * FROM transactions WHERE compte_id = {compte_id} ORDER BY date_operation DESC")
    return lire("SELECT * FROM transactions ORDER BY date_operation DESC")


def virement(source, destination, montant):
    ecrire(f"UPDATE comptes SET solde = solde - {montant} WHERE id = {source}")
    ecrire(f"UPDATE comptes SET solde = solde + {montant} WHERE id = {destination}")
    ecrire(f"INSERT INTO transactions (compte_id, montant, libelle) VALUES ({source}, -({montant}), 'Virement émis')")
    ecrire(f"INSERT INTO transactions (compte_id, montant, libelle) VALUES ({destination}, {montant}, 'Virement reçu')")
