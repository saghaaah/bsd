"""Résolution des trois challenges du TP3, groupe 45.

Comme pour le TP2, seules les DONNÉES du sujet sont écrites ici (clés, nombres
chiffrés, empreinte cible). Les trois flags sont recalculés à chaque exécution
par rsa.py et hashing.py ; aucune réponse n'est codée en dur.
"""

from challenges import format_flag
from hashing import bruteforce_sha256
from rsa import (crack_public_key, decrypt_number, decrypt_numbers, encrypt_word,
                 factorize, parse_numbers)
from utils import index_to_letter

# --- Données du sujet (groupe 45) ---
FLAG1_N = 7373
FLAG1_D = 5891
FLAG1_CIPHERTEXT = "475 2048 888 6196 6196 6111 4592 1160"

FLAG2_N = 2987
FLAG2_E = 11
FLAG2_CIPHERTEXT = "641 2011 914 914 1657 1475 1848 641"

BONUS_TARGET_HASH = "52eb1e686eae5bc3b2b29d34b96fbb886425cd9f2ae1b5b08c2709d3699ecd8c"


def _title(text: str) -> None:
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)


def _print_letter_table(numbers, d: int, n: int) -> str:
    """Affiche « nombre chiffré -> valeur déchiffrée -> lettre » et retourne le mot."""
    letters = []
    for cipher_number in numbers:
        plain = decrypt_number(cipher_number, d, n)
        letter = index_to_letter(plain)
        letters.append(letter)
        print(f"  {cipher_number:>6} ^ {d} mod {n} = {plain:>2}  ->  {letter}")
    return "".join(letters)


def solve_flag1() -> str:
    """Flag 1 : déchiffrement avec la clé privée (n, d) donnée."""
    _title("FLAG 1 - RSA avec clé privée")
    numbers = parse_numbers(FLAG1_CIPHERTEXT)
    print(f"Clé privée (n, d) = ({FLAG1_N}, {FLAG1_D}) ; {len(numbers)} nombres chiffrés")
    word = _print_letter_table(numbers, FLAG1_D, FLAG1_N)
    if word != decrypt_numbers(numbers, FLAG1_D, FLAG1_N):
        raise RuntimeError("Incohérence entre le tableau détaillé et decrypt_numbers.")
    print(f"Mot obtenu : {word}   ({len(word)} lettres)")
    print(f"FLAG 1 : {word}   ou   {format_flag(word)}")
    return word


def solve_flag2() -> str:
    """Flag 2 : casse de RSA avec la clé publique (n, e) seule."""
    _title("FLAG 2 - Casse de RSA avec la clé publique seulement")
    print(f"Clé publique (n, e) = ({FLAG2_N}, {FLAG2_E})")
    p, q = factorize(FLAG2_N)
    print(f"1) Factorisation de n par essais de diviseurs : n = {p} x {q}")
    keys = crack_public_key(FLAG2_N, FLAG2_E)
    print(f"2) p = {keys.p}, q = {keys.q}")
    print(f"3) phi(n) = ({keys.p} - 1) x ({keys.q} - 1) = {keys.phi}")
    print(f"4) d par essais successifs : d = {keys.d}  "
          f"(contrôle : e x d mod phi = {(keys.e * keys.d) % keys.phi})")
    numbers = parse_numbers(FLAG2_CIPHERTEXT)
    print(f"5) Déchiffrement des {len(numbers)} nombres avec (n, d) = ({keys.n}, {keys.d}) :")
    word = _print_letter_table(numbers, keys.d, keys.n)
    print(f"6) Conversion en lettres : {word}")
    # contrôle : rechiffrer le mot avec la clé publique doit redonner les nombres d'origine
    rechiffre = encrypt_word(word, FLAG2_E, FLAG2_N)
    print(f"Vérification (rechiffrement avec la clé publique) : {rechiffre == numbers}")
    print(f"FLAG 2 : {word}   ou   {format_flag(word)}")
    return word


def solve_bonus() -> str:
    """Bonus : recherche exhaustive d'un mot de passe de 4 majuscules."""
    _title("BONUS - Recherche exhaustive SHA-256 (4 majuscules)")
    print(f"Empreinte cible : {BONUS_TARGET_HASH}")
    print("Recherche dans l'ordre AAAA, AAAB, AAAC ... ZZZZ")
    result = bruteforce_sha256(BONUS_TARGET_HASH)
    if result.password is None:
        raise RuntimeError("Aucun mot de passe de 4 majuscules ne correspond à l'empreinte.")
    print(f"Mot de passe trouvé : {result.password}")
    print(f"Essais : {result.attempts} | temps d'exécution : {result.elapsed_seconds:.3f} s")
    print(f"FLAG BONUS : {result.password}   ou   {format_flag(result.password)}")
    return result.password


def solve_tp3_group45() -> dict:
    """Résout les trois challenges du TP3 et retourne les flags trouvés."""
    flags = {"flag1": solve_flag1(), "flag2": solve_flag2(), "bonus": solve_bonus()}
    _title("RÉCAPITULATIF TP3 - groupe 45")
    print(f"Flag RSA (clé privée)        : {flags['flag1']}")
    print(f"Flag casse RSA (clé publique): {flags['flag2']}")
    print(f"Flag bonus (SHA-256)         : {flags['bonus']}")
    return flags
