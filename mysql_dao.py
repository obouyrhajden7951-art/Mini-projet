"""Étape 3 : DAO MySQL (serveur distant, base `boutique`).

Contrairement à SQLite, MySQL fonctionne en mode client/serveur : il faut
un serveur démarré (ex. XAMPP) et des identifiants de connexion.
Prérequis : pip install mysql-connector-python
"""
import mysql.connector
from mysql.connector import Error as MySQLError, IntegrityError

from dao_base import BaseDAO, DAOError
from models import Produit, Client


class MySQLDAO(BaseDAO):
    def __init__(self, host="localhost", port=3306, user="root",
                 password="", database="boutique"):
        try:
            # 1) Première connexion SANS base choisie, uniquement pour pouvoir
            #    créer la base `boutique` si elle n'existe pas encore.
            #    connection_timeout évite de rester bloqué si le serveur
            #    est injoignable.
            tmp = mysql.connector.connect(host=host, port=port, user=user,
                                          password=password, connection_timeout=5)
            cur = tmp.cursor()
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` "
                        "CHARACTER SET utf8mb4")
            tmp.close()

            # 2) Vraie connexion, cette fois sur la base `boutique`.
            self.conn = mysql.connector.connect(host=host, port=port, user=user,
                                                password=password,
                                                database=database,
                                                connection_timeout=5)
            self._creer_tables()
        except MySQLError as e:
            # Serveur éteint, mauvais mot de passe, etc.
            raise DAOError(f"Base MySQL non accessible : {e}") from e

    def _creer_tables(self):
        """Crée les tables si elles n'existent pas (syntaxe MySQL)."""
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS produit (
                id   INT AUTO_INCREMENT PRIMARY KEY,
                nom  VARCHAR(100) NOT NULL,
                prix DECIMAL(10,2) NOT NULL CHECK (prix >= 0)
            )""")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS client (
                id    INT AUTO_INCREMENT PRIMARY KEY,
                nom   VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE
            )""")
        # Contrairement à SQLite (with self.conn), le commit est ici explicite.
        self.conn.commit()
        cur.close()

    def _executer(self, sql, params=(), lecture=False):
        """Exécute une requête, avec gestion centralisée des erreurs.

        lecture=True  -> SELECT : retourne toutes les lignes.
        lecture=False -> INSERT/UPDATE : retourne (dernier id, lignes touchées).
        """
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute(sql, params)
            if lecture:
                return cur.fetchall()
            self.conn.commit()  # valide la modification
            return cur.lastrowid, cur.rowcount
        except IntegrityError as e:
            self.conn.rollback()  # annule la transaction en échec
            raise DAOError(f"Contrainte violée : {e}") from e
        except MySQLError as e:
            self.conn.rollback()
            raise DAOError(f"Erreur MySQL : {e}") from e
        finally:
            # Le curseur est toujours fermé, même en cas d'erreur.
            if cur:
                cur.close()

    # ------------------------------------------------------------------
    # Produits
    # ------------------------------------------------------------------
    def ajouter_produit(self, produit):
        # Attention : MySQL utilise "%s" comme marqueur de paramètre
        # (et non "?" comme SQLite). C'est la principale différence de code.
        produit.id, _ = self._executer(
            "INSERT INTO produit (nom, prix) VALUES (%s, %s)",
            (produit.nom, produit.prix))
        return produit

    def lister_produits(self):
        rows = self._executer("SELECT id, nom, prix FROM produit ORDER BY id",
                              lecture=True)
        return [Produit(nom, prix, id) for id, nom, prix in rows]

    def modifier_prix_produit(self, id_produit, nouveau_prix):
        _, n = self._executer("UPDATE produit SET prix = %s WHERE id = %s",
                              (nouveau_prix, id_produit))
        return n > 0  # False si aucun produit n'a cet id

    # ------------------------------------------------------------------
    # Clients
    # ------------------------------------------------------------------
    def ajouter_client(self, client):
        client.id, _ = self._executer(
            "INSERT INTO client (nom, email) VALUES (%s, %s)",
            (client.nom, client.email))
        return client

    def lister_clients(self):
        rows = self._executer("SELECT id, nom, email FROM client ORDER BY id",
                              lecture=True)
        return [Client(nom, email, id) for id, nom, email in rows]

    def rechercher_client_par_email(self, email):
        rows = self._executer(
            "SELECT id, nom, email FROM client WHERE email = %s",
            (email,), lecture=True)
        return Client(rows[0][1], rows[0][2], rows[0][0]) if rows else None

    def fermer(self):
        """Ferme la connexion au serveur MySQL."""
        self.conn.close()
