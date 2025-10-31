import xmlrpc.client

server = xmlrpc.client.ServerProxy("http://localhost:8000/")

ventes = [
    {"produit": "Café", "quantité": 20, "prix_unitaire": 10},
    {"produit": "Thé", "quantité": 15, "prix_unitaire": 8}
]

response = server.envoyer_ventes("Café Atlas", ventes)
print(response)
