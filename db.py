import pymysql

import config


def get_connection(compte):
    """Ouvre une connexion avec le compte MariaDB correspondant au niveau d'accès.

    compte : "auth", "lecteur", "gestionnaire" ou "admin".
    """
    utilisateur, mot_de_passe = config.DB_COMPTES[compte]
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=utilisateur,
        password=mot_de_passe,
        database=config.DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
    )


def lire(compte, sql, params=None):
    conn = get_connection(compte)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def ecrire(compte, sql, params=None):
    conn = get_connection(compte)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            conn.commit()
            return cur.lastrowid
    finally:
        conn.close()
