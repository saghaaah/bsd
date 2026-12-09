"""Menu TP3 · partie B : empreintes SHA-256 et recherche exhaustive (bonus)."""

from hashing import (bruteforce_sha256, compare_files, normalize_hex_digest,
                     sha256_file, sha256_text)
from ui import ask_line, print_info, print_ok, print_section, run_menu

# Empreinte cible du bonus du groupe 45 (donnée du sujet, proposée par défaut)
GROUP45_TARGET_HASH = "52eb1e686eae5bc3b2b29d34b96fbb886425cd9f2ae1b5b08c2709d3699ecd8c"


def action_hash_text() -> None:
    print_section("Empreinte SHA-256 d'un texte")
    text = input("Texte (Entrée seule = texte vide) : ")
    print_ok(f"SHA-256 : {sha256_text(text)}")


def action_hash_file() -> None:
    print_section("Empreinte SHA-256 d'un fichier")
    path = ask_line("Chemin du fichier")
    print_ok(f"SHA-256 : {sha256_file(path)}")


def action_compare_files() -> None:
    print_section("Comparaison de deux fichiers")
    path_a = ask_line("Chemin du premier fichier")
    path_b = ask_line("Chemin du second fichier")
    result = compare_files(path_a, path_b)
    print_info(f"{path_a} : {result.hash_a}")
    print_info(f"{path_b} : {result.hash_b}")
    if result.identical:
        print_ok("FICHIERS IDENTIQUES : même empreinte SHA-256.")
    else:
        print("[!!] FICHIERS DIFFÉRENTS OU MODIFIÉS : les empreintes ne correspondent pas.")


def action_bruteforce() -> None:
    print_section("Bonus : recherche exhaustive d'un mot de passe (4 majuscules)")
    target = normalize_hex_digest(ask_line("Empreinte cible SHA-256", default=GROUP45_TARGET_HASH))
    print_info("Essai de AAAA, AAAB, AAAC ... jusqu'à ZZZZ (arrêt à la première correspondance)")
    result = bruteforce_sha256(
        target, progress=lambda attempts, candidate: print_info(
            f"... {attempts} essais (dernier candidat : {candidate})"))
    if result.password is None:
        print("[!!] Aucun mot de passe de 4 majuscules ne correspond à cette empreinte.")
    else:
        print_ok(f"Mot de passe trouvé : {result.password}")
    print_info(f"Essais : {result.attempts} | temps d'exécution : {result.elapsed_seconds:.3f} s")


def run_hash_menu() -> None:
    run_menu("TP3 - EMPREINTES SHA-256", "hachage, intégrité des fichiers, bonus", [
        ("Empreinte d'un texte", action_hash_text),
        ("Empreinte d'un fichier", action_hash_file),
        ("Comparer deux fichiers", action_compare_files),
        ("Bonus : rechercher un mot de passe (4 majuscules)", action_bruteforce),
    ])
