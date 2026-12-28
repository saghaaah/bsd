"""Commande « interro » de CryptoBox."""
from pathlib import Path

DONNEES = Path(__file__).parent / "donnees"


def ajouter_commande(sub):
    p = sub.add_parser("interro", help="Partie 3 : identification et déchiffrement")
    p.add_argument("--trace", default=DONNEES / "trace.png")
    p.add_argument("--empreintes", default=DONNEES / "empreintes")
    p.add_argument("--message", default=DONNEES / "message.txt")
    p.add_argument("--annoter", metavar="FICHIER.png", help="bonus : empreinte annotée")


def executer(a):
    # import ici : les autres parties restent utilisables sans OpenCV
    from . import biometrie
    from .dechiffrement import extraire_code, vigenere_dechiffrer

    trace = biometrie.charger(a.trace)
    resultats = biometrie.comparer(trace, a.empreintes)
    print("Rang  Clé          Score")
    for rang, (cle, s) in enumerate(resultats, 1):
        print(f"{rang:4d}  {cle:<12} {s:.4f}")

    coupable = biometrie.identifier(resultats)
    if coupable is None:
        print(f"\nAucun score > {biometrie.SEUIL:.2f}.\nRéponse : INCONNU")
        return
    clair = vigenere_dechiffrer(Path(a.message).read_text(encoding="utf-8"), coupable)
    print(f"\nCoupable : {coupable} (score > {biometrie.SEUIL:.2f})")
    print(f"Message déchiffré :\n{clair.strip()}")
    print(f"Code final : {extraire_code(clair) or 'introuvable'}")
    if a.annoter:
        fichier = Path(a.empreintes) / f"{coupable}.png"
        biometrie.annoter(trace, biometrie.charger(fichier), a.annoter)
        print(f"Empreinte annotée : {a.annoter}")
