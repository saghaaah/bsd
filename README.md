# CryptoBox — TP3 · RSA jouet et empreintes SHA-256

Groupe 45 · Outil en Python (bibliothèque standard uniquement). Le TP3 **étend** le CryptoBox des TP précédents : le TP2 (Vigenère) reste entièrement disponible. L'ancien README du TP2 est conservé dans [`README_TP2.md`](README_TP2.md).

## 1. Présentation de CryptoBox

CryptoBox est un outil de cryptographie en terminal, écrit « à la main » pour comprendre les algorithmes :

| TP | Contenu |
|---|---|
| TP2 | chiffrement/déchiffrement de Vigenère, casseur fréquentiel, bonus longueur de clé inconnue |
| **TP3** | **RSA jouet** (clés, chiffrement de nombres et de mots, casse avec la clé publique) et **empreintes SHA-256** (texte, fichier, comparaison de fichiers, recherche exhaustive d'un mot de passe) |

Aucun outil externe n'a servi à résoudre les challenges : les trois flags du TP3 sont recalculés à chaque exécution par les fonctions du projet et ne sont écrits nulle part dans le code.

## 2. Objectif du TP3

1. Coder RSA à la main (génération de clés, puissance modulaire, chiffrement lettre par lettre) sans bibliothèque RSA ni `pow(a, b, n)`.
2. Calculer des empreintes SHA-256 avec `hashlib` : d'un texte, d'un fichier, et comparer deux fichiers.
3. Résoudre trois challenges du groupe 45 avec ces outils : un message RSA avec clé privée, un message RSA à casser avec la clé publique seule, et (bonus) un mot de passe à retrouver depuis son empreinte.

## 3. Fonctionnalités

**Partie A · RSA jouet** (`rsa.py`, menu « TP3 - RSA jouet »)

- Générer une paire de clés à partir de `p`, `q`, `e` : `n = p × q`, `φ(n) = (p−1)(q−1)`, vérification de `e`, recherche de `d` ; p et q doivent être premiers et différents.
- Puissance modulaire manuelle (`power_mod`), plus une version optimisée facultative (`power_mod_fast`).
- Chiffrer / déchiffrer un nombre (`0 ≤ m < n`, sinon message d'erreur explicite).
- Chiffrer un mot lettre par lettre (A = 0 … Z = 25 ; un mot de 8 lettres donne 8 nombres) et déchiffrer une suite de nombres en lettres. `n` doit être supérieur à 25. Les lettres sont mises en majuscules, accents retirés ; **tout autre caractère, espace compris, est refusé avec un message clair** (le sujet ne définit pas de code pour l'espace).
- Casser une clé publique `(n, e)` : factorisation, `φ(n)`, `d`.

**Partie B · SHA-256** (`hashing.py`, menu « TP3 - Empreintes SHA-256 »)

- Empreinte d'un texte (le texte vide est accepté).
- Empreinte d'un fichier, lu en binaire par blocs de 64 Kio (le fichier n'est jamais chargé entièrement en mémoire).
- Comparaison de deux fichiers : « FICHIERS IDENTIQUES » ou « FICHIERS DIFFÉRENTS OU MODIFIÉS ».
- Bonus : recherche exhaustive d'un mot de passe de 4 majuscules (AAAA → ZZZZ) avec affichage du mot trouvé et du temps d'exécution.

**Interface** : le menu existant en terminal a été conservé (même style) et organisé en sections ; le TP2 est le sous-menu n°1, le TP3 occupe les sous-menus 2 et 3, et l'option 4 résout directement les challenges du groupe 45. Chaque champ propose, quand c'est possible, une valeur par défaut (Entrée pour l'accepter) : après avoir généré une paire de clés, les écrans de chiffrement reprennent automatiquement `n`, `e` et `d`. Les erreurs de saisie affichent `[ERREUR] ...` et ne font pas planter le programme. Le choix d'une interface en terminal plutôt que graphique est volontaire : c'était le design du CryptoBox existant.

## 4. Organisation des fichiers et architecture

```
CryptoBox/
├── main.py              point d'entrée : menu principal et options --challenges / --challenges-tp3
├── ui.py                éléments d'interface partagés (cadres, saisies, boucle de menu, erreurs)
├── menu_tp2.py          sous-menu TP2 (Vigenère) — actions déplacées depuis l'ancien main.py
├── menu_rsa.py          sous-menu TP3 · RSA jouet (mémorise la dernière paire de clés)
├── menu_hash.py         sous-menu TP3 · SHA-256, fichiers, bonus
├── rsa.py               TP3 · logique RSA (aucune saisie/affichage)
├── hashing.py           TP3 · logique SHA-256 et recherche exhaustive (aucune saisie/affichage)
├── challenges_tp3.py    TP3 · résolution des 3 challenges du groupe 45
├── vigenere.py          TP2 · chiffrement/déchiffrement de Vigenère            (inchangé)
├── cracker.py           TP2 · casseur fréquentiel et bonus                     (inchangé)
├── readability.py       TP2 · indicateurs de lisibilité du français            (inchangé)
├── challenges.py        TP2 · challenges du groupe 45                          (inchangé)
├── utils.py             normalisation du texte, alphabet                       (inchangé)
├── data/                textes chiffrés du TP2
├── tests/               83 tests automatiques (TP2 + TP3)
├── exemples/            sorties réelles, captures, petits fichiers de démonstration
├── README.md            ce fichier
├── README_TP2.md        archive du README du TP2
└── requirements.txt
```

Principe d'architecture : la **logique** (`rsa.py`, `hashing.py`, `vigenere.py`, `cracker.py`) ne fait ni `input()` ni `print()` ; les **menus** (`menu_*.py`) s'occupent de l'interaction ; `main.py` les assemble. Les modules du TP2 n'ont pas été modifiés : seul l'ancien `main.py` a été découpé (ses fonctions vivent maintenant dans `menu_tp2.py` et `ui.py`, avec le même comportement).

## 5. Prérequis et dépendances

- Python **3.8 ou plus récent** (développé et testé avec Python 3.13 ; les versions plus anciennes n'ont pas été essayées).
- **Aucune dépendance externe** : seulement la bibliothèque standard (`hashlib`, `itertools`, `time`, `unittest`...). `requirements.txt` ne liste que `pytest`, facultatif.

## 6. Installation et lancement

```bash
unzip CryptoBox.zip && cd CryptoBox     # décompresser et entrer dans le dossier

python main.py                          # menu interactif
python main.py --challenges-tp3         # résout directement les 3 challenges du TP3
python main.py --challenges             # challenges du TP2 (Vigenère)
python -m unittest discover -s tests -v # lance les 83 tests
```

Sous Windows ou macOS, remplacer `python` par `python3` ou `py` si besoin. Trois petits fichiers de démonstration (`exemples/fichier_a.txt`, `fichier_b.txt` identiques, `fichier_c.txt` modifié) permettent d'essayer la comparaison de fichiers.

## 7. Fonctionnement du RSA jouet

On choisit deux nombres premiers `p` et `q` et un exposant `e`.

- `n = p × q` (le module) et `φ(n) = (p − 1)(q − 1)`.
- `e` doit être premier avec `φ(n)`.
- `d` est l'inverse de `e` modulo `φ(n)` : `(e × d) mod φ(n) = 1`.
- **Clé publique** `(n, e)`, **clé privée** `(n, d)`.
- Chiffrement : `c = m^e mod n`. Déchiffrement : `m = c^d mod n`.

Pourquoi ça marche : `e × d = 1 + k × φ(n)`, donc `c^d = m^(e·d) = m × (m^φ(n))^k ≡ m (mod n)` d'après le théorème d'Euler (pour `m` premier avec `n` ; la propriété reste vraie pour tout `m` quand `n` est le produit de deux premiers distincts).

Exemple du sujet, `p = 5, q = 11, e = 3` : `n = 55`, `φ = 4 × 10 = 40`, `d = 27` (car `3 × 27 = 81 = 2 × 40 + 1`). Chiffrer 9 : `9³ = 729 = 13 × 55 + 14`, donc `c = 14`. Déchiffrer 14 : `14²⁷ mod 55 = 9`.

**Mots** : chaque lettre devient son rang (A = 0 … Z = 25) puis est chiffrée **séparément**. `BSD` = (1, 18, 3) devient `1 2 27` avec `n = 55, e = 3`. C'est pourquoi `n` doit dépasser 25 : sinon deux lettres auraient la même valeur modulo `n` et le déchiffrement serait ambigu.

## 8. Algorithme de puissance modulaire

Version imposée par le sujet (`power_mod`) :

```
r = 1
répéter e fois :  r = (r × m) mod n
retourner r
```

À chaque tour on réduit modulo `n`, donc `r` reste toujours plus petit que `n` : on ne manipule jamais le nombre gigantesque `m^e`. Le coût est de `e` multiplications (5 891 pour `d = 5891` : instantané).

Optimisation facultative (`power_mod_fast`) : « carré-multiplication ». On lit l'exposant en binaire ; à chaque bit on met la base au carré et, si le bit vaut 1, on multiplie le résultat par la base. Il suffit alors d'environ `log₂(e)` étapes. Elle n'utilise que `*`, `%` et `>>` (pas de `pow`) et les tests vérifient qu'elle donne exactement les mêmes résultats que la version du sujet. **Les menus et les challenges utilisent la version imposée.**

## 9. Calcul de d

Méthode du sujet : essayer `d = 1, 2, 3, …` jusqu'à `(e × d) mod φ(n) = 1` (`find_private_exponent`). Avant cela, on vérifie que `e` est valide : `1 < e < φ(n)` et **aucun entier de 2 à e ne divise à la fois `e` et `φ(n)`** (donc `e` et `φ(n)` n'ont pas de diviseur commun autre que 1). Si `e` est valide, un inverse existe forcément dans `[1, φ(n) − 1]` : la recherche s'arrête. On obtient le plus petit `d` positif ; tout `d + k·φ(n)` fonctionnerait aussi.

Exemple, `e = 17`, `φ = 3120` (clés de 61 et 53) : le premier `d` qui convient est `2753` (`17 × 2753 = 46801 = 15 × 3120 + 1`).

## 10. Explication de SHA-256

SHA-256 est une fonction de hachage : elle transforme n'importe quel contenu en une empreinte de **256 bits** (64 caractères hexadécimaux). Principe : le contenu est complété (un bit 1, des zéros, puis sa longueur sur 64 bits) pour former des blocs de 512 bits ; chaque bloc passe dans une fonction de compression de 64 tours qui met à jour un état de huit mots de 32 bits ; l'état final est l'empreinte. Propriétés utiles ici :

- **déterministe** : même contenu, même empreinte ;
- **effet avalanche** : un seul octet modifié change complètement l'empreinte (voir `fichier_a.txt` / `fichier_c.txt`, qui ne diffèrent que d'un caractère) ;
- **à sens unique** : on ne retrouve pas le contenu depuis l'empreinte, on peut seulement essayer des candidats ;
- ce n'est **pas** du chiffrement : il n'y a pas de clé et rien à « déchiffrer ».

Le projet utilise `hashlib.sha256` (autorisé par le sujet) ; un texte est encodé en UTF-8 avant le hachage.

## 11. Comparaison de fichiers

`compare_files` calcule l'empreinte SHA-256 des deux fichiers (lus par blocs de 64 Kio, en mode binaire, donc valable pour tout type de fichier et sans charger le fichier en mémoire) puis compare les deux empreintes : égales → « FICHIERS IDENTIQUES » ; différentes → « FICHIERS DIFFÉRENTS OU MODIFIÉS ». Un seul octet de différence suffit à changer l'empreinte. Deux fichiers différents avec la même empreinte (collision) sont théoriquement possibles mais, pour SHA-256, aucune n'est connue : en pratique, empreintes égales signifie contenus identiques.

## 12. Recherche exhaustive du bonus

Le mot de passe a exactement 4 lettres majuscules : il y a `26⁴ = 456 976` possibilités. `bruteforce_sha256` teste les candidats dans l'ordre **AAAA, AAAB, AAAC, …, AAAZ, AABA, …, ZZZZ** (la dernière lettre varie le plus vite). Pour chacun : génération du mot, calcul du SHA-256, comparaison avec l'empreinte cible ; arrêt à la première correspondance. Le programme affiche le mot trouvé, le nombre d'essais et le temps d'exécution. Les tests vérifient l'ordre (AAAA = 1ᵉʳ essai, AAAB = 2ᵉ, AABA = 27ᵉ, BAAA = 17 577ᵉ) et le cas « aucun résultat ».

## 13. Résultats des tests obligatoires

Obtenus par `python -m unittest discover -s tests -v` : **83 tests, tous réussis** (sortie complète : `exemples/sortie_tests.txt`).

| Test imposé | Attendu | Résultat |
|---|---|---|
| RSA `p=5, q=11, e=3` | n = 55, φ = 40, d = 27 | réussi |
| Chiffrer 9 / déchiffrer 14 | 14 / 9 | réussi |
| Chiffrer `BSD` | `1 2 27` | réussi |
| RSA `p=61, q=53, e=17` | n = 3233, d = 2753 | réussi |
| Chiffrer 65 | 2790 | réussi |
| SHA-256 de `abc` | `ba7816bf…0015ad` | réussi |
| SHA-256 du texte vide | `e3b0c442…b855` | réussi |
| SHA-256 de `BSD` | `49d9777d…266d93` | réussi |

Tests complémentaires : puissance modulaire manuelle comparée à `(m ** e) % n` (référence exacte) et à la version rapide ; validité de `e` ; refus de p/q non premiers ; nombres hors limites ; mots refusés (espace, chiffre, vide) ; `n ≤ 25` refusé ; aller-retour sur tout l'alphabet ; hachage d'un fichier binaire de 3 Mo comparé à `hashlib` sur le contenu entier ; fichiers identiques / différents d'un seul octet ; fichier introuvable ou dossier ; ordre et arrêt de la recherche exhaustive ; **non-régression du TP2** (`python main.py` lancé réellement : chiffrer, déchiffrer et casser du Vigenère depuis le nouveau menu, plus les 34 tests d'origine) ; erreurs de saisie qui ne plantent pas le programme.

**Captures** : `exemples/captures/` contient 6 sessions réelles de `python main.py` (fichiers `.txt` avec les saisies) et leur rendu en image `.png`. Ce ne sont pas des captures d'écran du système : ce sont les transcriptions d'une vraie exécution dans un pseudo-terminal, dessinées ensuite en image. Pour votre rendu, vous pouvez refaire de vraies captures d'écran en lançant les mêmes commandes.

## 14. Les trois flags du groupe 45

Obtenus par `python main.py --challenges-tp3` (sortie complète : `exemples/captures/06_challenges_tp3.txt`), et vérifiés : le mot du flag 2 rechiffré avec la clé publique redonne exactement les nombres du sujet ; l'empreinte du mot de passe du bonus est bien l'empreinte cible.

| Challenge | Méthode | Réponse |
|---|---|---|
| Flag RSA (`n = 7373`, `d = 5891`) | déchiffrement des 8 nombres avec la clé privée | **`QCZIIHVJ`** (`BSD{QCZIIHVJ}`) |
| Flag casse RSA (`n = 2987`, `e = 11`) | `n = 29 × 103`, `φ = 2856`, `d = 779`, déchiffrement | **`ILDDNQPI`** (`BSD{ILDDNQPI}`) |
| Bonus (empreinte `52eb1e68…ecd8c`) | recherche exhaustive AAAA → ZZZZ | **`TZFI`** (`BSD{TZFI}`), trouvé au 350 983ᵉ essai |

Le temps de la recherche dépend de la machine (de l'ordre de 0,2 à 0,4 seconde pour nos exécutions).

## 15. Limites et précautions

- **Ce RSA n'est pas sécurisé et ne doit jamais protéger de vraies données.** Avec `n = 2987`, la factorisation prend un instant (c'est précisément le flag 2) ; un vrai RSA utilise des modules de 2048 bits ou plus, impossibles à factoriser.
- **Chiffrer lettre par lettre est une simple substitution** : une même lettre donne toujours le même nombre (les deux `I` de `ILDDNQPI` donnent `641`). Il est donc cassable par analyse de fréquences, même sans factoriser `n`. De plus il n'y a que 26 messages possibles par lettre : un attaquant peut chiffrer les 26 lettres avec la clé publique et comparer.
- Un vrai RSA utilise un **remplissage aléatoire (padding)** et des bibliothèques éprouvées ; on ne code jamais soi-même la cryptographie en production (principe vu en cours).
- Le `d` retrouvé est le plus petit inverse ; la recherche par essais successifs est volontairement naïve (coût proportionnel à `φ(n)`).
- **SHA-256 seul ne convient pas pour stocker des mots de passe.** Il est très rapide (c'est pourquoi le bonus est trouvé en une fraction de seconde) ; on utilise en pratique un sel et des fonctions volontairement lentes (bcrypt, scrypt, Argon2). Ici l'espace de recherche est minuscule (456 976 mots de passe possibles).
- La comparaison de fichiers par empreinte prouve l'égalité de contenu, pas l'identité du nom, des dates ou des droits d'accès.
- Seule la plateforme Python 3.13 sous Linux a été utilisée pour les tests ; le code n'utilise aucune fonctionnalité propre à un système.
# bsd
