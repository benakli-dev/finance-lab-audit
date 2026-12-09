import html
import traceback

from fastapi import Body, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

import config
import depot

app = FastAPI(title="Finance Lab API", debug=config.DEBUG)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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


# ---------- Authentification ----------
@app.post("/login")
def login(donnees: dict = Body(...)):
    utilisateur = depot.trouver_utilisateur(donnees["login"], donnees["mot_de_passe"])
    if not utilisateur:
        return JSONResponse(status_code=401, content={"message": "Identifiants incorrects"})
    return {"message": "Bienvenue " + utilisateur["login"], "utilisateur": utilisateur}


@app.post("/inscription", status_code=201)
def inscription(donnees: dict = Body(...)):
    id_user = depot.creer_utilisateur(
        donnees["login"], donnees["mot_de_passe"], donnees.get("role", "lecteur")
    )
    return {"id": id_user}


@app.get("/utilisateurs")
def utilisateurs():
    return depot.lister_utilisateurs()


# ---------- Clients ----------
@app.get("/clients")
def clients(nom: str = None):
    return depot.lister_clients(nom)


@app.get("/clients/{id_client}")
def un_client(id_client: str):
    client = depot.trouver_client(id_client)
    if not client:
        return JSONResponse(status_code=404, content={"message": "Client introuvable"})
    return client


@app.get("/clients/{id_client}/fiche", response_class=HTMLResponse)
def fiche_client(id_client: str):
    client = depot.trouver_client(id_client)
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
def creer_client(donnees: dict = Body(...)):
    id_client = depot.creer_client(
        donnees["nom"], donnees["prenom"], donnees["email"], donnees.get("telephone", "")
    )
    return {"id": id_client}


@app.put("/clients/{id_client}")
def modifier_client(id_client: str, donnees: dict = Body(...)):
    depot.modifier_client(
        id_client, donnees["nom"], donnees["prenom"], donnees["email"], donnees.get("telephone", "")
    )
    return {"message": "Client modifié"}


@app.delete("/clients/{id_client}", status_code=204)
def supprimer_client(id_client: str):
    depot.supprimer_client(id_client)


# ---------- Comptes et transactions ----------
@app.get("/comptes")
def comptes():
    return depot.lister_comptes()


@app.get("/comptes/{id_compte}")
def un_compte(id_compte: str):
    compte = depot.trouver_compte(id_compte)
    if not compte:
        return JSONResponse(status_code=404, content={"message": "Compte introuvable"})
    return compte


@app.get("/transactions")
def transactions(compte_id: str = None):
    return depot.lister_transactions(compte_id)


@app.post("/virements", status_code=201)
def faire_virement(donnees: dict = Body(...)):
    depot.virement(donnees["source"], donnees["destination"], donnees["montant"])
    return {"message": "Virement effectué"}
