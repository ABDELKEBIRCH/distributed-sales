import sqlite3
from datetime import datetime
from typing import List, Dict, Any

DB_PATH = "ventes.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS magasins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS ventes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    magasin_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    FOREIGN KEY(magasin_id) REFERENCES magasins(id)
);

CREATE TABLE IF NOT EXISTS vente_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vente_id INTEGER NOT NULL,
    produit TEXT NOT NULL,
    quantite INTEGER NOT NULL,
    prix_unitaire REAL NOT NULL,
    FOREIGN KEY(vente_id) REFERENCES ventes(id)
);
"""

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)
        conn.commit()

def get_magasin_id(conn, nom_magasin: str) -> int:
    cur = conn.execute("SELECT id FROM magasins WHERE nom = ?", (nom_magasin,))
    row = cur.fetchone()
    if row:
        return row[0]
    cur = conn.execute("INSERT INTO magasins (nom) VALUES (?)", (nom_magasin,))
    return cur.lastrowid

def insert_vente(nom_magasin: str, ventes: List[Dict[str, Any]]):
    with sqlite3.connect(DB_PATH) as conn:
        magasin_id = get_magasin_id(conn, nom_magasin)
        cur = conn.execute(
            "INSERT INTO ventes (magasin_id, date) VALUES (?, ?)",
            (magasin_id, datetime.now().isoformat())
        )
        vente_id = cur.lastrowid
        for item in ventes:
            conn.execute(
                "INSERT INTO vente_items (vente_id, produit, quantite, prix_unitaire) VALUES (?, ?, ?, ?)",
                (vente_id, item["produit"], item["quantité"], item["prix_unitaire"])
            )
        conn.commit()

def fetch_all():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("""
            SELECT m.nom AS magasin, v.date, i.produit, i.quantite, i.prix_unitaire
            FROM ventes v
            JOIN magasins m ON v.magasin_id = m.id
            JOIN vente_items i ON i.vente_id = v.id
            ORDER BY v.date DESC
        """)
        return [dict(r) for r in cur.fetchall()]
def total_ventes():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""
            SELECT SUM(i.quantite * i.prix_unitaire) FROM vente_items i
        """)
        total = cur.fetchone()[0]
        return total or 0

def ventes_par_magasin():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("""
            SELECT m.nom AS magasin, SUM(i.quantite * i.prix_unitaire) AS total
            FROM ventes v
            JOIN magasins m ON v.magasin_id = m.id
            JOIN vente_items i ON i.vente_id = v.id
            GROUP BY m.nom
        """)
        return [dict(r) for r in cur.fetchall()]

def meilleur_magasin():
    data = ventes_par_magasin()
    if not data:
        return None
    meilleur = max(data, key=lambda x: x["total"])
    return meilleur

def meilleur_produit():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("""
            SELECT i.produit, SUM(i.quantite) AS total_quantite
            FROM vente_items i
            GROUP BY i.produit
            ORDER BY total_quantite DESC
            LIMIT 1
        """)
        row = cur.fetchone()
        return dict(row) if row else None

def croissance_par_jour():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("""
            SELECT substr(v.date, 1, 10) AS jour,
                   SUM(i.quantite * i.prix_unitaire) AS total_ventes
            FROM ventes v
            JOIN vente_items i ON v.id = i.vente_id
            GROUP BY jour
            ORDER BY jour ASC
        """)
        return [dict(r) for r in cur.fetchall()]
