from db import lire, ecrire
from security import hasher

for u in lire("SELECT id, mot_de_passe FROM utilisateurs"):
    if not u["mot_de_passe"].startswith("$2"):  # pas encore haché
        ecrire(
            "UPDATE utilisateurs SET mot_de_passe = %s WHERE id = %s",
            (hasher(u["mot_de_passe"]), u["id"]),
        )
        print("migré :", u["id"])
