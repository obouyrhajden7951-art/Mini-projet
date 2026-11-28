"""Étape 4 : menu CLI pour tester les deux implémentations.

Ce fichier ne contient aucune requête SQL : il utilise uniquement
l'interface BaseDAO. Le même menu fonctionne donc avec SQLite et MySQL.
"""
import os

from dao_base import DAOError
from models import Produit, Client
from sqlite_dao import SQLiteDAO


def choisir_dao():
    """Demande la base à utiliser et retourne l'objet DAO correspondant.

    Retourne None si la connexion échoue (le programme s'arrête alors
    proprement au lieu de planter).
    """
    print("=== Boutique ===")
    print("1. SQLite (boutique.db)")
    print("2. MySQL")
    choix = input("Base à utiliser : ").strip()
    try:
        if choix == "2":
            # Import ici : si mysql-connector n'est pas installé, SQLite
            # reste utilisable (le module n'est chargé que si on le choisit).
            from mysql_dao import MySQLDAO
            # Paramètres de connexion lus dans les variables d'environnement,
            # avec des valeurs par défaut adaptées à XAMPP. Cela évite
            # d'écrire un mot de passe en clair dans le code.
            return MySQLDAO(
                host=os.getenv("MYSQL_HOST", "localhost"),
                port=int(os.getenv("MYSQL_PORT", "3306")),
                user=os.getenv("MYSQL_USER", "root"),
                password=os.getenv("MYSQL_PASSWORD", ""),
                database=os.getenv("MYSQL_DB", "boutique"),
            )
        # Tout autre choix : SQLite par défaut.
        return SQLiteDAO("boutique.db")
    except ImportError:
        print("Module mysql-connector-python manquant : pip install mysql-connector-python")
    except DAOError as e:
        # Ex. : serveur MySQL éteint -> message clair pour l'utilisateur.
        print(f"[ERREUR] {e}")
    return None


def lire_prix(message):
    """Lit un prix au clavier. Retourne None si la saisie est invalide."""
    try:
        # replace : accepte "12,5" (virgule) en plus de "12.5".
        prix = float(input(message).replace(",", "."))
        if prix < 0:
            raise ValueError  # un prix négatif est refusé aussi
        return prix
    except ValueError:
        print("Prix invalide.")
        return None


def afficher(liste):
    """Affiche une liste d'objets (via leur __str__) ou un message si vide."""
    if not liste:
        print("(aucun résultat)")
    for o in liste:
        print(" ", o)


def menu(dao):
    """Boucle principale : affiche le menu et exécute l'action choisie."""
    actions = """
1. Ajouter un produit        5. Lister les clients
2. Lister les produits       6. Rechercher un client par email
3. Modifier le prix          0. Quitter
4. Ajouter un client
"""
    while True:
        print(actions)
        choix = input("> ").strip()
        # Une erreur de base de données n'arrête pas le programme :
        # elle est affichée, puis le menu continue.
        try:
            if choix == "1":
                nom = input("Nom : ").strip()
                prix = lire_prix("Prix : ")
                if nom and prix is not None:
                    print("Ajouté :", dao.ajouter_produit(Produit(nom, prix)))
            elif choix == "2":
                afficher(dao.lister_produits())
            elif choix == "3":
                try:
                    id_p = int(input("ID du produit : "))
                except ValueError:
                    print("ID invalide.")
                    continue  # retour au menu
                prix = lire_prix("Nouveau prix : ")
                if prix is not None:
                    ok = dao.modifier_prix_produit(id_p, prix)
                    print("Prix modifié." if ok else "Produit introuvable.")
            elif choix == "4":
                nom = input("Nom : ").strip()
                email = input("Email : ").strip()
                # Validation minimale de l'email avant d'appeler la base.
                if nom and "@" in email:
                    print("Ajouté :", dao.ajouter_client(Client(nom, email)))
                else:
                    print("Nom ou email invalide.")
            elif choix == "5":
                afficher(dao.lister_clients())
            elif choix == "6":
                c = dao.rechercher_client_par_email(input("Email : ").strip())
                print(c if c else "Client introuvable.")
            elif choix == "0":
                break
            else:
                print("Choix inconnu.")
        except DAOError as e:
            print(f"[ERREUR] {e}")


if __name__ == "__main__":
    dao = choisir_dao()
    if dao:
        try:
            menu(dao)
        finally:
            # Garantit la fermeture de la connexion, même en cas d'erreur
            # ou d'interruption (Ctrl+C).
            dao.fermer()
