"""Étape 1 : classes métier.

Ces classes représentent les entités manipulées par l'application.
Elles ne dépendent d'aucune base de données : ce sont de simples
objets Python, réutilisables avec SQLite comme avec MySQL.
"""


class Produit:
    """Représente un produit vendu dans la boutique."""

    def __init__(self, nom, prix, id=None):
        # L'id vaut None tant que le produit n'est pas enregistré en base :
        # c'est la base qui le génère (AUTO_INCREMENT) lors de l'insertion.
        self.id = id
        self.nom = nom
        # Conversion en float pour accepter "12", "12.5" ou un nombre.
        self.prix = float(prix)

    def __str__(self):
        # Affichage lisible, utilisé par print() dans le menu.
        return f"[Produit #{self.id}] {self.nom} - {self.prix:.2f} MAD"


class Client:
    """Représente un client de la boutique."""

    def __init__(self, nom, email, id=None):
        self.id = id          # None tant que le client n'est pas en base
        self.nom = nom
        self.email = email    # unique : sert de clé de recherche

    def __str__(self):
        return f"[Client #{self.id}] {self.nom} <{self.email}>"
