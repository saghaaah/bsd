"""CryptoBox - outil de cryptographie en terminal (TP1 à TP3).

Usage :
    python main.py                   # menu interactif
    python main.py --challenges      # challenges du groupe 45, TP2 (Vigenère)
    python main.py --challenges-tp3  # challenges du groupe 45, TP3 (RSA, SHA-256)
"""

import argparse
import sys

from challenges_tp3 import solve_tp3_group45
from menu_hash import run_hash_menu
from menu_rsa import run_rsa_menu
from menu_tp2 import run_tp2_menu
from ui import run_menu


def run_main_menu() -> None:
    """Menu principal : une section par TP."""
    try:
        run_menu("CRYPTOBOX", "TP2 Vigenère | TP3 RSA jouet et SHA-256", [
            ("TP2 - Vigenère : chiffrer, déchiffrer, casser", run_tp2_menu),
            ("TP3 - RSA jouet : clés, chiffrement, casse", run_rsa_menu),
            ("TP3 - Empreintes SHA-256 : texte, fichiers, bonus", run_hash_menu),
            ("TP3 - Résoudre automatiquement les challenges du groupe 45",
             solve_tp3_group45),
        ], back_label="Quitter")
    except (EOFError, KeyboardInterrupt):
        print()
    print("Au revoir.")


def main() -> int:
    parser = argparse.ArgumentParser(description="CryptoBox - TP2 (Vigenère) et TP3 (RSA, SHA-256).")
    parser.add_argument("--challenges", action="store_true",
                        help="résout directement les challenges du TP2, groupe 45")
    parser.add_argument("--challenges-tp3", action="store_true",
                        help="résout directement les challenges du TP3, groupe 45")
    args = parser.parse_args()
    if args.challenges:
        from challenges import solve_group45
        solve_group45()
    elif args.challenges_tp3:
        solve_tp3_group45()
    else:
        run_main_menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())
