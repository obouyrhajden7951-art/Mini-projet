"""Étape 2 : DAO SQLite (base embarquée, fichier boutique.db).

SQLite ne nécessite aucun serveur : la base est un simple fichier local,
créé automatiquement à la première connexion.
"""
import sqlite3

from dao_base import BaseDAO, DAOError
from models import Produit, Client


class SQLiteDAO(BaseDAO):
    def __init__(self, chemin="boutique.db"):
        try:
            # Ouvre (ou crée) le fichier de base de données.
            self.conn = sqlite3.connect(chemin)
            self._creer_tables()
        except sqlite3.Error as e:
            # On "traduit" l'erreur du pilote en DAOError (cf. dao_base.py).
            raise DAOError(f"Impossible d'ouvrir la base SQLite : {e}") from e

    def _creer_tables(self):
        """Crée les tables si elles n'existent pas encore."""
        # "with self.conn" : valide (commit) à la fin du bloc, ou annule
        # (rollback) si une exception survient.
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS produit (
                    id   INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom  TEXT NOT NULL,
                    prix REAL NOT NULL CHECK (prix >= 0)  -- pas de prix négatif
                )""")
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS client (
                    id    INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom   TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE            -- un email = un client
                )""")

    def _executer(self, sql, params=()):
        """Exécute une requête et centralise la gestion des erreurs.

        Toutes les méthodes publiques passent par ici : le try/except
        n'est écrit qu'une seule fois.
        """
        try:
            with self.conn:  # commit / rollback automatique
                return self.conn.execute(sql, params)
        except sqlite3.IntegrityError as e:
            # Contrainte violée : email déjà utilisé, prix négatif...
            raise DAOError(f"Contrainte violée : {e}") from e
        except sqlite3.Error as e:
            raise DAOError(f"Erreur SQLite : {e}") from e

    # ------------------------------------------------------------------
    # Produits
    # ------------------------------------------------------------------
    def ajouter_produit(self, produit):
        # Les "?" sont des paramètres : les valeurs ne sont jamais collées
        # dans la chaîne SQL, ce qui protège contre l'injection SQL.
        cur = self._executer("INSERT INTO produit (nom, prix) VALUES (?, ?)",
                             (produit.nom, produit.prix))
        # lastrowid = id généré par la base ; on le renseigne dans l'objet.
        produit.id = cur.lastrowid
        return produit

    def lister_produits(self):
        cur = self._executer("SELECT id, nom, prix FROM produit ORDER BY id")
        # Chaque ligne (tuple) est convertie en objet Produit.
        return [Produit(nom, prix, id) for id, nom, prix in cur.fetchall()]

    def modifier_prix_produit(self, id_produit, nouveau_prix):
        cur = self._executer("UPDATE produit SET prix = ? WHERE id = ?",
                             (nouveau_prix, id_produit))
        # rowcount = nombre de lignes modifiées : 0 si l'id n'existe pas.
        return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Clients
    # ------------------------------------------------------------------
    def ajouter_client(self, client):
        cur = self._executer("INSERT INTO client (nom, email) VALUES (?, ?)",
                             (client.nom, client.email))
        client.id = cur.lastrowid
        return client

    def lister_clients(self):
        cur = self._executer("SELECT id, nom, email FROM client ORDER BY id")
        return [Client(nom, email, id) for id, nom, email in cur.fetchall()]

    def rechercher_client_par_email(self, email):
        cur = self._executer("SELECT id, nom, email FROM client WHERE email = ?",
                             (email,))
        row = cur.fetchone()  # une seule ligne possible (email UNIQUE)
        # Retourne None si aucun client ne correspond.
        return Client(row[1], row[2], row[0]) if row else None

    def fermer(self):
        """Ferme la connexion au fichier de base."""
        self.conn.close()
