# CryptoBox

## Point d'entrée unique

```bash
python cryptobox.py                # menu interactif
python cryptobox.py challenges     # challenges Vigenère (groupe 45)
python cryptobox.py interro        # partie 3 (nécessite requirements-partie3.txt)
python cryptobox.py caesar-enc BONJOUR 3   # aussi : sub-*, trans-*, caesar-brute
python cryptobox.py test           # auto-tests César, substitution, transposition
python -m unittest discover -s tests       # tests Vigenère
```

La bibliothèque standard suffit, sauf pour la partie 3 (`opencv-python`, `numpy`).

# TP2 · Challenge 1 · Déchiffrer avec Vigenère

Groupe 45 · Outil en Python (bibliothèque standard uniquement), continuation de CryptoBox.

## 1. Présentation

CryptoBox est un petit outil en terminal qui :

1. **chiffre** et **déchiffre** avec l'algorithme de Vigenère (partie A) ;
2. **retrouve automatiquement la clé** d'un texte français chiffré lorsque la longueur de la clé est connue (partie B) ;
3. **essaie les longueurs 2 à 10** quand cette longueur est inconnue, et désigne la plus petite qui donne un texte lisible (bonus).

Tout est codé à la main : aucune bibliothèque de cryptographie, aucun outil externe n'a servi à résoudre les challenges. Les flags ne sont **écrits nulle part dans le code** : ils sont recalculés à chaque exécution.

## 2. Prérequis et installation

- Python **3.8 ou plus récent** (testé avec Python 3.13). Vérification : `python --version` (ou `python3 --version`).
- Aucune dépendance : `requirements.txt` ne liste que `pytest` en option.

```bash
# 1. Décompresser l'archive, puis entrer dans le dossier
unzip CryptoBox.zip
cd CryptoBox

# 2. (Facultatif) environnement virtuel
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate

# 3. (Facultatif) installer pytest, inutile pour lancer les tests avec unittest
pip install -r requirements.txt
```

## 3. Lancer le programme

```bash
python main.py                 # menu interactif
python main.py --challenges    # résout directement les challenges du groupe 45
python -m unittest discover -s tests -v    # lance les 34 tests automatiques
```

(Sous Windows ou macOS, remplacer `python` par `python3` ou `py` si besoin.)

Menu :

```
 1. Chiffrer un texte
 2. Déchiffrer un texte avec une clé
 3. Casser Vigenère (longueur de clé connue)
 4. Casser Vigenère (longueur de clé inconnue)
 5. Résoudre automatiquement les challenges du groupe 45
 6. Identifier le coupable (partie 3, interro)
 7. Quitter
```

Pour les options 1 à 4, on peut soit donner le chemin d'un fichier (par ex. `data/challenge2.txt`), soit appuyer sur Entrée et saisir son propre texte (terminé par une ligne vide). Les erreurs (clé vide, clé avec des chiffres, texte vide, longueur incorrecte, fichier introuvable) affichent un message et ne font pas planter le programme.

## 4. Organisation des fichiers

| Fichier | Rôle |
|---|---|
| `main.py` | Menu en terminal et option `--challenges`. Aucune logique de calcul. |
| `vigenere.py` | **Partie A** : `vigenere_encrypt`, `vigenere_decrypt`, validation de la clé. |
| `cracker.py` | **Partie B et bonus** : `crack_vigenere`, `crack_unknown_length`, rapport détaillé. |
| `readability.py` | Indicateurs statistiques de lisibilité (aide à la comparaison du bonus). |
| `utils.py` | Normalisation du texte (majuscules, accents), extraction des lettres, fréquences du français. |
| `challenges.py` | Résolution des 3 challenges du groupe 45 à partir des fonctions ci-dessus. |
| `data/challenge2.txt`, `data/bonus.txt` | Les deux textes chiffrés du sujet. |
| `tests/test_vigenere.py` | Tests de la partie A (exemples du sujet, conventions, erreurs). |
| `tests/test_cracker.py` | Tests de la partie B, du bonus et des challenges. |
| `tests/sample_french.py` | Texte français original servant à tester le casseur sur *un autre texte*. |
| `exemples/` | Sorties réelles du terminal (challenges et tests). |

## 5. Partie A — Vigenère

On numérote les lettres A = 0, B = 1, …, Z = 25. Avec `P` la lettre claire, `K` la lettre de clé et `C` la lettre chiffrée, tout se calcule **modulo 26** :

```
Chiffrement   : C = (P + K) mod 26
Déchiffrement : P = (C − K) mod 26
```

La clé est répétée cycliquement. Conventions du sujet, toutes implémentées dans `vigenere.py` :

- texte en majuscules, accents retirés (`Clé à l'école` → `CLE A L'ECOLE`) ;
- espaces, chiffres et ponctuation recopiés tels quels ;
- **la clé n'avance que sur les lettres** (un compteur `key_position` n'est incrémenté que si le caractère est une lettre).

Exemple : clé `CLE`, texte `ATTAQUE A L'AUBE`.

| Texte | A | T | T | A | Q | U | E | | A | | L | ' | A | U | B | E |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Clé | C | L | E | C | L | E | C | | L | | E | | C | L | E | C |
| Résultat | C | E | X | C | B | Y | G | | L | | P | ' | C | F | F | G |

Les espaces et l'apostrophe ne consomment pas de lettre de clé. Résultat : `CEXCBYG L P'CFFG`, comme dans le sujet.

## 6. Partie B — Casseur fréquentiel (méthode imposée par le TP)

`crack_vigenere(ciphertext, key_length)` suit exactement les étapes de l'énoncé :

1. **Garder uniquement les lettres** du texte chiffré (`letters_only`).
2. **Découper en L colonnes** : colonne 1 = lettres 1, 1+L, 1+2L… ; colonne 2 = lettres 2, 2+L… (en Python : `letters[i::L]`). Chaque colonne a été chiffrée par **une seule** lettre de clé, donc c'est un simple chiffre de César.
3. **Compter les lettres** de chaque colonne.
4. **Repérer la plus fréquente.**
5. **La supposer égale à un E chiffré** (E est la lettre la plus fréquente en français, ~14,7 %).
6. **Décalage = lettre − E** (modulo 26 : si négatif, on ajoute 26) ; ce décalage est le rang de la lettre de clé (A = 0, B = 1…).
7. **Assembler** les L lettres de clé.
8. **Déchiffrer** avec `vigenere_decrypt` de la partie A et vérifier que le texte est lisible.

Exemple tiré du challenge 2, colonne 1 : la lettre la plus fréquente est `V` (72 fois sur 389) ; décalage = V − E = 21 − 4 = 17 → lettre de clé `R`.

`print_crack_report` affiche, pour chaque colonne, les fréquences des 26 lettres, la lettre dominante, le décalage, la lettre de clé, puis la clé finale et le texte déchiffré (voir `exemples/sortie_challenges.txt`).

Le casseur ne dépend pas du texte du sujet : il est testé sur un texte français original (`tests/sample_french.py`) avec 6 clés différentes, de 3 à 8 lettres, et sur un texte contenant du bruit (retours à la ligne, ponctuation).

### Limites de l'hypothèse « la lettre la plus fréquente est E »

- C'est une **statistique**, pas une certitude. Elle suppose que la colonne est un échantillon représentatif du français. Or une colonne ne contient qu'environ 1/L des lettres du texte : avec 450 mots (≈ 2 300 lettres) et L = 6, il reste ≈ 390 lettres par colonne, ce qui suffit largement ; avec un texte court ou une clé longue, ce n'est plus vrai.
- Quand l'échantillon est petit, **S, A, I, N, T ou R** peuvent devancer E, ou lui être égales (en cas d'égalité, le code garde la première lettre dans l'ordre alphabétique et l'affiche). **Une seule colonne fausse** rend la clé fausse et le texte illisible une lettre sur L.
- Le texte peut être atypique (lipogramme, vocabulaire technique, nombreux noms propres, texte très court) et fausser les fréquences.
- L'hypothèse suppose un texte en français : dans une autre langue, la lettre la plus fréquente n'est pas forcément E.
- La longueur de clé doit être la bonne (ou un multiple de la bonne) ; avec une mauvaise longueur, les colonnes mélangent plusieurs décalages et les fréquences sont plates.

**Illustration reproductible** (test `test_limite_texte_court_cle_longue`) : sur 422 lettres du texte d'exemple chiffrées avec la clé `AMANDINE` (≈ 52 lettres par colonne), la méthode du TP trouve `WMANDIJU` (3 lettres fausses sur 8), alors que l'amélioration ci-dessous retrouve `AMANDINE`.

### Amélioration (hors TP) : méthode du khi-deux

Pour être clairement distinguée de la méthode imposée, elle est sélectionnée uniquement avec `method="chi2"` (option 2 dans le menu). Pour chaque colonne, on teste les 26 décalages et on garde celui dont les fréquences se rapprochent le plus de celles du français (distance du khi-deux sur les 26 lettres, pas seulement sur E). Elle est moins sensible au hasard d'un petit échantillon.

**Pour les textes du groupe 45, cette amélioration n'était pas nécessaire** : la méthode du TP trouve directement des textes parfaitement lisibles, et le khi-deux donne exactement les mêmes clés (il sert de contre-vérification indépendante).

## 7. Bonus — longueur de clé inconnue

`crack_unknown_length(ciphertext, min_length=2, max_length=10)` :

1. pour chaque L de 2 à 10, appelle `crack_vigenere` (clé candidate + déchiffrement) ;
2. affiche pour chaque L la clé, un **aperçu du texte** déchiffré et des indicateurs ;
3. retient la **plus petite longueur** qui donne un texte lisible, comme demandé.

Pourquoi « la plus petite » : si la vraie clé a 3 lettres, une clé de 6 lettres (la même répétée deux fois) déchiffre aussi correctement. Les multiples de la bonne longueur marchent donc toujours ; il faut garder le plus petit.

**Indicateur de lisibilité (`readability.py`)** : part des mots appartenant à une liste de mots français très courants (≈ 40 à 60 % pour du français, moins de 15 % pour un texte mal déchiffré), indice de coïncidence (≈ 0,074 en français, ≈ 0,038 pour du hasard) et distance du khi-deux. **Il s'agit d'une aide, pas d'une preuve** : seule la lecture de l'aperçu confirme qu'un texte est lisible, et un texte très court ou atypique peut tromper l'indicateur. Le seuil (30 % de mots courants) est un choix pratique.

## 8. Tests réalisés (34 tests, tous réussis)

```bash
python -m unittest discover -s tests -v
```

| Test | Résultat attendu |
|---|---|
| Clé `CLE`, `ATTAQUE A L'AUBE` | `CEXCBYG L P'CFFG` |
| Clé `TP`, `LA CLE, 14H` | `EP VAX, 14W` |
| Déchiffrement inverse des deux exemples | textes d'origine |
| Accents/majuscules, ligatures, clé qui n'avance que sur les lettres, non-lettres recopiées, modulo 26 | conformes à l'énoncé |
| Clé vide, clé avec chiffre/espace, texte vide, longueur de clé 0 ou > texte, texte sans lettres, méthode inconnue, bornes invalides | `ValueError` |
| Casseur sur un autre texte français (6 clés différentes) | clé et texte retrouvés |
| Limite du casseur (texte court, clé de 8 lettres) | méthode du TP échoue, khi-deux réussit |
| Bonus sur un texte connu (clés `SOLEIL` et `CLE`) | plus petite longueur retenue (6, puis 3) |
| Challenges 1, 2 et bonus | clé recalculée, rechiffrement = texte d'origine, texte lisible |

Sortie complète : `exemples/sortie_tests.txt`.

## 9. Résultats des challenges du groupe 45 (vérifiés)

Obtenus par `python main.py --challenges` (sortie complète : `exemples/sortie_challenges.txt`). Pour chaque résultat, le texte clair a été **rechiffré avec la clé trouvée** et on retrouve exactement le texte chiffré d'origine ; les deux textes déchiffrés sont du français lisible.

| Question | Méthode | Réponse |
|---|---|---|
| Flag Vigenère (clé `DVTAJ`, message `KQJQTJRY`) | `vigenere_decrypt` | **`HVQQKGWF`** (`BSD{HVQQKGWF}`) |
| Flag casseur (L = 6) | `crack_vigenere`, méthode du TP | **`RYRMRG`** (`BSD{RYRMRG}`) |
| Bonus (L inconnue) | `crack_unknown_length` | **`UMYTDG`**, longueur **6** (`BSD{UMYTDG}`) |

Détails du challenge 2 : clés par colonne R, Y, R, M, R, G ; dans chaque colonne la lettre dominante (V, C, V, Q, V, K) apparaît 16 à 21 % du temps et devance largement la deuxième (≈ 9 à 12 %). Le texte déchiffré commence par « UNE ENTREPRISE QUI CONSERVE DES DONNEES PERSONNELLES… ».

Détails du bonus : seule la longueur 6 donne un texte lisible (47,5 % de mots courants, indice de coïncidence 0,084) ; les longueurs 2, 3, 4, 5, 7, 8, 9 et 10 donnent moins de 13 % et du charabia. Le texte déchiffré commence par « LE DESERT N'EST PAS VIDE, CONTRAIREMENT A CE QUE PENSENT CEUX QUI NE L'ONT JAMAIS TRAVERSE… ». La clé n'est pas une répétition d'une clé plus courte, donc 6 est bien la plus petite longueur.

## 10. Pour la présentation orale (questions probables)

- *Pourquoi Vigenère résiste-t-il à l'analyse de fréquence simple ?* Parce qu'une même lettre claire est chiffrée de L façons différentes, ce qui aplatit les fréquences (indice de coïncidence ≈ 0,04 au lieu de 0,074).
- *Pourquoi découper en colonnes ?* Chaque colonne n'utilise qu'une lettre de clé, donc c'est un chiffre de César, cassable par fréquences.
- *Pourquoi E ?* C'est la lettre la plus fréquente du français (~14,7 %).
- *Que se passe-t-il si E n'est pas la plus fréquente ?* La lettre de clé de cette colonne est fausse (voir section 6) ; l'amélioration khi-deux corrige ce cas.
- *Pourquoi la plus petite longueur ?* Les multiples de la bonne longueur marchent aussi (section 7).
- *Comment sait-on que la clé est bonne ?* Le texte déchiffré est lisible et le rechiffrement redonne le texte d'origine.

## Partie 3 — L'interro a fuité : identification biométrique et déchiffrement Vigenère

Équipe 45. La trace retrouvée sur la clé USB est comparée à 49 empreintes, puis la clé du coupable déchiffre le message volé.

### Exécution

```bash
pip install -r requirements-partie3.txt
python cryptobox.py interro
python cryptobox.py interro --annoter annotee.png   # bonus
```

Options : `--trace`, `--empreintes` (dossier de PNG nommés d'après la clé), `--message`.

### Organisation

| Fichier | Rôle |
|---|---|
| `partie3_interro/biometrie.py` | score imposé, classement, seuil, annotation |
| `partie3_interro/dechiffrement.py` | Vigenère et extraction du code |
| `partie3_interro/cli.py` | commande `interro` |
| `partie3_interro/donnees/` | trace, empreintes, message chiffré |

### Méthode et seuil

Images en niveaux de gris, réduites de moitié. Le centre de la trace est recherché dans chaque empreinte (`TM_CCOEFF_NORMED`) pour des angles de -60° à +60° par pas de 3°. **Seuil : 0,60** (imposé). Au-dessus, on a le coupable ; si aucun score ne le dépasse, la réponse est `INCONNU`.

### Résultat

- Coupable : **CITRON**, score **0,7813** (deuxième : ROMARIN, 0,3625)
- Message déchiffré : « LE VRAI SUJET EST SI BIEN CACHE QUE JE L'AI PERDU MOI MEME. LE CODE EST EPINARD. »
- Code : **EPINARD**

### Les pièges

- **Faux jumeau** : une empreinte très ressemblante obtient un score élevé, mais plus bas que celui du vrai doigt. Il faut donc comparer toutes les empreintes et garder le maximum, sans s'arrêter à la première qui paraît proche.
- **Faux doigt** : la trace n'appartient à personne. Le premier du classement existe toujours, c'est pourquoi le seuil est nécessaire.

**Pour notre trace**, aucun des deux cas n'apparaît : CITRON dépasse nettement le seuil et aucun autre score n'atteint 0,37. L'écart de 0,42 avec le deuxième ne laisse pas d'ambiguïté.

### Bonus : où la trace a été prise

![Empreinte CITRON annotée](partie3_interro/empreinte_coupable_annotee.png)

Rouge : zone comparée (centre de la trace). Bleu : emprise estimée de la trace entière.

### Tous les scores

| Rang | Clé | Score |
|---|---|---|
| 1 | CITRON | 0.7813 |
| 2 | ROMARIN (carnet) | 0.3625 |
| 3 | LAVANDE | 0.3438 |
| 4 | MELEZE (carnet) | 0.3393 |
| 5 | BASILIC | 0.3376 |
| 6 | LILAS | 0.3312 |
| 7 | CERISIER | 0.3276 |
| 8 | PIVOINE | 0.3272 |
| 9 | BAMBOU | 0.3078 |
| 10 | MENTHE | 0.3077 |
| 11 | TULIPE (carnet) | 0.3012 |
| 12 | PECHER | 0.2996 |
| 13 | MIMOSA | 0.2988 |
| 14 | PEUPLIER | 0.2971 |
| 15 | BOULEAU | 0.2937 |
| 16 | FUSAIN | 0.2900 |
| 17 | POIVRIER | 0.2876 |
| 18 | MUSCADE | 0.2845 |
| 19 | CUMIN | 0.2841 |
| 20 | ACACIA (carnet) | 0.2791 |
| 21 | CHENE | 0.2755 |
| 22 | ANIS | 0.2753 |
| 23 | TILLEUL | 0.2753 |
| 24 | PLATANE | 0.2709 |
| 25 | PIMENT | 0.2706 |
| 26 | HETRE | 0.2701 |
| 27 | GLYCINE | 0.2695 |
| 28 | CYPRES | 0.2686 |
| 29 | SAFRAN | 0.2624 |
| 30 | GINGEMBRE | 0.2623 |
| 31 | CORIANDRE | 0.2612 |
| 32 | ORCHIDEE | 0.2595 |
| 33 | SEQUOIA | 0.2594 |
| 34 | MYRTILLE | 0.2552 |
| 35 | TAMARIN | 0.2528 |
| 36 | SAPIN | 0.2510 |
| 37 | ORANGER | 0.2503 |
| 38 | CANNELLE | 0.2462 |
| 39 | FRAMBOISE | 0.2452 |
| 40 | AMANDE | 0.2450 |
| 41 | NOYER | 0.2431 |
| 42 | ERABLE | 0.2429 |
| 43 | FIGUIER (carnet) | 0.2387 |
| 44 | COTON | 0.2386 |
| 45 | NOISETTE | 0.2376 |
| 46 | VANILLE | 0.2375 |
| 47 | EBENE | 0.2364 |
| 48 | OLIVIER | 0.2321 |
| 49 | JASMIN | 0.2302 |
