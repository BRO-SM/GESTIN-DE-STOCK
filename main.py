import sys
import io
import os
import locale

# Correction des problèmes d'encodage sur Windows
if sys.platform == "win32":
    # Définir la locale pour l'arabe
    try:
        locale.setlocale(locale.LC_ALL, 'ar_MA.UTF-8')
    except:
        pass

    # Correction si stdout/stderr = None
    if sys.stdout is None:
        sys.stdout = io.TextIOWrapper(io.BytesIO(), encoding='utf-8')
    else:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    if sys.stderr is None:
        sys.stderr = io.TextIOWrapper(io.BytesIO(), encoding='utf-8')
    else:
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import database.db as db
from dachbord import Dachbord
from login import Login

DEV_MODE = False  # Mettre à TRUE pour le mode développement


def afficher_dashboard(donnees_utilisateur=None):
    """Afficher le tableau de bord (appelable depuis la vue de connexion)."""
    try:
        db.init_db()
        Dachbord()
    except Exception as e:
        print(f"Erreur d'affichage du tableau de bord: {e}")
        import traceback
        traceback.print_exc()


def main():
    try:
        db.init_db()

        if DEV_MODE:
            # Lancer le dashboard directement en mode dev
            Dachbord()
        else:
            # Lancer la vue de connexion et passer le callback
            Login(on_success=afficher_dashboard)

    except Exception as e:
        print(f"Erreur au démarrage de l'application: {e}")
        import traceback
        traceback.print_exc()
        input("Appuyez sur Entrée pour quitter...")

if __name__ == "__main__":
    main()