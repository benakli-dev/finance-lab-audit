#!/usr/bin/env bash
# Crée les comptes MariaDB à droits minimaux et écrit leurs mots de passe dans .env.
# Les mots de passe sont générés aléatoirement : aucun secret n'est dans ce fichier.
# Usage : bash creer_comptes_db.sh   (relançable : les mots de passe sont renouvelés)
set -euo pipefail
cd "$(dirname "$0")"

gen() { python3 -c "import secrets; print(secrets.token_urlsafe(24))"; }
P_AUTH=$(gen); P_LECTEUR=$(gen); P_GESTIONNAIRE=$(gen); P_ADMIN=$(gen)

sudo mariadb <<SQL
CREATE USER IF NOT EXISTS 'fl_auth'@'localhost'         IDENTIFIED BY '${P_AUTH}';
CREATE USER IF NOT EXISTS 'fl_lecteur'@'localhost'      IDENTIFIED BY '${P_LECTEUR}';
CREATE USER IF NOT EXISTS 'fl_gestionnaire'@'localhost' IDENTIFIED BY '${P_GESTIONNAIRE}';
CREATE USER IF NOT EXISTS 'fl_admin'@'localhost'        IDENTIFIED BY '${P_ADMIN}';

ALTER USER 'fl_auth'@'localhost'         IDENTIFIED BY '${P_AUTH}';
ALTER USER 'fl_lecteur'@'localhost'      IDENTIFIED BY '${P_LECTEUR}';
ALTER USER 'fl_gestionnaire'@'localhost' IDENTIFIED BY '${P_GESTIONNAIRE}';
ALTER USER 'fl_admin'@'localhost'        IDENTIFIED BY '${P_ADMIN}';

REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'fl_auth'@'localhost';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'fl_lecteur'@'localhost';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'fl_gestionnaire'@'localhost';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'fl_admin'@'localhost';

-- Connexion : lecture de la table utilisateurs uniquement
GRANT SELECT ON finance_lab.utilisateurs TO 'fl_auth'@'localhost';

-- Niveau 1 : lecteur
GRANT SELECT ON finance_lab.clients      TO 'fl_lecteur'@'localhost';
GRANT SELECT ON finance_lab.comptes      TO 'fl_lecteur'@'localhost';
GRANT SELECT ON finance_lab.transactions TO 'fl_lecteur'@'localhost';

-- Niveau 2 : gestionnaire (pas de DELETE, pas d'accès à utilisateurs)
GRANT SELECT         ON finance_lab.clients      TO 'fl_gestionnaire'@'localhost';
GRANT SELECT         ON finance_lab.comptes      TO 'fl_gestionnaire'@'localhost';
GRANT SELECT         ON finance_lab.transactions TO 'fl_gestionnaire'@'localhost';
GRANT INSERT, UPDATE ON finance_lab.clients      TO 'fl_gestionnaire'@'localhost';
GRANT UPDATE         ON finance_lab.comptes      TO 'fl_gestionnaire'@'localhost';
GRANT INSERT         ON finance_lab.transactions TO 'fl_gestionnaire'@'localhost';

-- Niveau 3 : admin
GRANT SELECT         ON finance_lab.clients      TO 'fl_admin'@'localhost';
GRANT SELECT         ON finance_lab.comptes      TO 'fl_admin'@'localhost';
GRANT SELECT         ON finance_lab.transactions TO 'fl_admin'@'localhost';
GRANT INSERT, UPDATE, DELETE ON finance_lab.clients TO 'fl_admin'@'localhost';
GRANT UPDATE         ON finance_lab.comptes      TO 'fl_admin'@'localhost';
GRANT INSERT         ON finance_lab.transactions TO 'fl_admin'@'localhost';
GRANT SELECT, INSERT ON finance_lab.utilisateurs TO 'fl_admin'@'localhost';

FLUSH PRIVILEGES;
SQL

touch .env
chmod 600 .env
sed -i '/^DB_PASSWORD_/d' .env
{
  echo "DB_PASSWORD_AUTH=${P_AUTH}"
  echo "DB_PASSWORD_LECTEUR=${P_LECTEUR}"
  echo "DB_PASSWORD_GESTIONNAIRE=${P_GESTIONNAIRE}"
  echo "DB_PASSWORD_ADMIN=${P_ADMIN}"
} >> .env

echo "Comptes créés. Mots de passe écrits dans .env (non versionné)."
