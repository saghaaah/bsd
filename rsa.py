"""TP3 · Partie A : RSA « jouet », écrit à la main.

ATTENTION : avec de si petits nombres, ce RSA n'est PAS sécurisé. Il sert
uniquement à comprendre le principe. N'utilisez jamais ce code pour de vraies
données (voir la section « Limites » du README).

Rappel du principe
------------------
  * on choisit deux nombres premiers p et q, puis un exposant public e ;
  * n = p × q  et  φ(n) = (p − 1) × (q − 1) ;
  * e doit être premier avec φ(n) ;
  * l'exposant privé d est l'inverse de e modulo φ(n) : (e × d) mod φ(n) = 1 ;
  * clé publique = (n, e) ; clé privée = (n, d) ;
  * chiffrement :   c = m^e mod n ;   déchiffrement :   m = c^d mod n.

Aucune bibliothèque RSA et aucune fonction toute faite de puissance modulaire
(pas de pow(a, b, n)) ne sont utilisées.
"""

import re
from dataclasses import dataclass
from typing import List, Tuple

from utils import (ALPHABET, ALPHABET_SIZE, index_to_letter, letter_to_index,
                   normalize_text)


@dataclass(frozen=True)
class RsaKeys:
    """Paire de clés RSA jouet et paramètres qui ont servi à la construire."""
    p: int
    q: int
    e: int
    n: int
    phi: int
    d: int

    @property
    def public_key(self) -> Tuple[int, int]:
        return self.n, self.e

    @property
    def private_key(self) -> Tuple[int, int]:
        return self.n, self.d


# --------------------------------------------------------------------------
# Génération des clés
# --------------------------------------------------------------------------

def is_prime(number: int) -> bool:
    """Test de primalité par divisions successives (suffisant pour de petits nombres)."""
    if number < 2:
        return False
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            return False
        divisor += 1
    return True


def is_valid_exponent(e: int, phi: int) -> bool:
    """Vérifie que e est valide : e est premier avec φ(n).

    Méthode du sujet : aucun entier de 2 à e ne doit diviser À LA FOIS e et φ(n)
    (c'est-à-dire que e et φ(n) n'ont aucun diviseur commun autre que 1).
    On exige aussi 1 < e < φ(n).
    """
    if not 1 < e < phi:
        return False
    for candidate in range(2, e + 1):
        if e % candidate == 0 and phi % candidate == 0:
            return False
    return True


def find_private_exponent(e: int, phi: int) -> int:
    """Cherche d en essayant 1, 2, 3, ... jusqu'à (e × d) mod φ(n) = 1.

    d est l'inverse de e modulo φ(n). Il existe et est unique dans [1, φ(n) − 1]
    dès que e est premier avec φ(n), donc la recherche s'arrête toujours.
    """
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d
    raise ValueError(f"Aucun inverse de e = {e} modulo φ(n) = {phi} : e n'est pas valide.")


def generate_keys(p: int, q: int, e: int) -> RsaKeys:
    """Construit la paire de clés à partir de p, q et e (étapes du sujet)."""
    for name, value in (("p", p), ("q", q), ("e", e)):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name} doit être un nombre entier.")
    if not is_prime(p):
        raise ValueError(f"p = {p} n'est pas un nombre premier.")
    if not is_prime(q):
        raise ValueError(f"q = {q} n'est pas un nombre premier.")
    if p == q:
        raise ValueError("p et q doivent être deux nombres premiers différents.")

    n = p * q
    phi = (p - 1) * (q - 1)
    if not is_valid_exponent(e, phi):
        raise ValueError(
            f"e = {e} n'est pas valide : il faut 1 < e < φ(n) = {phi} et "
            f"e premier avec φ(n) (aucun diviseur commun autre que 1)."
        )
    return RsaKeys(p=p, q=q, e=e, n=n, phi=phi, d=find_private_exponent(e, phi))


# --------------------------------------------------------------------------
# Puissance modulaire manuelle
# --------------------------------------------------------------------------

def _check_modulus(n: int) -> None:
    if not isinstance(n, int) or n < 2:
        raise ValueError("Le module n doit être un entier supérieur ou égal à 2.")


def power_mod(m: int, exponent: int, n: int) -> int:
    """Calcule m^exponent mod n EXACTEMENT comme dans le sujet.

        r = 1
        répéter `exponent` fois : r = (r × m) mod n
        retourner r

    On multiplie par m à chaque tour et on réduit modulo n, donc r reste
    toujours inférieur à n (les nombres ne deviennent jamais gigantesques).
    """
    _check_modulus(n)
    if not isinstance(exponent, int) or exponent < 0:
        raise ValueError("L'exposant doit être un entier positif ou nul.")
    result = 1
    for _ in range(exponent):
        result = (result * m) % n
    return result


def power_mod_fast(m: int, exponent: int, n: int) -> int:
    """Optimisation facultative : exponentiation « carré-multiplication ».

    On lit l'exposant bit par bit : à chaque bit on élève la base au carré, et
    on multiplie le résultat par la base quand le bit vaut 1. Le nombre
    d'opérations est de l'ordre de log2(exponent) au lieu de `exponent`.
    Aucune fonction toute faite (pas de pow) : seulement *, % et >>.
    Elle donne le même résultat que `power_mod` (vérifié par les tests).
    """
    _check_modulus(n)
    if not isinstance(exponent, int) or exponent < 0:
        raise ValueError("L'exposant doit être un entier positif ou nul.")
    result = 1
    base = m % n
    while exponent > 0:
        if exponent & 1:
            result = (result * base) % n
        base = (base * base) % n
        exponent >>= 1
    return result


# --------------------------------------------------------------------------
# Chiffrement et déchiffrement d'un nombre
# --------------------------------------------------------------------------

def _check_message_range(value: int, n: int, name: str) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} doit être un nombre entier.")
    if not 0 <= value < n:
        raise ValueError(
            f"{name} = {value} est hors limites : il doit vérifier 0 <= {name} < n = {n} "
            f"(sinon le déchiffrement ne redonnerait pas la valeur de départ)."
        )


def encrypt_number(m: int, e: int, n: int) -> int:
    """Chiffre un nombre : c = m^e mod n."""
    _check_modulus(n)
    _check_message_range(m, n, "m")
    return power_mod(m, e, n)


def decrypt_number(c: int, d: int, n: int) -> int:
    """Déchiffre un nombre : m = c^d mod n."""
    _check_modulus(n)
    _check_message_range(c, n, "c")
    return power_mod(c, d, n)


# --------------------------------------------------------------------------
# Chiffrement des mots, lettre par lettre (A = 0, B = 1, ..., Z = 25)
# --------------------------------------------------------------------------

def _check_alphabet_fits(n: int) -> None:
    """Les 26 valeurs 0..25 doivent être strictement inférieures à n."""
    _check_modulus(n)
    if n <= ALPHABET_SIZE - 1:
        raise ValueError(
            f"n = {n} est trop petit pour chiffrer des lettres : il faut n > 25 "
            f"(les lettres valent 0 à 25)."
        )


def encrypt_word(word: str, e: int, n: int) -> List[int]:
    """Chiffre un mot lettre par lettre : un mot de 8 lettres donne 8 nombres.

    Le mot est mis en majuscules et ses accents sont retirés (convention du
    TP2). Tout autre caractère (espace, chiffre, ponctuation) est REFUSÉ avec un
    message clair : le sujet ne définit pas de code pour ces caractères.
    """
    _check_alphabet_fits(n)
    cleaned = normalize_text(word.strip())
    if not cleaned:
        raise ValueError("Le mot ne peut pas être vide.")
    forbidden = []
    for char in cleaned:
        if char not in ALPHABET and char not in forbidden:
            forbidden.append(char)
    if forbidden:
        shown = " ".join("(espace)" if char == " " else repr(char) for char in forbidden)
        raise ValueError(
            f"Caractères non autorisés : {shown}. Seules les lettres A-Z sont acceptées "
            f"(un mot à la fois, sans espace)."
        )
    return [encrypt_number(letter_to_index(letter), e, n) for letter in cleaned]


def parse_numbers(text: str) -> List[int]:
    """Convertit « 475 2048, 888 » en [475, 2048, 888] (séparateurs : espaces ou virgules)."""
    tokens = [token for token in re.split(r"[\s,;]+", text.strip()) if token]
    if not tokens:
        raise ValueError("La suite de nombres est vide.")
    numbers = []
    for token in tokens:
        if not token.isdigit():
            raise ValueError(f"« {token} » n'est pas un nombre entier positif.")
        numbers.append(int(token))
    return numbers


def decrypt_numbers(numbers: List[int], d: int, n: int) -> str:
    """Déchiffre une suite de nombres en lettres (un nombre = une lettre)."""
    _check_alphabet_fits(n)
    if not numbers:
        raise ValueError("La suite de nombres est vide.")
    letters = []
    for position, cipher_number in enumerate(numbers, start=1):
        plain = decrypt_number(cipher_number, d, n)
        if plain >= ALPHABET_SIZE:
            raise ValueError(
                f"Le nombre n°{position} ({cipher_number}) se déchiffre en {plain}, qui n'est "
                f"pas une lettre (0 à 25) : mauvaise clé, mauvais module, ou message qui n'a "
                f"pas été chiffré lettre par lettre."
            )
        letters.append(index_to_letter(plain))
    return "".join(letters)


# --------------------------------------------------------------------------
# Casse de RSA jouet avec la seule clé publique (n, e)
# --------------------------------------------------------------------------

def factorize(n: int) -> Tuple[int, int]:
    """Retrouve p et q en essayant les diviseurs 2, 3, 4, ... jusqu'à √n."""
    if not isinstance(n, int) or n < 6:
        raise ValueError("n doit être un entier produit de deux nombres premiers (n >= 6).")
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            p, q = divisor, n // divisor
            if p == q:
                raise ValueError(f"n = {n} est le carré de {p} : ce n'est pas un module RSA "
                                 f"(il faut deux premiers différents).")
            if not is_prime(q):
                raise ValueError(f"n = {n} a plus de deux facteurs premiers "
                                 f"({p} × {q}, avec {q} non premier).")
            return p, q
        divisor += 1
    raise ValueError(f"n = {n} est premier : aucune factorisation p × q possible.")


def crack_public_key(n: int, e: int) -> RsaKeys:
    """Retrouve la clé privée à partir de la clé publique seule.

    Étapes : 1) factoriser n ; 2) retrouver p et q ; 3) calculer φ(n) ;
    4) chercher d par essais successifs (même méthode que pour générer une clé).
    Cette attaque n'est possible que parce que n est minuscule : factoriser
    un vrai module de 2048 bits est hors de portée.
    """
    p, q = factorize(n)
    return generate_keys(p, q, e)
