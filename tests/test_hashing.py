"""Tests du TP3 · partie B : SHA-256, fichiers et recherche exhaustive.

Lancement (depuis la racine du projet) :
    python -m unittest discover -s tests -v
"""

import hashlib
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hashing import (FILE_CHUNK_SIZE, bruteforce_sha256, compare_files,  # noqa: E402
                     normalize_hex_digest, sha256_file, sha256_text)

HASH_ABC = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
HASH_VIDE = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
HASH_BSD = "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93"


class TestEmpreintesDeTexte(unittest.TestCase):
    def test_valeurs_imposees(self):
        self.assertEqual(sha256_text("abc"), HASH_ABC)
        self.assertEqual(sha256_text(""), HASH_VIDE)
        self.assertEqual(sha256_text("BSD"), HASH_BSD)

    def test_sensible_a_la_casse_et_aux_espaces(self):
        self.assertNotEqual(sha256_text("bsd"), HASH_BSD)
        self.assertNotEqual(sha256_text("BSD "), HASH_BSD)

    def test_accents_utf8(self):
        self.assertEqual(sha256_text("é"), hashlib.sha256("é".encode("utf-8")).hexdigest())

    def test_format_64_hexadecimaux(self):
        self.assertRegex(sha256_text("x"), r"^[0-9a-f]{64}$")


class TestFichiers(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def write(self, name: str, content: bytes) -> str:
        path = os.path.join(self.folder.name, name)
        with open(path, "wb") as stream:
            stream.write(content)
        return path

    def test_fichier_correspond_au_texte(self):
        self.assertEqual(sha256_file(self.write("abc.txt", b"abc")), HASH_ABC)
        self.assertEqual(sha256_file(self.write("vide.txt", b"")), HASH_VIDE)

    def test_contenu_binaire_et_gros_fichier(self):
        """Fichier de ~3 Mo (plus de 40 blocs) contenant tous les octets possibles."""
        data = bytes(range(256)) * 12_345
        path = self.write("gros.bin", data)
        self.assertGreater(len(data), 40 * FILE_CHUNK_SIZE)
        self.assertEqual(sha256_file(path), hashlib.sha256(data).hexdigest())

    def test_taille_de_bloc_sans_influence(self):
        data = b"CryptoBox" * 1000
        path = self.write("a.bin", data)
        expected = hashlib.sha256(data).hexdigest()
        for chunk_size in (1, 7, 4096, 10 ** 6):
            with self.subTest(chunk_size=chunk_size):
                self.assertEqual(sha256_file(path, chunk_size), expected)

    def test_fichiers_identiques(self):
        a = self.write("a.txt", b"meme contenu")
        b = self.write("b.txt", b"meme contenu")
        result = compare_files(a, b)
        self.assertTrue(result.identical)
        self.assertEqual(result.hash_a, result.hash_b)

    def test_fichiers_differents_d_un_seul_octet(self):
        a = self.write("a.txt", b"meme contenu")
        b = self.write("b.txt", b"meme contenU")
        result = compare_files(a, b)
        self.assertFalse(result.identical)
        self.assertNotEqual(result.hash_a, result.hash_b)

    def test_erreurs(self):
        with self.assertRaises(FileNotFoundError):
            sha256_file(os.path.join(self.folder.name, "absent.txt"))
        with self.assertRaises(ValueError):
            sha256_file(self.folder.name)  # un dossier
        with self.assertRaises(FileNotFoundError):
            compare_files(self.write("a.txt", b"x"), os.path.join(self.folder.name, "nope"))
        with self.assertRaises(ValueError):
            sha256_file(self.write("c.txt", b"x"), chunk_size=0)


class TestRechercheExhaustive(unittest.TestCase):
    def test_trouve_un_mot_de_passe_connu(self):
        result = bruteforce_sha256(sha256_text("BSDX"))
        self.assertEqual(result.password, "BSDX")
        self.assertGreater(result.elapsed_seconds, 0)

    def test_ordre_aaaa_aaab_et_arret_immediat(self):
        # AAAA est le premier candidat, AAAB le deuxième, AABA le 27e (26 + 1)
        self.assertEqual(bruteforce_sha256(sha256_text("AAAA")).attempts, 1)
        self.assertEqual(bruteforce_sha256(sha256_text("AAAB")).attempts, 2)
        self.assertEqual(bruteforce_sha256(sha256_text("AABA")).attempts, 27)
        self.assertEqual(bruteforce_sha256(sha256_text("BAAA")).attempts, 26 ** 3 + 1)

    def test_aucun_resultat(self):
        result = bruteforce_sha256(sha256_text("abcd"))  # minuscules : hors alphabet
        self.assertIsNone(result.password)
        self.assertEqual(result.attempts, 26 ** 4)

    def test_autres_longueurs(self):
        self.assertEqual(bruteforce_sha256(sha256_text("OK"), length=2).password, "OK")

    def test_empreinte_invalide(self):
        for bad in ("", "abc", "z" * 64, "a" * 63):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                bruteforce_sha256(bad)
        with self.assertRaises(ValueError):
            bruteforce_sha256(HASH_ABC, length=0)

    def test_majuscules_acceptees_dans_l_empreinte(self):
        self.assertEqual(normalize_hex_digest(HASH_ABC.upper() + "\n"), HASH_ABC)


if __name__ == "__main__":
    unittest.main()
