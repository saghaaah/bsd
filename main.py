"""CryptoBox — outil Vigenère (TP2, challenge 1) : menu en terminal.

Usage :
    python main.py               # menu interactif
    python main.py --challenges  # résout directement les challenges du groupe 45
"""

import argparse
import sys

from challenges import solve_group45
from cracker import (METHOD_CHI2, METHOD_FREQUENCY, crack_unknown_length,
                     crack_vigenere, print_crack_report)
from partie3_interro import cli as partie3
from utils import read_text_file
from vigenere import vigenere_decrypt, vigenere_encrypt

MENU = """
========== CryptoBox — Vigenère ==========
 1. Chiffrer un texte
 2. Déchiffrer un texte avec une clé
 3. Casser Vigenère (longueur de clé connue)
 4. Casser Vigenère (longueur de clé inconnue)
 5. Résoudre automatiquement les challenges du groupe 45
 6. Identifier le coupable (partie 3, interro)
 7. Quitter
==========================================
"""


def ask_text(prompt: str = "Texte") -> str:
    """Demande un texte : chemin de fichier, ou saisie multiligne (ligne vide = fin)."""
    path = input(f"{prompt} — chemin d'un fichier (Entrée pour saisir le texte) : ").strip()
    if path:
        return read_text_file(path)
    print("Saisissez le texte, terminez par une ligne vide :")
    lines = []
    while True:
        line = input()
        if not line:
            break
        lines.append(line)
    text = "\n".join(lines)
    if not text.strip():
        raise ValueError("Le texte ne peut pas être vide.")
    return text


def ask_int(prompt: str, default: int = None) -> int:
    """Demande un entier ; accepte une valeur par défaut avec Entrée."""
    raw = input(prompt).strip()
    if not raw and default is not None:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f"« {raw} » n'est pas un entier valide.") from None


def ask_method() -> str:
    """Choix de la méthode de cassage (méthode du TP par défaut)."""
    choice = input("Méthode : [1] lettre la plus fréquente = E (TP, défaut)  "
                   "[2] khi-deux (amélioration) : ").strip()
    return METHOD_CHI2 if choice == "2" else METHOD_FREQUENCY


def action_encrypt() -> None:
    text = ask_text("Texte à chiffrer")
    key = input("Clé : ")
    print("\nTexte chiffré :\n" + vigenere_encrypt(text, key))


def action_decrypt() -> None:
    text = ask_text("Texte à déchiffrer")
    key = input("Clé : ")
    print("\nTexte déchiffré :\n" + vigenere_decrypt(text, key))


def action_crack_known() -> None:
    text = ask_text("Texte chiffré")
    length = ask_int("Longueur de la clé : ")
    method = ask_method()
    print_crack_report(crack_vigenere(text, length, method))


def action_crack_unknown() -> None:
    text = ask_text("Texte chiffré")
    min_length = ask_int("Longueur minimale [2] : ", default=2)
    max_length = ask_int("Longueur maximale [10] : ", default=10)
    method = ask_method()
    results = crack_unknown_length(text, min_length, max_length, method)
    choice = input("\nAfficher le texte complet pour quelle longueur ? "
                   "(Entrée = aucune) : ").strip()
    if choice:
        wanted = int(choice)
        for result in results:
            if result.key_length == wanted:
                print_crack_report(result)
                break
        else:
            print(f"Longueur {wanted} non testée.")


def action_interro() -> None:
    parser = argparse.ArgumentParser()
    partie3.ajouter_commande(parser.add_subparsers())
    partie3.executer(parser.parse_args(["interro"]))


ACTIONS = {
    "1": action_encrypt,
    "2": action_decrypt,
    "3": action_crack_known,
    "4": action_crack_unknown,
    "5": solve_group45,
    "6": action_interro,
}


def run_menu() -> None:
    """Boucle principale du menu ; les erreurs de saisie n'arrêtent pas le programme."""
    while True:
        print(MENU)
        try:
            choice = input("Votre choix : ").strip()
        except EOFError:
            return
        if choice == "7":
            print("Au revoir.")
            return
        action = ACTIONS.get(choice)
        if action is None:
            print("Choix invalide : entrez un nombre de 1 à 7.")
            continue
        try:
            action()
        except (ValueError, FileNotFoundError, RuntimeError, ImportError) as error:
            print(f"Erreur : {error}")
        except EOFError:
            return


def main() -> int:
    parser = argparse.ArgumentParser(description="CryptoBox — Vigenère (TP2).")
    parser.add_argument("--challenges", action="store_true",
                        help="résout directement les challenges du groupe 45")
    args = parser.parse_args()
    if args.challenges:
        solve_group45()
    else:
        run_menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())
