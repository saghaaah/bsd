"""Partie A : chiffrement et déchiffrement de Vigenère, écrits à la main.

Principe mathématique
---------------------
On numérote les lettres : A = 0, B = 1, ..., Z = 25.
Soit P_i la i-ème lettre du texte clair, K_i la lettre de clé associée et
C_i la lettre chiffrée. Tous les calculs se font modulo 26 :

    Chiffrement :   C_i = (P_i + K_i) mod 26
    Déchiffrement : P_i = (C_i - K_i) mod 26

La clé est répétée cycliquement. Conventions imposées par le TP :
  * le texte est mis en majuscules et ses accents sont retirés ;
  * espaces, chiffres et ponctuation sont recopiés tels quels ;
  * la clé n'avance QUE sur les lettres : un espace, une virgule ou un
    chiffre ne consomme pas de lettre de clé.
"""

from utils import ALPHABET, index_to_letter, letter_to_index, normalize_text

ENCRYPT = 1
DECRYPT = -1


def validate_key(key: str) -> str:
    """Normalise la clé et vérifie qu'elle ne contient que des lettres.

    Lève ValueError si la clé est vide ou contient autre chose que des
    lettres (chiffres, espaces, ponctuation).
    """
    normalized_key = normalize_text(key)
    if not normalized_key:
        raise ValueError("La clé ne peut pas être vide.")
    invalid = sorted({char for char in normalized_key if char not in ALPHABET})
    if invalid:
        raise ValueError(
            "La clé ne doit contenir que des lettres "
            f"(caractères refusés : {' '.join(invalid)})."
        )
    return normalized_key


def _shift_text(text: str, key: str, direction: int) -> str:
    """Applique le décalage de Vigenère (direction = +1 ou -1) au texte."""
    if not text or not text.strip():
        raise ValueError("Le texte ne peut pas être vide.")
    key_shifts = [letter_to_index(letter) for letter in validate_key(key)]

    result = []
    key_position = 0  # n'avance que sur les lettres
    for char in normalize_text(text):
        if char in ALPHABET:
            shift = key_shifts[key_position % len(key_shifts)]
            result.append(index_to_letter(letter_to_index(char) + direction * shift))
            key_position += 1
        else:
            result.append(char)  # espace, chiffre, ponctuation : inchangé
    return "".join(result)


def vigenere_encrypt(text: str, key: str) -> str:
    """Chiffre `text` avec la clé de Vigenère `key` : C = (P + K) mod 26."""
    return _shift_text(text, key, ENCRYPT)


def vigenere_decrypt(text: str, key: str) -> str:
    """Déchiffre `text` avec la clé `key` : P = (C - K) mod 26."""
    return _shift_text(text, key, DECRYPT)
