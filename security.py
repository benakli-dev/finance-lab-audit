from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

import config

schema_bearer = HTTPBearer(auto_error=False)

# Sert à faire le même travail de calcul quand le login n'existe pas
HASH_FACTICE = bcrypt.hashpw(b"facteur-de-temps", bcrypt.gensalt()).decode()


def hasher(mot_de_passe: str) -> str:
    return bcrypt.hashpw(mot_de_passe.encode()[:72], bcrypt.gensalt()).decode()


def verifier(mot_de_passe: str, hash_stocke: str) -> bool:
    try:
        return bcrypt.checkpw(mot_de_passe.encode()[:72], hash_stocke.encode())
    except ValueError:
        return False


def creer_jeton(utilisateur: dict) -> str:
    maintenant = datetime.now(timezone.utc)
    charge = {
        "sub": str(utilisateur["id"]),
        "login": utilisateur["login"],
        "role": utilisateur["role"],
        "iat": maintenant,
        "exp": maintenant + timedelta(minutes=config.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(charge, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)


def _non_authentifie():
    return HTTPException(
        status_code=401,
        detail="Authentification requise",
        headers={"WWW-Authenticate": "Bearer"},
    )


def utilisateur_courant(
    identifiants: HTTPAuthorizationCredentials = Depends(schema_bearer),
) -> dict:
    if identifiants is None:
        raise _non_authentifie()
    try:
        data = jwt.decode(
            identifiants.credentials,
            config.JWT_SECRET,
            algorithms=[config.JWT_ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        return {"id": int(data["sub"]), "login": data["login"], "role": data["role"]}
    except (jwt.PyJWTError, KeyError, ValueError):
        raise _non_authentifie()

def exiger_role(*roles_autorises):
    """Dépendance : 401 si pas de jeton valide, 403 si le rôle n'est pas autorisé."""
    def verifier_role(user: dict = Depends(utilisateur_courant)) -> dict:
        if user["role"] not in roles_autorises:
            raise HTTPException(status_code=403, detail="Droits insuffisants")
        return user
    return verifier_role
