# Configuration de l'application
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_NAME = "finance_lab"
DB_USER = "root"
DB_PASSWORD = "root"

DEBUG = True

import os
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 15
