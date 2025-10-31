from xmlrpc.server import SimpleXMLRPCServer
from socketserver import ThreadingMixIn
from db import (
    init_db, insert_vente, fetch_all,
    total_ventes, ventes_par_magasin,
    meilleur_magasin, meilleur_produit, croissance_par_jour
)

HOST = "localhost"
PORT = 8000



class ThreadedServer(ThreadingMixIn, SimpleXMLRPCServer):
    pass



def envoyer_ventes(nom_magasin, ventes):
    try:
        insert_vente(nom_magasin, ventes)
        return {"status": "success", "message": f"Données reçues de {nom_magasin}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def get_all_ventes():
    try:
        data = fetch_all()
        return {"status": "success", "data": data}
    except Exception as e:
        return {"status": "error", "message": str(e)}



def get_total_ventes():
    return {"total_ventes": total_ventes()}


def get_ventes_par_magasin():
    return {"ventes_par_magasin": ventes_par_magasin()}


def get_meilleur_magasin():
    return {"meilleur_magasin": meilleur_magasin()}


def get_meilleur_produit():
    return {"meilleur_produit": meilleur_produit()}


def get_croissance_par_jour():
    return {"croissance": croissance_par_jour()}



if __name__ == "__main__":
    init_db()
    server = ThreadedServer((HOST, PORT), allow_none=True)

    server.register_introspection_functions()

    server.register_function(envoyer_ventes, "envoyer_ventes")
    server.register_function(get_all_ventes, "get_all_ventes")
    server.register_function(get_total_ventes, "get_total_ventes")
    server.register_function(get_ventes_par_magasin, "get_ventes_par_magasin")
    server.register_function(get_meilleur_magasin, "get_meilleur_magasin")
    server.register_function(get_meilleur_produit, "get_meilleur_produit")
    server.register_function(get_croissance_par_jour, "get_croissance_par_jour")

    print(f" Serveur RPC lancé sur {HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(" Serveur arrêté.")

