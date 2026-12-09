"""TP3 · Partie B : empreintes SHA-256 (module `hashlib` de la bibliothèque standard).

Une empreinte (ou « hash ») est un résumé de 256 bits, écrit en 64 caractères
hexadécimaux. Deux propriétés servent ici : le même contenu donne toujours la
même empreinte, et changer ne serait-ce qu'un octet change complètement
l'empreinte. On ne sait pas retrouver un contenu à partir de son empreinte :
la seule attaque est d'essayer des candidats (voir le bonus).
"""

import hashlib
import itertools
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from utils import ALPHABET

FILE_CHUNK_SIZE = 64 * 1024  # on lit les fichiers par blocs de 64 Kio
HEX_DIGEST_PATTERN = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True)
class FileComparison:
    """Résultat de la comparaison de deux fichiers par leurs empreintes."""
    path_a: str
    path_b: str
    hash_a: str
    hash_b: str

    @property
    def identical(self) -> bool:
        return self.hash_a == self.hash_b


@dataclass(frozen=True)
class BruteForceResult:
    """Résultat de la recherche exhaustive d'un mot de passe."""
    password: Optional[str]   # None si rien n'a été trouvé
    attempts: int             # nombre de candidats testés
    elapsed_seconds: float    # durée de la recherche


def sha256_bytes(data: bytes) -> str:
    """Empreinte SHA-256 (64 caractères hexadécimaux) d'un contenu binaire."""
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    """Empreinte SHA-256 d'un texte (encodé en UTF-8). Le texte vide est valide."""
    return sha256_bytes(text.encode("utf-8"))


def sha256_file(path: str, chunk_size: int = FILE_CHUNK_SIZE) -> str:
    """Empreinte SHA-256 d'un fichier, lu en binaire par blocs.

    Le fichier n'est jamais chargé entièrement en mémoire : on alimente le
    hash bloc par bloc (`update`), donc même un fichier de plusieurs Go
    n'occupe que `chunk_size` octets de mémoire.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    if not file_path.is_file():
        raise ValueError(f"« {path} » n'est pas un fichier (c'est un dossier ?).")
    if chunk_size < 1:
        raise ValueError("La taille de bloc doit être supérieure ou égale à 1.")
    digest = hashlib.sha256()
    try:
        with open(file_path, "rb") as stream:
            for chunk in iter(lambda: stream.read(chunk_size), b""):
                digest.update(chunk)
    except PermissionError:
        raise ValueError(f"Accès refusé au fichier : {path}") from None
    return digest.hexdigest()


def compare_files(path_a: str, path_b: str) -> FileComparison:
    """Compare deux fichiers en comparant leurs empreintes SHA-256."""
    return FileComparison(path_a=path_a, path_b=path_b,
                          hash_a=sha256_file(path_a), hash_b=sha256_file(path_b))


def normalize_hex_digest(value: str) -> str:
    """Valide une empreinte SHA-256 saisie (64 caractères hexadécimaux)."""
    cleaned = value.strip().lower()
    if not HEX_DIGEST_PATTERN.match(cleaned):
        raise ValueError("Une empreinte SHA-256 contient exactement 64 caractères "
                         "hexadécimaux (0-9, a-f).")
    return cleaned


def bruteforce_sha256(target_hash: str, length: int = 4, alphabet: str = ALPHABET,
                      progress: Optional[Callable[[int, str], None]] = None) -> BruteForceResult:
    """Recherche exhaustive d'un mot de passe de `length` lettres de `alphabet`.

    Les candidats sont générés dans l'ordre AAAA, AAAB, AAAC, ..., AAAZ, AABA,
    ..., ZZZZ (la dernière lettre varie le plus vite, comme un compteur). Pour
    chacun on calcule le SHA-256 et on le compare à la cible ; la recherche
    s'arrête dès qu'une correspondance est trouvée.
    `progress(nombre_d_essais, candidat)` est appelé tous les 50 000 essais.
    """
    target = normalize_hex_digest(target_hash)
    if length < 1:
        raise ValueError("La longueur du mot de passe doit être supérieure ou égale à 1.")
    if not alphabet:
        raise ValueError("L'alphabet ne peut pas être vide.")

    attempts = 0
    started = time.perf_counter()
    for letters in itertools.product(alphabet, repeat=length):
        candidate = "".join(letters)
        attempts += 1
        if sha256_text(candidate) == target:
            return BruteForceResult(candidate, attempts, time.perf_counter() - started)
        if progress is not None and attempts % 50_000 == 0:
            progress(attempts, candidate)
    return BruteForceResult(None, attempts, time.perf_counter() - started)
