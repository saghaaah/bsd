"""Tests de la partie B : casseur de Vigenère et bonus (longueur inconnue).

Les challenges du groupe 45 sont aussi vérifiés ici, MAIS les valeurs
attendues ne sont jamais fournies au casseur : elles servent uniquement à
contrôler que le code les retrouve (aller-retour de chiffrement compris).

Lancement (depuis la racine du projet) :
    python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sample_french import SAMPLE_FRENCH_TEXT  # noqa: E402
from challenges import (BONUS_FILE, CHALLENGE1_CIPHERTEXT, CHALLENGE1_KEY,  # noqa: E402
                        CHALLENGE2_FILE, CHALLENGE2_KEY_LENGTH)
from cracker import (METHOD_CHI2, METHOD_FREQUENCY, crack_unknown_length,  # noqa: E402
                     crack_vigenere, first_readable, letter_counts, shift_to_key_letter,
                     split_columns)
from utils import letters_only, normalize_text, read_text_file  # noqa: E402
from vigenere import vigenere_decrypt, vigenere_encrypt  # noqa: E402


class TestEtapesElementaires(unittest.TestCase):
    def test_decoupage_en_colonnes(self):
        self.assertEqual(split_columns("ABCDEFGH", 3), ["ADG", "BEH", "CF"])

    def test_decalage_positif_et_negatif(self):
        self.assertEqual(shift_to_key_letter("H"), 3)   # H - E = 3
        self.assertEqual(shift_to_key_letter("B"), 23)  # B - E = -3 -> +26

    def test_comptage(self):
        counts = letter_counts("AABZ")
        self.assertEqual((counts["A"], counts["B"], counts["Z"], counts["C"]),
                         (2, 1, 1, 0))


class TestCasseurSurAutreTexte(unittest.TestCase):
    """Le casseur doit marcher sur n'importe quel texte français assez long."""

    def test_methode_du_tp_sur_texte_long(self):
        for key in ("CLE", "SOLEIL", "BONJOUR", "MAISON", "ZEBRE", "VIGENERE"):
            with self.subTest(key=key):
                ciphertext = vigenere_encrypt(SAMPLE_FRENCH_TEXT, key)
                result = crack_vigenere(ciphertext, len(key), METHOD_FREQUENCY)
                self.assertEqual(result.key, key)
                self.assertEqual(result.plaintext, normalize_text(SAMPLE_FRENCH_TEXT))

    def test_limite_texte_court_cle_longue(self):
        """Sur 422 lettres et une clé de 8 lettres (~52 lettres par colonne), la
        méthode « lettre la plus fréquente = E » se trompe, alors que le khi-deux
        (amélioration) retrouve la clé : c'est la limite documentée dans le README."""
        short_text = SAMPLE_FRENCH_TEXT[:520]
        key = "AMANDINE"
        ciphertext = vigenere_encrypt(short_text, key)
        self.assertNotEqual(crack_vigenere(ciphertext, 8, METHOD_FREQUENCY).key, key)
        self.assertEqual(crack_vigenere(ciphertext, 8, METHOD_CHI2).key, key)

    def test_ignore_ponctuation_et_espaces_du_chiffre(self):
        ciphertext = vigenere_encrypt(SAMPLE_FRENCH_TEXT, "CLE")
        noisy = ciphertext.replace(" ", " \n  ").replace(",", " , ")
        self.assertEqual(crack_vigenere(noisy, 3).key, "CLE")


class TestErreurs(unittest.TestCase):
    def test_longueur_invalide(self):
        for bad in (0, -2):
            with self.subTest(length=bad), self.assertRaises(ValueError):
                crack_vigenere("ABCDEFGH", bad)

    def test_longueur_superieure_au_texte(self):
        with self.assertRaises(ValueError):
            crack_vigenere("ABC", 5)

    def test_texte_sans_lettres(self):
        with self.assertRaises(ValueError):
            crack_vigenere("1234 !!", 2)

    def test_methode_inconnue(self):
        with self.assertRaises(ValueError):
            crack_vigenere("ABCDEFGH", 2, method="magie")

    def test_bornes_invalides_inconnue(self):
        with self.assertRaises(ValueError):
            crack_unknown_length("ABCDEFGH", 5, 3, verbose=False)


class TestBonusLongueurInconnue(unittest.TestCase):
    def test_plus_petite_longueur_lisible(self):
        key = "SOLEIL"
        ciphertext = vigenere_encrypt(SAMPLE_FRENCH_TEXT, key)
        results = crack_unknown_length(ciphertext, 2, 10, verbose=False)
        self.assertEqual([r.key_length for r in results], list(range(2, 11)))
        best = first_readable(results)
        self.assertEqual((best.key_length, best.key), (6, key))

    def test_multiple_de_la_longueur_ne_gagne_pas(self):
        """Avec L = 3, la longueur 6 est aussi lisible mais 3 doit être retenue."""
        ciphertext = vigenere_encrypt(SAMPLE_FRENCH_TEXT, "CLE")
        best = first_readable(crack_unknown_length(ciphertext, 2, 10, verbose=False))
        self.assertEqual((best.key_length, best.key), (3, "CLE"))


class TestChallengesGroupe45(unittest.TestCase):
    """Exécution réelle sur les données du sujet + contrôles d'intégrité."""

    def test_challenge1_message_de_8_lettres(self):
        flag = vigenere_decrypt(CHALLENGE1_CIPHERTEXT, CHALLENGE1_KEY)
        self.assertEqual(len(flag), 8)
        self.assertEqual(vigenere_encrypt(flag, CHALLENGE1_KEY), CHALLENGE1_CIPHERTEXT)

    def test_challenge2_texte_coherent(self):
        ciphertext = read_text_file(str(CHALLENGE2_FILE))
        self.assertTrue(450 <= len(ciphertext.split()) <= 550)
        result = crack_vigenere(ciphertext, CHALLENGE2_KEY_LENGTH)
        self.assertEqual(len(result.key), CHALLENGE2_KEY_LENGTH)
        self.assertTrue(result.readability.probably_readable)
        self.assertEqual(vigenere_encrypt(result.plaintext, result.key),
                         normalize_text(ciphertext))
        # le khi-deux (méthode indépendante) doit confirmer la même clé
        self.assertEqual(crack_vigenere(ciphertext, CHALLENGE2_KEY_LENGTH, METHOD_CHI2).key,
                         result.key)

    def test_bonus_texte_coherent(self):
        ciphertext = read_text_file(str(BONUS_FILE))
        self.assertTrue(450 <= len(ciphertext.split()) <= 550)
        results = crack_unknown_length(ciphertext, 2, 10, verbose=False)
        best = first_readable(results)
        self.assertIsNotNone(best)
        # une seule longueur donne un texte lisible parmi 2..10
        self.assertEqual(sum(r.readability.probably_readable for r in results), 1)
        self.assertEqual(vigenere_encrypt(best.plaintext, best.key),
                         normalize_text(ciphertext))
        self.assertEqual(len(letters_only(best.plaintext)), len(letters_only(ciphertext)))


if __name__ == "__main__":
    unittest.main()
