"""Tests du TP3 · partie A : RSA jouet.

Lancement (depuis la racine du projet) :
    python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rsa import (crack_public_key, decrypt_number, decrypt_numbers, encrypt_number,  # noqa: E402
                 encrypt_word, factorize, find_private_exponent, generate_keys,
                 is_prime, is_valid_exponent, parse_numbers, power_mod, power_mod_fast)


class TestTestsImposesParLeSujet(unittest.TestCase):
    def test_test1_p5_q11_e3(self):
        keys = generate_keys(5, 11, 3)
        self.assertEqual((keys.n, keys.phi, keys.d), (55, 40, 27))
        self.assertEqual(encrypt_number(9, keys.e, keys.n), 14)
        self.assertEqual(decrypt_number(14, keys.d, keys.n), 9)
        self.assertEqual(encrypt_word("BSD", keys.e, keys.n), [1, 2, 27])

    def test_test2_p61_q53_e17(self):
        keys = generate_keys(61, 53, 17)
        self.assertEqual((keys.n, keys.d), (3233, 2753))
        self.assertEqual(encrypt_number(65, keys.e, keys.n), 2790)
        self.assertEqual(decrypt_number(2790, keys.d, keys.n), 65)


class TestGenerationDesCles(unittest.TestCase):
    def test_e_valide_selon_le_sujet(self):
        self.assertTrue(is_valid_exponent(3, 40))
        self.assertFalse(is_valid_exponent(5, 40))   # 5 divise e et 40
        self.assertFalse(is_valid_exponent(4, 40))   # 2 divise 4 et 40
        self.assertFalse(is_valid_exponent(1, 40))
        self.assertFalse(is_valid_exponent(40, 40))

    def test_d_inverse_de_e(self):
        for p, q, e in ((5, 11, 3), (61, 53, 17), (29, 103, 11)):
            with self.subTest(p=p, q=q, e=e):
                keys = generate_keys(p, q, e)
                self.assertEqual((keys.e * keys.d) % keys.phi, 1)
                self.assertEqual(keys.d, find_private_exponent(e, keys.phi))

    def test_primalite(self):
        self.assertEqual([x for x in range(2, 20) if is_prime(x)], [2, 3, 5, 7, 11, 13, 17, 19])
        self.assertFalse(is_prime(1))

    def test_erreurs(self):
        for p, q, e in ((4, 11, 3), (5, 9, 3), (7, 7, 3), (5, 11, 5), (5, 11, 1), (5, 11, 40),
                        (2, 3, 2)):
            with self.subTest(p=p, q=q, e=e), self.assertRaises(ValueError):
                generate_keys(p, q, e)


class TestPuissanceModulaire(unittest.TestCase):
    def test_exemples(self):
        self.assertEqual(power_mod(9, 3, 55), 14)
        self.assertEqual(power_mod(65, 17, 3233), 2790)
        self.assertEqual(power_mod(5, 0, 7), 1)
        self.assertEqual(power_mod(0, 5, 7), 0)

    def test_comparaison_avec_calcul_exact(self):
        """Référence indépendante : (m ** e) % n avec de grands entiers Python."""
        for n in (55, 3233, 7373):
            for m in range(0, 30):
                for exponent in (0, 1, 2, 3, 17, 27):
                    with self.subTest(m=m, e=exponent, n=n):
                        expected = (m ** exponent) % n
                        self.assertEqual(power_mod(m, exponent, n), expected)
                        self.assertEqual(power_mod_fast(m, exponent, n), expected)

    def test_version_rapide_identique_sur_grand_exposant(self):
        self.assertEqual(power_mod_fast(2000, 5891, 7373), power_mod(2000, 5891, 7373))

    def test_arguments_invalides(self):
        with self.assertRaises(ValueError):
            power_mod(2, -1, 7)
        with self.assertRaises(ValueError):
            power_mod(2, 3, 1)


class TestNombresEtMots(unittest.TestCase):
    def setUp(self):
        self.keys = generate_keys(61, 53, 17)

    def test_aller_retour_nombre(self):
        for m in (0, 1, 25, 65, 1000, 3232):
            with self.subTest(m=m):
                c = encrypt_number(m, self.keys.e, self.keys.n)
                self.assertEqual(decrypt_number(c, self.keys.d, self.keys.n), m)

    def test_nombre_hors_limites(self):
        for bad in (-1, 3233, 5000):
            with self.subTest(m=bad), self.assertRaises(ValueError):
                encrypt_number(bad, self.keys.e, self.keys.n)

    def test_mot_de_8_lettres_donne_8_nombres(self):
        numbers = encrypt_word("BONJOURS", self.keys.e, self.keys.n)
        self.assertEqual(len(numbers), 8)
        self.assertEqual(decrypt_numbers(numbers, self.keys.d, self.keys.n), "BONJOURS")

    def test_aller_retour_alphabet_complet(self):
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        numbers = encrypt_word(alphabet, self.keys.e, self.keys.n)
        self.assertEqual(decrypt_numbers(numbers, self.keys.d, self.keys.n), alphabet)

    def test_minuscules_et_accents_normalises(self):
        self.assertEqual(encrypt_word("été", self.keys.e, self.keys.n),
                         encrypt_word("ETE", self.keys.e, self.keys.n))

    def test_caracteres_refuses_avec_message_clair(self):
        for bad_word in ("BON JOUR", "ABC1", "A-B", ""):
            with self.subTest(word=bad_word), self.assertRaises(ValueError):
                encrypt_word(bad_word, self.keys.e, self.keys.n)
        with self.assertRaisesRegex(ValueError, "espace"):
            encrypt_word("A B", self.keys.e, self.keys.n)

    def test_n_doit_depasser_25(self):
        small = generate_keys(3, 5, 3)  # n = 15
        with self.assertRaisesRegex(ValueError, "n > 25"):
            encrypt_word("AB", small.e, small.n)
        with self.assertRaisesRegex(ValueError, "n > 25"):
            decrypt_numbers([1, 2], small.d, small.n)

    def test_dechiffrement_hors_alphabet_refuse(self):
        # 65 n'est pas une lettre (0 à 25) : le message d'erreur doit le dire
        c = encrypt_number(65, self.keys.e, self.keys.n)
        with self.assertRaisesRegex(ValueError, "pas une lettre"):
            decrypt_numbers([c], self.keys.d, self.keys.n)

    def test_parse_numbers(self):
        self.assertEqual(parse_numbers(" 1  2,3;27 "), [1, 2, 3, 27])
        for bad in ("", "  ", "12 abc", "-5", "3.5"):
            with self.subTest(text=bad), self.assertRaises(ValueError):
                parse_numbers(bad)


class TestCasseRsa(unittest.TestCase):
    def test_factorisation(self):
        self.assertEqual(factorize(55), (5, 11))
        self.assertEqual(factorize(3233), (53, 61))
        self.assertEqual(factorize(2987), (29, 103))

    def test_factorisation_refusee(self):
        for bad in (13, 49, 30, 4, 0):  # premier, carré, 3 facteurs, trop petit
            with self.subTest(n=bad), self.assertRaises(ValueError):
                factorize(bad)

    def test_retrouve_la_cle_privee(self):
        original = generate_keys(61, 53, 17)
        cracked = crack_public_key(original.n, original.e)
        self.assertEqual((cracked.p, cracked.q, cracked.d), (53, 61, original.d))
        message = encrypt_word("SECRET", original.e, original.n)
        self.assertEqual(decrypt_numbers(message, cracked.d, cracked.n), "SECRET")


if __name__ == "__main__":
    unittest.main()
