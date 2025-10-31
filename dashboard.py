from flask import Flask, render_template
import xmlrpc.client

app = Flask(__name__)

def fetch_data():
   
    try:
     
        with xmlrpc.client.ServerProxy("http://localhost:8000/", allow_none=True) as server:
            total = server.get_total_ventes()
            ventes_magasin = server.get_ventes_par_magasin()
            meilleur_magasin = server.get_meilleur_magasin()
            meilleur_produit = server.get_meilleur_produit()
            croissance = server.get_croissance_par_jour()
    except Exception as e:
        print("Erreur XML-RPC:", e)
        # بيانات مؤقتة إذا السيرفر ما خدمش
        total = {"total_ventes": 0}
        ventes_magasin = {"ventes_par_magasin": []}
        meilleur_magasin = {"meilleur_magasin": {"magasin": "-", "total": 0}}
        meilleur_produit = {"meilleur_produit": {"produit": "-", "total_quantite": 0}}
        croissance = {"croissance": []}

    return total, ventes_magasin, meilleur_magasin, meilleur_produit, croissance

@app.route("/")
def index():
    total, ventes_magasin, meilleur_magasin, meilleur_produit, croissance = fetch_data()

    # طباعة في console للتأكد
    print("Total:", total)
    print("Ventes magasin:", ventes_magasin)
    print("Meilleur magasin:", meilleur_magasin)
    print("Meilleur produit:", meilleur_produit)
    print("Croissance:", croissance)

    return render_template(
        "dashboard.html",
        total=total["total_ventes"],
        ventes_magasin=ventes_magasin["ventes_par_magasin"],
        meilleur_magasin=meilleur_magasin["meilleur_magasin"],
        meilleur_produit=meilleur_produit["meilleur_produit"],
        croissance=croissance["croissance"]
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)
