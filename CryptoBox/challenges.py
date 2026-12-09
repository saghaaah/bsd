"""Résolution des trois challenges du groupe 45.

Aucun résultat n'est écrit dans le code : seules les DONNÉES du sujet
(clé et message court du challenge 1, longueur de clé du challenge 2,
chemins des fichiers de textes) sont fournies. Les flags sont calculés
par les fonctions de vigenere.py et cracker.py à chaque exécution.
"""

from pathlib import Path

from cracker import (METHOD_CHI2, METHOD_FREQUENCY, crack_unknown_length,
                     crack_vigenere, first_readable, print_crack_report)
from utils import normalize_text, read_text_file
from vigenere import vigenere_decrypt, vigenere_encrypt

DATA_DIR = Path(__file__).resolve().parent / "data"

# Données du sujet du groupe 45
CHALLENGE1_KEY = "DVTAJ"
CHALLENGE1_CIPHERTEXT = "KQJQTJRY"
CHALLENGE2_KEY_LENGTH = 6
CHALLENGE2_FILE = DATA_DIR / "challenge2.txt"
BONUS_FILE = DATA_DIR / "bonus.txt"


def format_flag(value: str) -> str:
    """Met la réponse au format BSD{...} accepté par le sujet."""
    return f"BSD{{{value}}}"


def roundtrip_ok(ciphertext: str, plaintext: str, key: str) -> bool:
    """Vérifie que rechiffrer le texte clair avec la clé redonne le chiffré."""
    return vigenere_encrypt(plaintext, key) == normalize_text(ciphertext)


def solve_challenge1() -> str:
    """Challenge 1 : déchiffrement direct avec la clé donnée."""
    print("=" * 70)
    print("CHALLENGE 1 — Flag Vigenère (partie A)")
    print("=" * 70)
    flag = vigenere_decrypt(CHALLENGE1_CIPHERTEXT, CHALLENGE1_KEY)
    print(f"Clé            : {CHALLENGE1_KEY}")
    print(f"Message chiffré: {CHALLENGE1_CIPHERTEXT}")
    print(f"Message clair  : {flag}  ({len(flag)} lettres)")
    print(f"Vérification (rechiffrement) : "
          f"{roundtrip_ok(CHALLENGE1_CIPHERTEXT, flag, CHALLENGE1_KEY)}")
    print(f"FLAG : {flag}   ou   {format_flag(flag)}")
    return flag


def solve_challenge2() -> str:
    """Challenge 2 : casseur avec longueur de clé connue (méthode du TP)."""
    print("\n" + "=" * 70)
    print(f"CHALLENGE 2 — Flag casseur (L = {CHALLENGE2_KEY_LENGTH})")
    print("=" * 70)
    ciphertext = read_text_file(str(CHALLENGE2_FILE))
    result = crack_vigenere(ciphertext, CHALLENGE2_KEY_LENGTH, METHOD_FREQUENCY)
    print_crack_report(result)

    # Contrôles de cohérence (hors méthode imposée)
    cross_check = crack_vigenere(ciphertext, CHALLENGE2_KEY_LENGTH, METHOD_CHI2)
    print("\n--- Vérifications ---")
    print(f"Rechiffrement du clair avec la clé = chiffré d'origine : "
          f"{roundtrip_ok(ciphertext, result.plaintext, result.key)}")
    print(f"Contre-vérification par la méthode khi-deux : clé {cross_check.key} "
          f"({'identique' if cross_check.key == result.key else 'DIFFÉRENTE'})")
    print(f"FLAG : {result.key}   ou   {format_flag(result.key)}")
    return result.key


def solve_bonus() -> str:
    """Bonus : longueur inconnue, essai de L = 2 à 10."""
    print("\n" + "=" * 70)
    print("BONUS — Longueur de clé inconnue (essai de L = 2 à 10)")
    print("=" * 70)
    ciphertext = read_text_file(str(BONUS_FILE))
    results = crack_unknown_length(ciphertext, 2, 10, METHOD_FREQUENCY)
    best = first_readable(results)
    if best is None:
        raise RuntimeError("Aucune longueur ne donne un texte lisible : "
                           "examinez les aperçus à la main.")
    print("\n--- Détail de la longueur retenue ---")
    print_crack_report(best)

    cross_check = crack_vigenere(ciphertext, best.key_length, METHOD_CHI2)
    print("\n--- Vérifications ---")
    print(f"Rechiffrement du clair avec la clé = chiffré d'origine : "
          f"{roundtrip_ok(ciphertext, best.plaintext, best.key)}")
    print(f"Contre-vérification par la méthode khi-deux : clé {cross_check.key} "
          f"({'identique' if cross_check.key == best.key else 'DIFFÉRENTE'})")
    print(f"FLAG BONUS : {best.key}   ou   {format_flag(best.key)}")
    return best.key


def solve_group45() -> dict:
    """Résout les trois challenges et retourne les flags trouvés."""
    flags = {
        "challenge1": solve_challenge1(),
        "challenge2": solve_challenge2(),
        "bonus": solve_bonus(),
    }
    print("\n" + "=" * 70)
    print("RÉCAPITULATIF — groupe 45")
    print("=" * 70)
    print(f"Flag Vigenère (étape 1) : {flags['challenge1']}")
    print(f"Flag casseur  (étape 2) : {flags['challenge2']}")
    print(f"Flag bonus              : {flags['bonus']}")
    return flags
