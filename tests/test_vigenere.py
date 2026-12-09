"""Tests de la partie A : chiffrement / déchiffrement de Vigenère.

Lancement (depuis la racine du projet) :
    python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import letters_only, normalize_text  # noqa: E402
from vigenere import vigenere_decrypt, vigenere_encrypt  # noqa: E402


class TestExemplesDuSujet(unittest.TestCase):
    """Les deux exemples imposés par l'énoncé."""

    def test_cle_cle(self):
        self.assertEqual(vigenere_encrypt("ATTAQUE A L'AUBE", "CLE"),
                         "CEXCBYG L P'CFFG")

    def test_cle_tp(self):
        self.assertEqual(vigenere_encrypt("LA CLE, 14H", "TP"), "EP VAX, 14W")

    def test_dechiffrement_des_exemples(self):
        self.assertEqual(vigenere_decrypt("CEXCBYG L P'CFFG", "CLE"),
                         "ATTAQUE A L'AUBE")
        self.assertEqual(vigenere_decrypt("EP VAX, 14W", "TP"), "LA CLE, 14H")


class TestConventions(unittest.TestCase):
    def test_normalisation_accents_et_majuscules(self):
        self.assertEqual(normalize_text("Clé à l'école"), "CLE A L'ECOLE")

    def test_ligatures(self):
        self.assertEqual(normalize_text("cœur Æsir"), "COEUR AESIR")

    def test_texte_accentue_chiffre_comme_texte_normalise(self):
        self.assertEqual(vigenere_encrypt("Clé à l'école", "CLE"),
                         vigenere_encrypt("CLE A L'ECOLE", "CLE"))

    def test_cle_n_avance_que_sur_les_lettres(self):
        # Avec la clé « BC » : A->B, (espaces/chiffres ignorés), A->C, A->B
        self.assertEqual(vigenere_encrypt("A  1 ,A.A", "BC"), "B  1 ,C.B")

    def test_non_alphabetiques_recopies(self):
        text = "12, 34 ; (56) !?"
        self.assertEqual(vigenere_encrypt(text, "CLE"), text)

    def test_retours_a_la_ligne_conserves(self):
        self.assertEqual(vigenere_encrypt("A\nA", "BC"), "B\nC")

    def test_cle_en_minuscules_et_accentuee(self):
        self.assertEqual(vigenere_encrypt("ATTAQUE", "clé"),
                         vigenere_encrypt("ATTAQUE", "CLE"))

    def test_cle_a_est_l_identite(self):
        self.assertEqual(vigenere_encrypt("BONJOUR", "A"), "BONJOUR")

    def test_wrap_modulo_26(self):
        self.assertEqual(vigenere_encrypt("Z", "B"), "A")
        self.assertEqual(vigenere_decrypt("A", "B"), "Z")


class TestAllerRetour(unittest.TestCase):
    def test_decrypt_inverse_de_encrypt(self):
        text = "Voilà un message, avec des chiffres : 2026 !"
        for key in ("A", "TP", "CLE", "DVTAJ", "VIGENERECLE"):
            with self.subTest(key=key):
                self.assertEqual(vigenere_decrypt(vigenere_encrypt(text, key), key),
                                 normalize_text(text))

    def test_longueur_et_ponctuation_preservees(self):
        text = "Hello, monde !"
        encrypted = vigenere_encrypt(text, "CLE")
        self.assertEqual(len(encrypted), len(text))
        self.assertEqual([c for c in encrypted if not c.isalpha()],
                         [c for c in text if not c.isalpha()])


class TestErreurs(unittest.TestCase):
    def test_cle_vide(self):
        with self.assertRaises(ValueError):
            vigenere_encrypt("TEXTE", "")

    def test_cle_avec_chiffre_ou_espace(self):
        for bad_key in ("AB1", "A B", "CL!"):
            with self.subTest(key=bad_key), self.assertRaises(ValueError):
                vigenere_encrypt("TEXTE", bad_key)

    def test_texte_vide(self):
        for empty in ("", "   ", "\n"):
            with self.subTest(text=repr(empty)), self.assertRaises(ValueError):
                vigenere_decrypt(empty, "CLE")

    def test_letters_only(self):
        self.assertEqual(letters_only("Été, 12h !\nOk"), "ETEHOK")


if __name__ == "__main__":
    unittest.main()
