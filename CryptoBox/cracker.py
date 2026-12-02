"""Partie B : casseur de Vigenère par analyse fréquentielle.

Deux méthodes sont proposées :

* "frequency" (MÉTHODE IMPOSÉE PAR LE TP) : dans chaque colonne, la lettre
  la plus fréquente est supposée être un E chiffré.
* "chi2" (AMÉLIORATION, non demandée) : on essaie les 26 décalages et on garde
  celui dont le texte obtenu ressemble le plus aux fréquences du français.

Limite de l'hypothèse « la lettre la plus fréquente est E » : elle repose sur
des statistiques valables pour de grands échantillons. Une colonne contient
seulement ~1/L des lettres du texte (par ex. ~70 lettres pour 450 lettres et
L = 6) : sur un si petit échantillon, S, A, I, T, N ou R peuvent devancer E,
ou être à égalité avec lui. Une seule colonne fausse suffit à rendre toute la
clé fausse (et le texte illisible à chaque L-ième lettre).
"""

from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List

from readability import ReadabilityReport, analyze_readability
from utils import (ALPHABET, ALPHABET_SIZE, FRENCH_LETTER_FREQUENCIES,
                   index_to_letter, letter_to_index, letters_only)
from vigenere import vigenere_decrypt

METHOD_FREQUENCY = "frequency"
METHOD_CHI2 = "chi2"
MIN_LETTERS_PER_COLUMN = 20  # en dessous, on avertit : statistiques peu fiables


@dataclass
class ColumnAnalysis:
    """Résultat de l'analyse d'une colonne (= une lettre de la clé)."""
    index: int                      # numéro de la colonne, à partir de 1
    letters: str                    # lettres de la colonne
    counts: Dict[str, int]          # effectif de chaque lettre A-Z
    most_frequent: str              # lettre la plus fréquente
    tied_letters: List[str]         # lettres à égalité avec la plus fréquente
    shift: int                      # décalage retenu (0 à 25)
    key_letter: str                 # lettre de clé correspondante


@dataclass
class CrackResult:
    """Résultat complet d'un cassage pour une longueur de clé donnée."""
    key_length: int
    method: str
    key: str
    plaintext: str
    columns: List[ColumnAnalysis] = field(default_factory=list)
    readability: ReadabilityReport = None


# --------------------------------------------------------------------------
# Étapes élémentaires de la méthode du cours
# --------------------------------------------------------------------------

def split_columns(letters: str, key_length: int) -> List[str]:
    """Découpe les lettres en `key_length` colonnes.

    Colonne 1 : lettres 1, 1+L, 1+2L, ... ; colonne 2 : lettres 2, 2+L, ...
    (en Python, `letters[i::L]` avec i = 0, 1, ..., L-1).
    """
    return [letters[offset::key_length] for offset in range(key_length)]


def letter_counts(column: str) -> Dict[str, int]:
    """Effectif de chacune des 26 lettres dans la colonne."""
    counter = Counter(column)
    return {letter: counter.get(letter, 0) for letter in ALPHABET}


def shift_to_key_letter(cipher_letter: str, assumed_plain_letter: str = "E") -> int:
    """Décalage = (lettre chiffrée - lettre claire supposée) mod 26.

    Si la différence est négative, l'opérateur modulo ajoute 26 (comme
    demandé dans l'énoncé). Le décalage est aussi le rang de la lettre de clé.
    """
    return (letter_to_index(cipher_letter) - letter_to_index(assumed_plain_letter)) % ALPHABET_SIZE


def analyze_column_frequency(column: str, column_number: int) -> ColumnAnalysis:
    """MÉTHODE DU TP : la lettre la plus fréquente est un E chiffré."""
    counts = letter_counts(column)
    highest = max(counts.values())
    top_letters = [letter for letter in ALPHABET if counts[letter] == highest]
    most_frequent = top_letters[0]  # en cas d'égalité : ordre alphabétique
    shift = shift_to_key_letter(most_frequent, "E")
    return ColumnAnalysis(
        index=column_number, letters=column, counts=counts,
        most_frequent=most_frequent, tied_letters=top_letters[1:],
        shift=shift, key_letter=index_to_letter(shift),
    )


def analyze_column_chi2(column: str, column_number: int) -> ColumnAnalysis:
    """AMÉLIORATION : choisit le décalage qui minimise le khi-deux.

    Pour chaque décalage s possible, on « déchiffre » la colonne et on mesure
    l'écart entre ses fréquences et celles du français. On garde le s dont
    l'écart est minimal. Utilise les 26 lettres, pas seulement la plus
    fréquente, donc beaucoup moins sensible au hasard d'un petit échantillon.
    """
    counts = letter_counts(column)
    total = len(column)
    best_shift, best_distance = 0, float("inf")
    for shift in range(ALPHABET_SIZE):
        distance = 0.0
        for plain_letter in ALPHABET:
            cipher_letter = index_to_letter(letter_to_index(plain_letter) + shift)
            expected = total * FRENCH_LETTER_FREQUENCIES[plain_letter]
            distance += (counts[cipher_letter] - expected) ** 2 / expected
        if distance < best_distance:
            best_shift, best_distance = shift, distance
    highest = max(counts.values())
    top_letters = [letter for letter in ALPHABET if counts[letter] == highest]
    return ColumnAnalysis(
        index=column_number, letters=column, counts=counts,
        most_frequent=top_letters[0], tied_letters=top_letters[1:],
        shift=best_shift, key_letter=index_to_letter(best_shift),
    )


_COLUMN_ANALYZERS = {
    METHOD_FREQUENCY: analyze_column_frequency,
    METHOD_CHI2: analyze_column_chi2,
}


# --------------------------------------------------------------------------
# Fonctions principales
# --------------------------------------------------------------------------

def crack_vigenere(ciphertext: str, key_length: int,
                   method: str = METHOD_FREQUENCY) -> CrackResult:
    """Retrouve la clé de Vigenère de longueur `key_length` connue.

    Étapes (méthode du TP, `method="frequency"`) :
      1. garder uniquement les lettres du texte chiffré ;
      2. les répartir en `key_length` colonnes ;
      3. compter la fréquence des lettres de chaque colonne ;
      4. repérer la lettre la plus fréquente ;
      5. la supposer égale à E chiffré ;
      6. en déduire le décalage et la lettre de clé ;
      7. assembler les lettres de clé ;
      8. déchiffrer avec `vigenere_decrypt` (partie A).
    """
    if method not in _COLUMN_ANALYZERS:
        raise ValueError(f"Méthode inconnue : {method!r} "
                         f"(choix : {', '.join(_COLUMN_ANALYZERS)}).")
    if not isinstance(key_length, int) or key_length < 1:
        raise ValueError("La longueur de clé doit être un entier supérieur ou égal à 1.")
    letters = letters_only(ciphertext)
    if not letters:
        raise ValueError("Le texte chiffré ne contient aucune lettre.")
    if key_length > len(letters):
        raise ValueError(f"Longueur de clé ({key_length}) supérieure au nombre "
                         f"de lettres du texte ({len(letters)}).")

    analyze_column = _COLUMN_ANALYZERS[method]
    columns = [analyze_column(column, number)
               for number, column in enumerate(split_columns(letters, key_length), start=1)]
    key = "".join(column.key_letter for column in columns)
    plaintext = vigenere_decrypt(ciphertext, key)
    return CrackResult(key_length=key_length, method=method, key=key,
                       plaintext=plaintext, columns=columns,
                       readability=analyze_readability(plaintext))


def crack_unknown_length(ciphertext: str, min_length: int = 2, max_length: int = 10,
                         method: str = METHOD_FREQUENCY, verbose: bool = True,
                         preview_chars: int = 110) -> List[CrackResult]:
    """Essaie toutes les longueurs de clé de `min_length` à `max_length`.

    Pour chaque longueur : clé candidate, déchiffrement, indicateurs de
    lisibilité. Selon la consigne, la bonne longueur est la PLUS PETITE qui
    donne un texte lisible. L'indicateur automatique (part de mots français
    courants) n'est qu'une aide : il faut relire les aperçus affichés.

    Retourne la liste des CrackResult, triée par longueur croissante.
    """
    if min_length < 1 or max_length < min_length:
        raise ValueError("Bornes invalides : il faut 1 <= min_length <= max_length.")

    results = []
    for length in range(min_length, max_length + 1):
        result = crack_vigenere(ciphertext, length, method=method)
        results.append(result)
        if verbose:
            report = result.readability
            verdict = "lisible ?" if report.probably_readable else "illisible"
            print(f"L = {length:2d} | clé = {result.key:<10} | mots courants = "
                  f"{report.word_ratio:5.1%} | IC = {report.index_of_coincidence:.4f} "
                  f"| {verdict}")
            print(f"        {' '.join(result.plaintext[:preview_chars].split())}")

    if verbose:
        best = first_readable(results)
        print()
        if best:
            print(f"-> Plus petite longueur donnant un texte probablement lisible : "
                  f"L = {best.key_length}, clé = {best.key}")
            print("   (indicateur statistique = aide ; vérifiez en lisant l'aperçu)")
        else:
            print("-> Aucune longueur ne donne un texte jugé lisible par l'indicateur ; "
                  "comparez les aperçus à la main ou essayez method='chi2'.")
    return results


def first_readable(results: List[CrackResult]):
    """Premier résultat (plus petite longueur) jugé probablement lisible."""
    for result in results:
        if result.readability.probably_readable:
            return result
    return None


# --------------------------------------------------------------------------
# Affichage détaillé
# --------------------------------------------------------------------------

def print_crack_report(result: CrackResult, show_plaintext: bool = True) -> None:
    """Affiche fréquences, lettre dominante, décalage, clé et texte déchiffré."""
    label = ("méthode du TP (lettre la plus fréquente = E)"
             if result.method == METHOD_FREQUENCY
             else "amélioration khi-deux (hors TP)")
    print(f"=== Cassage de Vigenère — L = {result.key_length} — {label} ===")
    for column in result.columns:
        total = len(column.letters)
        print(f"\nColonne {column.index} ({total} lettres)")
        counts_line = " ".join(f"{letter}:{column.counts[letter]}" for letter in ALPHABET)
        print(f"  Fréquences  : {counts_line}")
        top = column.counts[column.most_frequent]
        tie = (f"  (égalité avec {', '.join(column.tied_letters)}, "
               f"choix alphabétique)" if column.tied_letters else "")
        print(f"  Plus fréquente : {column.most_frequent} "
              f"({top} fois, {top / total:.1%}){tie}")
        if result.method == METHOD_FREQUENCY:
            print(f"  Décalage = {column.most_frequent} - E = "
                  f"{column.shift}  ->  lettre de clé : {column.key_letter}")
        else:
            print(f"  Décalage retenu (khi-deux minimal) = {column.shift}  "
                  f"->  lettre de clé : {column.key_letter}")
        if total < MIN_LETTERS_PER_COLUMN:
            print(f"  /!\\ Colonne très courte (< {MIN_LETTERS_PER_COLUMN} lettres) : "
                  f"résultat peu fiable.")
    print(f"\nClé finale : {result.key}")
    report = result.readability
    print(f"Lisibilité (indicatif) : mots courants {report.word_ratio:.1%}, "
          f"IC {report.index_of_coincidence:.4f} (français ~0.074)")
    if show_plaintext:
        print("\nTexte déchiffré :")
        print(result.plaintext)
