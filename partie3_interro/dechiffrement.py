"""Déchiffrement Vigenère conservant espaces et ponctuation."""
import re
import string

ALPHA = string.ascii_uppercase


def vigenere_dechiffrer(texte, cle):
    """La clé n'avance que sur les lettres (retours à la ligne ignorés)."""
    decalages = [ALPHA.index(c) for c in cle.upper() if c in ALPHA]
    if not decalages:
        raise ValueError("Clé vide.")
    sortie, i = [], 0
    for c in texte.upper():
        if c in ALPHA:
            sortie.append(ALPHA[(ALPHA.index(c) - decalages[i % len(decalages)]) % 26])
            i += 1
        else:
            sortie.append(c)
    return "".join(sortie)


def extraire_code(clair):
    m = re.search(r"LE\s+CODE\s+EST\s+([A-Z0-9]+)", clair)
    return m.group(1) if m else None
