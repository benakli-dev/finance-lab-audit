# Configuration de l'application : aucun secret dans ce fichier.
# Les secrets sont lus dans les variables d'environnement (fichier .env, non versionné).
import os

from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "finance_lab")

# Un compte de base de données par niveau d'accès, avec les droits minimaux.
# Les noms de compte ne sont pas secrets, les mots de passe viennent de .env.
DB_COMPTES = {
    "auth": ("fl_auth", os.environ["DB_PASSWORD_AUTH"]),
    "lecteur": ("fl_lecteur", os.environ["DB_PASSWORD_LECTEUR"]),
    "gestionnaire": ("fl_gestionnaire", os.environ["DB_PASSWORD_GESTIONNAIRE"]),
    "admin": ("fl_admin", os.environ["DB_PASSWORD_ADMIN"]),
}

JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 15

DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# Origines autorisées pour CORS. Vide par défaut : aucun site tiers.
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
