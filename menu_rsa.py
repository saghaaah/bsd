"""Menu TP3 · partie A : RSA jouet.

La dernière paire de clés générée (ou cassée) est mémorisée pendant la session :
les écrans suivants proposent ses valeurs par défaut (Entrée pour les accepter).
"""

from typing import Optional

from rsa import (RsaKeys, crack_public_key, decrypt_number, decrypt_numbers,
                 encrypt_number, encrypt_word, factorize, generate_keys, parse_numbers)
from ui import ask_int, ask_line, print_info, print_ok, print_section, run_menu


class RsaSession:
    """Mémorise la dernière paire de clés utilisée dans le menu."""
    keys: Optional[RsaKeys] = None


def _show_keys(keys: RsaKeys) -> None:
    print_section("Résultat")
    print_info(f"n = p x q = {keys.p} x {keys.q} = {keys.n}")
    print_info(f"phi(n) = (p - 1) x (q - 1) = {keys.p - 1} x {keys.q - 1} = {keys.phi}")
    print_info(f"e = {keys.e} est valide (premier avec phi(n))")
    print_info(f"d = {keys.d}, car e x d = {keys.e} x {keys.d} = {keys.e * keys.d} "
               f"= {keys.e * keys.d // keys.phi} x {keys.phi} + {(keys.e * keys.d) % keys.phi}")
    print_ok(f"Clé publique  (n, e) = ({keys.n}, {keys.e})")
    print_ok(f"Clé privée    (n, d) = ({keys.n}, {keys.d})")


def action_generate() -> None:
    print_section("Génération d'une paire de clés RSA jouet")
    p = ask_int("p (nombre premier)", default=RsaSession.keys.p if RsaSession.keys else None)
    q = ask_int("q (nombre premier)", default=RsaSession.keys.q if RsaSession.keys else None)
    e = ask_int("e (exposant public)", default=RsaSession.keys.e if RsaSession.keys else None)
    RsaSession.keys = generate_keys(p, q, e)
    _show_keys(RsaSession.keys)


def _ask_n(default_from_keys: bool = True) -> int:
    keys = RsaSession.keys
    return ask_int("n (module)", default=keys.n if keys and default_from_keys else None)


def _ask_public() -> tuple:
    keys = RsaSession.keys
    n = _ask_n()
    e = ask_int("e (exposant public)", default=keys.e if keys and keys.n == n else None)
    return n, e


def _ask_private() -> tuple:
    keys = RsaSession.keys
    n = _ask_n()
    d = ask_int("d (exposant privé)", default=keys.d if keys and keys.n == n else None)
    return n, d


def action_encrypt_number() -> None:
    print_section("Chiffrer un nombre : c = m^e mod n")
    n, e = _ask_public()
    m = ask_int("Nombre m à chiffrer (0 <= m < n)")
    print_ok(f"c = {m}^{e} mod {n} = {encrypt_number(m, e, n)}")


def action_decrypt_number() -> None:
    print_section("Déchiffrer un nombre : m = c^d mod n")
    n, d = _ask_private()
    c = ask_int("Nombre c à déchiffrer (0 <= c < n)")
    print_ok(f"m = {c}^{d} mod {n} = {decrypt_number(c, d, n)}")


def action_encrypt_word() -> None:
    print_section("Chiffrer un mot, lettre par lettre (A = 0 ... Z = 25)")
    n, e = _ask_public()
    word = ask_line("Mot à chiffrer (lettres A-Z, sans espace)")
    numbers = encrypt_word(word, e, n)
    print_ok(f"{len(numbers)} lettres -> {len(numbers)} nombres :")
    print_info(" ".join(str(number) for number in numbers))


def action_decrypt_word() -> None:
    print_section("Déchiffrer une suite de nombres en lettres")
    n, d = _ask_private()
    numbers = parse_numbers(ask_line("Nombres séparés par des espaces"))
    print_ok(f"Mot obtenu : {decrypt_numbers(numbers, d, n)}")


def action_crack() -> None:
    print_section("Casser RSA avec la clé publique seule (n, e)")
    n = ask_int("n (module public)")
    e = ask_int("e (exposant public)")
    p, q = factorize(n)
    print_info(f"1) Factorisation par essais de diviseurs : n = {p} x {q}")
    keys = crack_public_key(n, e)
    RsaSession.keys = keys
    print_info(f"2) p = {keys.p}, q = {keys.q}")
    print_info(f"3) phi(n) = ({keys.p} - 1) x ({keys.q} - 1) = {keys.phi}")
    print_info(f"4) d trouvé par essais (1, 2, 3, ...) : d = {keys.d}")
    print_ok(f"Clé privée retrouvée : (n, d) = ({keys.n}, {keys.d})")
    message = ask_line("Suite de nombres à déchiffrer (Entrée pour passer)", allow_empty=True)
    if message:
        print_ok(f"Mot obtenu : {decrypt_numbers(parse_numbers(message), keys.d, keys.n)}")


def run_rsa_menu() -> None:
    run_menu("TP3 - RSA JOUET", "attention : non sécurisé, pédagogique seulement", [
        ("Générer une paire de clés (p, q, e)", action_generate),
        ("Chiffrer un nombre", action_encrypt_number),
        ("Déchiffrer un nombre", action_decrypt_number),
        ("Chiffrer un mot (lettre par lettre)", action_encrypt_word),
        ("Déchiffrer une suite de nombres en mot", action_decrypt_word),
        ("Casser une clé publique (n, e)", action_crack),
    ])
