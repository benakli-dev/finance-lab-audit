"""Migration ponctuelle : remplace les mots de passe en clair par des hashs bcrypt.

Script de maintenance, déjà exécuté une fois. Les comptes de l'application n'ont
volontairement pas le droit de modifier la table utilisateurs : il faut fournir
un compte de maintenance au lancement (rien n'est écrit dans le code).
"""
import getpass

import pymysql

from security import hasher

utilisateur = input("Compte de maintenance MariaDB : ")
mot_de_passe = getpass.getpass("Mot de passe : ")

conn = pymysql.connect(
    host="127.0.0.1",
    user=utilisateur,
    password=mot_de_passe,
    database="finance_lab",
    cursorclass=pymysql.cursors.DictCursor,
)
try:
    with conn.cursor() as cur:
        cur.execute("SELECT id, mot_de_passe FROM utilisateurs")
        for u in cur.fetchall():
            if not u["mot_de_passe"].startswith("$2"):  # pas encore haché
                cur.execute(
                    "UPDATE utilisateurs SET mot_de_passe = %s WHERE id = %s",
                    (hasher(u["mot_de_passe"]), u["id"]),
                )
                print("migré :", u["id"])
    conn.commit()
finally:
    conn.close()
