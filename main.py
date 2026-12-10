import html
import traceback
from decimal import Decimal
from typing import Literal, Optional

from fastapi import Depends, FastAPI, Path, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

import config
import depot
import security
from security import exiger_role

app = FastAPI(title="Finance Lab API", debug=config.DEBUG)

# CORS restreint : seules les origines listées dans CORS_ORIGINS (.env) sont autorisées.
# Pas de cookies (l'API utilise un jeton Bearer), donc pas de credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def erreur_globale(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "erreur": str(exc),
            "type": type(exc).__name__,
            "trace": traceback.format_exc(),
        },
    )


# ---------- Niveaux d'accès (matrice du cahier des charges) ----------
# niveau 1 : lecteur, gestionnaire, admin
# niveau 2 : gestionnaire, admin
# niveau 3 : admin
tous_roles = exiger_role("lecteur", "gestionnaire", "admin")
gestionnaire_ou_admin = exiger_role("gestionnaire", "admin")
admin_seul = exiger_role("admin")


def masquer_iban(iban: str) -> str:
    """Garde les 4 premiers et les 4 derniers caractères."""
    if len(iban) <= 8:
        return "*" * len(iban)
    return iban[:4] + "*" * (len(iban) - 8) + iban[-4:]


def appliquer_masque(compte: dict, user: dict) -> dict:
    if user["role"] == "lecteur":
        compte = {**compte, "iban": masquer_iban(compte["iban"])}
    return compte


# ---------- Modèles de validation ----------
class Strict(BaseModel):
    # refuse les champs inconnus et retire les espaces autour des textes
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LoginIn(Strict):
    login: str = Field(min_length=1, max_length=50)
    mot_de_passe: str = Field(min_length=1, max_length=100)


class UtilisateurIn(Strict):
    login: str = Field(min_length=3, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    mot_de_passe: str = Field(min_length=8, max_length=72)
    role: Literal["lecteur", "gestionnaire", "admin"]


class ClientIn(Strict):
    nom: str = Field(min_length=1, max_length=80)
    prenom: str = Field(min_length=1, max_length=80)
    email: EmailStr = Field(max_length=120)
    telephone: str = Field(default="", max_length=20, pattern=r"^(\+?[0-9]{6,19})?$")


class VirementIn(Strict):
    source: int = Field(gt=0)
    destination: int = Field(gt=0)
    montant: Decimal = Field(gt=0, le=Decimal("100000"), max_digits=12, decimal_places=2)

    @model_validator(mode="after")
    def comptes_differents(self):
        if self.source == self.destination:
            raise ValueError("source et destination doivent être différents")
        return self


# ---------- Authentification (seule route publique) ----------
@app.post("/login")
def login(donnees: LoginIn):
    utilisateur = depot.trouver_utilisateur(donnees.login)
    hash_stocke = utilisateur["mot_de_passe"] if utilisateur else security.HASH_FACTICE
    mot_de_passe_ok = security.verifier(donnees.mot_de_passe, hash_stocke)
    if not utilisateur or not mot_de_passe_ok:
        return JSONResponse(status_code=401, content={"message": "Identifiants incorrects"})
    return {
        "access_token": security.creer_jeton(utilisateur),
        "token_type": "bearer",
        "expires_in": config.JWT_EXPIRE_MINUTES * 60,
    }


# ---------- Utilisateurs (admin seulement) ----------
# L'ancienne route publique /inscription est supprimée : seul un admin crée
# des comptes, et c'est lui qui choisit le rôle.
@app.post("/utilisateurs", status_code=201)
def creer_utilisateur(donnees: UtilisateurIn, user: dict = Depends(admin_seul)):
    if depot.trouver_utilisateur(donnees.login, "admin"):
        return JSONResponse(status_code=409, content={"message": "Login déjà utilisé"})
    hash_mdp = security.hasher(donnees.mot_de_passe)
    return {"id": depot.creer_utilisateur(donnees.login, hash_mdp, donnees.role)}


@app.get("/utilisateurs")
def utilisateurs(user: dict = Depends(admin_seul)):
    return depot.lister_utilisateurs()


# ---------- Clients ----------
@app.get("/clients")
def clients(
    nom: Optional[str] = Query(default=None, max_length=80),
    user: dict = Depends(tous_roles),
):
    return depot.lister_clients(nom, user["role"])


@app.get("/clients/{id_client}")
def un_client(id_client: int = Path(gt=0), user: dict = Depends(tous_roles)):
    client = depot.trouver_client(id_client, user["role"])
    if not client:
        return JSONResponse(status_code=404, content={"message": "Client introuvable"})
    return client


@app.get("/clients/{id_client}/fiche", response_class=HTMLResponse)
def fiche_client(id_client: int = Path(gt=0), user: dict = Depends(tous_roles)):
    client = depot.trouver_client(id_client, user["role"])
    if not client:
        return HTMLResponse("<h1>Client introuvable</h1>", status_code=404)
    nom = html.escape(str(client["nom"]))
    prenom = html.escape(str(client["prenom"]))
    email = html.escape(str(client["email"]))
    telephone = html.escape(str(client["telephone"] or ""))
    return f"""
    <html><body>
      <h1>Fiche client</h1>
      <p>Nom : {nom}</p>
      <p>Prénom : {prenom}</p>
      <p>Email : {email}</p>
      <p>Téléphone : {telephone}</p>
    </body></html>
    """


@app.post("/clients", status_code=201)
def creer_client(donnees: ClientIn, user: dict = Depends(gestionnaire_ou_admin)):
    id_client = depot.creer_client(
        donnees.nom, donnees.prenom, donnees.email, donnees.telephone, user["role"]
    )
    return {"id": id_client}


@app.put("/clients/{id_client}")
def modifier_client(
    donnees: ClientIn,
    id_client: int = Path(gt=0),
    user: dict = Depends(gestionnaire_ou_admin),
):
    depot.modifier_client(
        id_client, donnees.nom, donnees.prenom, donnees.email, donnees.telephone, user["role"]
    )
    return {"message": "Client modifié"}


@app.delete("/clients/{id_client}", status_code=204)
def supprimer_client(id_client: int = Path(gt=0), user: dict = Depends(admin_seul)):
    depot.supprimer_client(id_client, user["role"])


# ---------- Comptes et transactions ----------
@app.get("/comptes")
def comptes(user: dict = Depends(tous_roles)):
    return [appliquer_masque(c, user) for c in depot.lister_comptes(user["role"])]


@app.get("/comptes/{id_compte}")
def un_compte(id_compte: int = Path(gt=0), user: dict = Depends(tous_roles)):
    compte = depot.trouver_compte(id_compte, user["role"])
    if not compte:
        return JSONResponse(status_code=404, content={"message": "Compte introuvable"})
    return appliquer_masque(compte, user)


@app.get("/transactions")
def transactions(
    compte_id: Optional[int] = Query(default=None, gt=0),
    user: dict = Depends(tous_roles),
):
    return depot.lister_transactions(compte_id, user["role"])


@app.post("/virements", status_code=201)
def faire_virement(donnees: VirementIn, user: dict = Depends(gestionnaire_ou_admin)):
    depot.virement(
        donnees.source, donnees.destination, donnees.montant, user["role"]
    )
    return {"message": "Virement effectué"}
