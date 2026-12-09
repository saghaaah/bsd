"""Fonctions utilitaires partagées par tous les modules de CryptoBox.

Ce module ne contient aucune logique de chiffrement : seulement la
normalisation du texte, l'extraction des lettres et les constantes
linguistiques (alphabet, fréquences des lettres en français).
"""

import unicodedata
from pathlib import Path

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHABET_SIZE = len(ALPHABET)

# Fréquences moyennes des lettres dans un texte français (en proportion,
# la somme vaut ~1). Source : statistiques usuelles de la langue française.
# Utilisées uniquement par l'amélioration « chi-deux » et par l'indicateur
# de lisibilité ; la méthode imposée par le TP n'a besoin que de la lettre E.
FRENCH_LETTER_FREQUENCIES = {
    "A": 0.07636, "B": 0.00901, "C": 0.03260, "D": 0.03669, "E": 0.14715,
    "F": 0.01066, "G": 0.00866, "H": 0.00737, "I": 0.07529, "J": 0.00613,
    "K": 0.00074, "L": 0.05456, "M": 0.02968, "N": 0.07095, "O": 0.05796,
    "P": 0.02521, "Q": 0.01362, "R": 0.06693, "S": 0.07948, "T": 0.07244,
    "U": 0.06311, "V": 0.01838, "W": 0.00049, "X": 0.00427, "Y": 0.00128,
    "Z": 0.00326,
}


def normalize_text(text: str) -> str:
    """Met le texte en majuscules et retire les accents.

    Exemple : « Clé à l'école » devient « CLE A L'ECOLE ».
    Les ligatures œ et æ sont développées (OE, AE) ; tous les autres
    caractères (espaces, chiffres, ponctuation) sont conservés tels quels.
    """
    text = (text.replace("œ", "oe").replace("Œ", "OE")
                .replace("æ", "ae").replace("Æ", "AE"))
    decomposed = unicodedata.normalize("NFD", text)
    without_accents = "".join(
        char for char in decomposed if not unicodedata.combining(char)
    )
    return without_accents.upper()


def letters_only(text: str) -> str:
    """Retourne uniquement les lettres A-Z du texte normalisé.

    Les espaces, retours à la ligne, chiffres et ponctuations sont ignorés.
    """
    return "".join(char for char in normalize_text(text) if char in ALPHABET)


def letter_to_index(letter: str) -> int:
    """Convertit une lettre majuscule en rang : A = 0, B = 1, ..., Z = 25."""
    return ALPHABET.index(letter)


def index_to_letter(index: int) -> str:
    """Convertit un rang en lettre (modulo 26) : 0 -> A, 27 -> B."""
    return ALPHABET[index % ALPHABET_SIZE]


def read_text_file(path: str) -> str:
    """Lit un fichier texte UTF-8 et vérifie qu'il n'est pas vide."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    content = file_path.read_text(encoding="utf-8")
    if not content.strip():
        raise ValueError(f"Le fichier est vide : {path}")
    return content
