#!/usr/bin/env python3
"""CryptoBox : César, substitution, transposition, Vigenère et interro (partie 3).
Aucune bibliothèque de cryptographie. Alphabet : A-Z majuscules uniquement.
"""
import argparse
import string

from partie3_interro import cli as partie3

ALPHA = string.ascii_uppercase


def clean(text):
    """Met en majuscules et ne garde que A-Z."""
    return "".join(c for c in text.upper() if c in ALPHA)


# ---------- César : C = (M + k) mod 26 ----------
def caesar_encrypt(msg, k):
    return "".join(ALPHA[(ALPHA.index(c) + k) % 26] for c in clean(msg))


def caesar_decrypt(msg, k):
    return caesar_encrypt(msg, -k)


def caesar_bruteforce(msg):
    """Retourne la liste (k, texte déchiffré) pour k = 1..25."""
    return [(k, caesar_decrypt(msg, k)) for k in range(1, 26)]


# ---------- Substitution ----------
def check_sub_key(key):
    key = clean(key)
    if len(key) != 26 or set(key) != set(ALPHA):
        raise ValueError("La clé doit contenir les 26 lettres, chacune une fois.")
    return key


def sub_encrypt(msg, key):
    key = check_sub_key(key)
    return "".join(key[ALPHA.index(c)] for c in clean(msg))


def sub_decrypt(msg, key):
    key = check_sub_key(key)
    return "".join(ALPHA[key.index(c)] for c in clean(msg))


# ---------- Transposition par colonnes ----------
def column_order(keyword):
    """Indices de colonnes triés par lettre du mot-clé (ordre stable)."""
    keyword = clean(keyword)
    if not keyword:
        raise ValueError("Mot-clé vide.")
    return sorted(range(len(keyword)), key=lambda i: (keyword[i], i))


def trans_encrypt(msg, keyword):
    msg, keyword = clean(msg), clean(keyword)
    n = len(keyword)
    msg += "X" * (-len(msg) % n)
    rows = [msg[i:i + n] for i in range(0, len(msg), n)]
    return "".join("".join(r[c] for r in rows) for c in column_order(keyword))


def trans_decrypt(msg, keyword):
    msg, keyword = clean(msg), clean(keyword)
    n = len(keyword)
    if len(msg) % n:
        raise ValueError("Longueur du message incompatible avec le mot-clé.")
    h = len(msg) // n
    cols = {}
    for pos, c in enumerate(column_order(keyword)):
        cols[c] = msg[pos * h:(pos + 1) * h]
    return "".join(cols[c][r] for r in range(h) for c in range(n))


# ---------- Auto-tests ----------
def self_test():
    assert caesar_encrypt("BONJOUR", 3) == "ERQMRXU"
    assert caesar_decrypt("ERQMRXU", 3) == "BONJOUR"
    sk = "QWERTYUIOPASDFGHJKLZXCVBNM"
    assert sub_encrypt("ATTAQUE", sk) == "QZZQJXT"
    assert sub_decrypt("QZZQJXT", sk) == "ATTAQUE"
    assert trans_encrypt("RENDEZVOUSAMIDI", "PORTE") == "ESIEVMRZANOIDUD"
    assert trans_decrypt("ESIEVMRZANOIDUD", "PORTE") == "RENDEZVOUSAMIDI"
    print("Tous les tests passent.")


# ---------- Interface terminal ----------
def main():
    p = argparse.ArgumentParser(description="CryptoBox")
    sub = p.add_subparsers(dest="cmd")

    for name in ("caesar", "sub", "trans"):
        for mode in ("enc", "dec"):
            s = sub.add_parser(f"{name}-{mode}")
            s.add_argument("message")
            s.add_argument("key", help="entier (César), 26 lettres (sub), mot-clé (trans)")
    b = sub.add_parser("caesar-brute")
    b.add_argument("message")
    sub.add_parser("test")
    partie3.ajouter_commande(sub)
    sub.add_parser("menu", help="menu interactif (défaut)")
    sub.add_parser("challenges", help="challenges Vigenère du groupe 45")

    a = p.parse_args()
    if a.cmd in (None, "menu"):
        from main import run_menu
        run_menu()
    elif a.cmd == "challenges":
        from challenges import solve_group45
        solve_group45()
    elif a.cmd == "test":
        self_test()
    elif a.cmd == "interro":
        partie3.executer(a)
    elif a.cmd == "caesar-brute":
        for k, t in caesar_bruteforce(a.message):
            print(f"k={k:2d}  {t}")
    else:
        name, mode = a.cmd.split("-")
        if name == "caesar":
            f = caesar_encrypt if mode == "enc" else caesar_decrypt
            print(f(a.message, int(a.key)))
        elif name == "sub":
            f = sub_encrypt if mode == "enc" else sub_decrypt
            print(f(a.message, a.key))
        else:
            f = trans_encrypt if mode == "enc" else trans_decrypt
            print(f(a.message, a.key))


if __name__ == "__main__":
    main()
