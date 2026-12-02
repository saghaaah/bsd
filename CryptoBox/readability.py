"""Indicateurs statistiques de « lisibilité » d'un texte supposé français.

ATTENTION : ces indicateurs sont une AIDE à la comparaison, pas une preuve.
Seul un humain (ou la lecture du texte) peut confirmer qu'un déchiffrement
est correct. Un texte très court ou atypique peut tromper ces mesures.
"""

import re
from dataclasses import dataclass

from utils import ALPHABET, FRENCH_LETTER_FREQUENCIES, letters_only, normalize_text

# Mots français très courants (sans accents, puisque le texte est normalisé).
# Les lettres isolées (L, D, J, N, S, C, M, T) viennent des élisions : L'AUBE.
COMMON_FRENCH_WORDS = frozenset("""
LE LA LES L UN UNE DES DU DE D ET EN A AU AUX EST SONT ETAIT ETRE AVOIR AVAIT
QUE QUI QUOI QU DANS POUR PAR SUR SOUS AVEC SANS NE PAS PLUS CE CET CETTE CES
SE SA SON SES IL ELLE ILS ELLES ON NOUS VOUS JE TU MON MA MES TON TES NOTRE
OU MAIS DONC OR NI CAR SI COMME TOUT TOUS TOUTE TRES FAIT FAIRE BIEN MEME
AUSSI ALORS APRES AVANT ENCORE JAMAIS TOUJOURS PEUT PEUVENT FAUT Y J N S C M T
""".split())

# Seuil au-delà duquel un texte est jugé « probablement lisible ».
# Un texte français courant contient ~40 à 60 % de mots de cette liste ;
# un texte mal déchiffré en contient moins de 15 %.
READABLE_WORD_RATIO = 0.30

# Indice de coïncidence : ~0,074 en français, ~0,038 pour un texte aléatoire.
FRENCH_INDEX_OF_COINCIDENCE = 0.0746


@dataclass
class ReadabilityReport:
    """Résultat de l'analyse de lisibilité d'un texte."""
    word_ratio: float             # part des mots qui sont des mots courants
    index_of_coincidence: float   # proche de 0,074 pour du français
    chi_squared: float            # distance aux fréquences françaises (petit = bon)
    probably_readable: bool       # verdict indicatif basé sur word_ratio


def french_word_ratio(text: str) -> float:
    """Part des mots du texte appartenant à la liste de mots courants."""
    words = re.findall(r"[A-Z]+", normalize_text(text))
    if not words:
        return 0.0
    recognized = sum(1 for word in words if word in COMMON_FRENCH_WORDS)
    return recognized / len(words)


def index_of_coincidence(text: str) -> float:
    """Probabilité que deux lettres tirées au hasard soient identiques."""
    letters = letters_only(text)
    total = len(letters)
    if total < 2:
        return 0.0
    counts = [letters.count(letter) for letter in ALPHABET]
    return sum(c * (c - 1) for c in counts) / (total * (total - 1))


def chi_squared_distance(text: str) -> float:
    """Distance du khi-deux entre les fréquences du texte et celles du français."""
    letters = letters_only(text)
    total = len(letters)
    if total == 0:
        return float("inf")
    distance = 0.0
    for letter in ALPHABET:
        expected = total * FRENCH_LETTER_FREQUENCIES[letter]
        observed = letters.count(letter)
        distance += (observed - expected) ** 2 / expected
    return distance


def analyze_readability(text: str) -> ReadabilityReport:
    """Calcule les trois indicateurs et un verdict indicatif."""
    ratio = french_word_ratio(text)
    return ReadabilityReport(
        word_ratio=ratio,
        index_of_coincidence=index_of_coincidence(text),
        chi_squared=chi_squared_distance(text),
        probably_readable=ratio >= READABLE_WORD_RATIO,
    )
