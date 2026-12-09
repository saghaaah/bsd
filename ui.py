"""Éléments d'interface en terminal partagés par tous les menus de CryptoBox.

Affichage volontairement en ASCII (pas de caractères exotiques) pour qu'il
soit identique sur Linux, macOS et Windows.
"""

from typing import Callable, List, Optional, Tuple

from utils import read_text_file

WIDTH = 66

# Une entrée de menu : (libellé affiché, fonction à appeler)
MenuEntry = Tuple[str, Callable[[], None]]


def print_banner(title: str, subtitle: str = "") -> None:
    """Grand cadre de titre."""
    print("\n+" + "=" * (WIDTH - 2) + "+")
    print("|" + title.center(WIDTH - 2) + "|")
    if subtitle:
        print("|" + subtitle.center(WIDTH - 2) + "|")
    print("+" + "=" * (WIDTH - 2) + "+")


def print_section(title: str) -> None:
    """Titre de section : « --- Titre ----------- »."""
    print(f"\n--- {title} " + "-" * max(3, WIDTH - len(title) - 5))


def print_ok(message: str) -> None:
    print(f"[OK] {message}")


def print_error(message: str) -> None:
    print(f"[ERREUR] {message}")


def print_info(message: str) -> None:
    print(f"  {message}")


def ask_line(prompt: str, default: Optional[str] = None, allow_empty: bool = False) -> str:
    """Demande une ligne. Entrée seule = valeur par défaut (si elle existe)."""
    suffix = f" [{default}]" if default is not None else ""
    value = input(f"{prompt}{suffix} : ").strip()
    if not value and default is not None:
        return default
    if not value and not allow_empty:
        raise ValueError("Ce champ ne peut pas être vide.")
    return value


def ask_int(prompt: str, default: Optional[int] = None) -> int:
    """Demande un entier ; Entrée seule = valeur par défaut (si elle existe)."""
    suffix = f" [{default}]" if default is not None else ""
    raw = input(f"{prompt}{suffix} : ").strip()
    if not raw and default is not None:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f"« {raw} » n'est pas un entier valide.") from None


def ask_text(prompt: str = "Texte") -> str:
    """Demande un texte : chemin de fichier, ou saisie multiligne (ligne vide = fin)."""
    path = input(f"{prompt} - chemin d'un fichier (Entrée pour saisir le texte) : ").strip()
    if path:
        return read_text_file(path)
    print("Saisissez le texte, terminez par une ligne vide :")
    lines = []
    while True:
        line = input()
        if not line:
            break
        lines.append(line)
    text = "\n".join(lines)
    if not text.strip():
        raise ValueError("Le texte ne peut pas être vide.")
    return text


def run_menu(title: str, subtitle: str, entries: List[MenuEntry],
             back_label: str = "Retour") -> None:
    """Affiche un menu numéroté (1..N) et exécute le choix, jusqu'à « Retour » (0).

    Les erreurs de saisie (ValueError, fichier introuvable...) affichent un
    message clair et ne font jamais planter le programme.
    """
    while True:
        print_banner(title, subtitle)
        for number, (label, _) in enumerate(entries, start=1):
            print(f" {number:2d}. {label}")
        print(f"  0. {back_label}")
        print("+" + "=" * (WIDTH - 2) + "+")
        choice = input("Votre choix : ").strip().lower()
        if choice in ("0", "q"):
            return
        if not choice.isdigit() or not 1 <= int(choice) <= len(entries):
            print_error(f"Choix invalide : entrez un nombre de 0 à {len(entries)}.")
            continue
        try:
            entries[int(choice) - 1][1]()
        except (ValueError, FileNotFoundError, RuntimeError, OSError) as error:
            print_error(str(error))
