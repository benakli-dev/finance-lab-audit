# Finance Lab : application à auditer

API FastAPI + MariaDB d'un client financier. Elle fonctionne, mais n'a jamais été auditée.
Ta mission est décrite dans le brief et dans le cahier des charges de sécurisation.

## Installation

1. Crée un environnement virtuel et installe les dépendances :
   `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
2. Crée la base et charge le jeu de test avec le client MariaDB :
   `mariadb -u root -p < schema.sql` puis `mariadb -u root -p < seed.sql`
3. Adapte `config.py` à ton installation locale si besoin.
4. Lance l'application : `uvicorn main:app --reload`
5. Ouvre http://127.0.0.1:8000/docs

## Comptes de démonstration

| Login | Mot de passe | Rôle |
|---|---|---|
| admin | admin123 | admin |
| marie | marie2024 | gestionnaire |
| lucas | azerty | lecteur |

## Règle

Tu testes l'application uniquement sur ta propre machine. Ne teste jamais un système qui ne t'appartient pas.
