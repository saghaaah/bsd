"""Menu TP2 : Vigenère (fonctionnalités inchangées, déplacées depuis main.py)."""

from challenges import solve_group45
from cracker import (METHOD_CHI2, METHOD_FREQUENCY, crack_unknown_length,
                     crack_vigenere, print_crack_report)
from ui import ask_int, ask_text, run_menu
from vigenere import vigenere_decrypt, vigenere_encrypt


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
    length = ask_int("Longueur de la clé")
    method = ask_method()
    print_crack_report(crack_vigenere(text, length, method))


def action_crack_unknown() -> None:
    text = ask_text("Texte chiffré")
    min_length = ask_int("Longueur minimale", default=2)
    max_length = ask_int("Longueur maximale", default=10)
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


def run_tp2_menu() -> None:
    run_menu("TP2 - VIGENERE", "chiffrer, déchiffrer, casser", [
        ("Chiffrer un texte", action_encrypt),
        ("Déchiffrer un texte avec une clé", action_decrypt),
        ("Casser Vigenère (longueur de clé connue)", action_crack_known),
        ("Casser Vigenère (longueur de clé inconnue)", action_crack_unknown),
        ("Résoudre les challenges du groupe 45 (TP2)", solve_group45),
    ])
