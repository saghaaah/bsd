"""Comparaison d'une trace avec les empreintes (score imposé par l'énoncé)."""
from pathlib import Path

import cv2
import numpy as np

SEUIL = 0.60
ANGLES = range(-60, 61, 3)


def charger(fichier):
    """Équivalent de cv2.imread(fichier, 0), compatible chemins accentués."""
    image = cv2.imdecode(np.fromfile(str(fichier), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise ValueError(f"Image illisible : {fichier}")
    return image


def meilleur_alignement(trace, empreinte):
    """Retourne (score, angle, (x, y)) à l'échelle 1/2."""
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur, angle_opt, position = -1, 0, (0, 0)
    for angle in ANGLES:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, maximum, _, lieu = cv2.minMaxLoc(res)
        if maximum > meilleur:
            meilleur, angle_opt, position = maximum, angle, lieu
    return meilleur, angle_opt, position


def score(trace, empreinte):
    return meilleur_alignement(trace, empreinte)[0]


def comparer(trace, dossier):
    """Liste [(cle, score)] triée par score décroissant. Nom du fichier = clé."""
    fichiers = sorted(Path(dossier).glob("*.png"))
    if not fichiers:
        raise ValueError(f"Aucune empreinte .png dans {dossier}")
    resultats = [(f.stem.upper(), score(trace, charger(f))) for f in fichiers]
    return sorted(resultats, key=lambda r: r[1], reverse=True)


def identifier(resultats, seuil=SEUIL):
    """Clé du coupable, ou None si aucun score ne dépasse le seuil."""
    cle, meilleur = resultats[0]
    return cle if meilleur > seuil else None


def annoter(trace, empreinte, sortie):
    """Bonus : montre sur l'empreinte du coupable où la trace a été prise."""
    s, angle, (x, y) = meilleur_alignement(trace, empreinte)
    h, w = trace.shape
    th, tw = cv2.resize(trace, None, fx=0.5, fy=0.5).shape
    # dimensions de la zone comparée (centre de la trace), à pleine échelle
    cw = 2 * (3 * tw // 4 - tw // 4)
    ch = 2 * (3 * th // 4 - th // 4)
    cx, cy = 2 * x + cw / 2, 2 * y + ch / 2
    image = cv2.cvtColor(empreinte, cv2.COLOR_GRAY2BGR)
    coins = np.float32([[cx - w / 2, cy - h / 2], [cx + w / 2, cy - h / 2],
                        [cx + w / 2, cy + h / 2], [cx - w / 2, cy + h / 2]])
    M = cv2.getRotationMatrix2D((cx, cy), -angle, 1)
    coins = cv2.transform(coins[None], M)[0].astype(np.int32)
    cv2.polylines(image, [coins], True, (255, 0, 0), 2)
    cv2.rectangle(image, (2 * x, 2 * y), (2 * x + cw, 2 * y + ch), (0, 0, 255), 2)
    cv2.putText(image, f"score {s:.4f}  angle {angle} deg", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    ok, tampon = cv2.imencode(".png", image)
    if not ok:
        raise ValueError("Encodage PNG impossible")
    tampon.tofile(str(sortie))
