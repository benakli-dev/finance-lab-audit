"""Journal d'audit : écrit dans la console et dans finance_lab.log (non versionné).

On n'y écrit JAMAIS de mot de passe ni de jeton.
"""
import logging

logger = logging.getLogger("finance_lab")

if not logger.handlers:  # évite les doublons quand uvicorn recharge le code
    logger.setLevel(logging.INFO)
    formatage = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    for sortie in (logging.StreamHandler(), logging.FileHandler("finance_lab.log", encoding="utf-8")):
        sortie.setFormatter(formatage)
        logger.addHandler(sortie)
    logger.propagate = False


def acteur(user: dict) -> str:
    """Identité de la personne connectée, pour les lignes de journal."""
    return f"{user['login']}({user['role']})"
