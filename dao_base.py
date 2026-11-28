"""Interface commune aux deux implémentations (SQLite / MySQL).

Principe du pattern DAO (Data Access Object) : toute la logique d'accès
aux données est isolée dans une classe dédiée. Le reste du programme
(main.py) n'appelle que les méthodes ci-dessous, sans savoir quelle base
est utilisée. Changer de base revient à changer d'objet DAO.
"""
from abc import ABC, abstractmethod


class DAOError(Exception):
    """Erreur unique remontée à l'application.

    Chaque DAO convertit les exceptions propres à son pilote
    (sqlite3.Error, mysql.connector.Error) en DAOError. Ainsi main.py
    n'a qu'un seul type d'erreur à intercepter, quelle que soit la base.
    """


class BaseDAO(ABC):
    """Contrat que SQLiteDAO et MySQLDAO doivent respecter.

    Une classe abstraite ne peut pas être instanciée directement, et une
    sous-classe qui oublie une méthode @abstractmethod lève une erreur :
    cela garantit l'interface identique demandée par l'énoncé.
    """

    # --- Produits ---
    @abstractmethod
    def ajouter_produit(self, produit): ...

    @abstractmethod
    def lister_produits(self): ...

    @abstractmethod
    def modifier_prix_produit(self, id_produit, nouveau_prix): ...

    # --- Clients ---
    @abstractmethod
    def ajouter_client(self, client): ...

    @abstractmethod
    def lister_clients(self): ...

    @abstractmethod
    def rechercher_client_par_email(self, email): ...

    # --- Connexion ---
    @abstractmethod
    def fermer(self): ...
