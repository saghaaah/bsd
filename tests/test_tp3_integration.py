"""Tests d'intégration TP3 : challenges du groupe 45 et menus du terminal.

Les valeurs des flags ne sont jamais fournies aux fonctions : on vérifie
seulement la cohérence des résultats recalculés (rechiffrement, empreinte).

Les tests de menu lancent réellement `python main.py` avec des saisies
simulées, y compris pour vérifier que les fonctionnalités du TP2 marchent
toujours (non-régression).
"""

import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import challenges_tp3 as tp3  # noqa: E402
from hashing import sha256_text  # noqa: E402
from rsa import decrypt_numbers, encrypt_word, generate_keys, parse_numbers  # noqa: E402


class TestChallengesTp3(unittest.TestCase):
    def test_flag1_mot_de_8_lettres_coherent(self):
        numbers = parse_numbers(tp3.FLAG1_CIPHERTEXT)
        word = decrypt_numbers(numbers, tp3.FLAG1_D, tp3.FLAG1_N)
        self.assertEqual(len(word), 8)
        self.assertTrue(word.isalpha() and word.isupper())

    def test_flag2_casse_et_rechiffrement(self):
        numbers = parse_numbers(tp3.FLAG2_CIPHERTEXT)
        from rsa import crack_public_key
        keys = crack_public_key(tp3.FLAG2_N, tp3.FLAG2_E)
        self.assertEqual(keys.p * keys.q, tp3.FLAG2_N)
        word = decrypt_numbers(numbers, keys.d, keys.n)
        self.assertEqual(len(word), 8)
        self.assertEqual(encrypt_word(word, tp3.FLAG2_E, tp3.FLAG2_N), numbers)

    def test_bonus_empreinte_du_mot_trouve(self):
        from hashing import bruteforce_sha256
        result = bruteforce_sha256(tp3.BONUS_TARGET_HASH)
        self.assertIsNotNone(result.password)
        self.assertEqual(len(result.password), 4)
        self.assertEqual(sha256_text(result.password), tp3.BONUS_TARGET_HASH)

    def test_solve_retourne_trois_flags(self):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            flags = tp3.solve_tp3_group45()
        self.assertEqual(set(flags), {"flag1", "flag2", "bonus"})


def run_cli(*args, user_input=None):
    """Lance main.py comme un utilisateur et retourne la sortie standard."""
    completed = subprocess.run(
        [sys.executable, os.path.join(ROOT, "main.py"), *args],
        input=user_input, capture_output=True, text=True, encoding="utf-8",
        cwd=ROOT, timeout=60,
    )
    return completed.returncode, completed.stdout + completed.stderr


class TestMenus(unittest.TestCase):
    def test_options_en_ligne_de_commande(self):
        code, out = run_cli("--challenges-tp3")
        self.assertEqual(code, 0)
        self.assertIn("RÉCAPITULATIF TP3", out)
        code, out = run_cli("--challenges")  # TP2 toujours disponible
        self.assertEqual(code, 0)
        self.assertIn("RÉCAPITULATIF — groupe 45", out)

    def test_non_regression_vigenere_dans_le_menu(self):
        """TP2 : chiffrer, déchiffrer et casser depuis le nouveau menu."""
        saisies = "\n".join([
            "1",                       # menu TP2
            "1", "", "ATTAQUE A L'AUBE", "", "CLE",      # chiffrer
            "2", "", "CEXCBYG L P'CFFG", "", "CLE",      # déchiffrer
            "3", os.path.join(ROOT, "data", "challenge2.txt"), "6", "1",  # casser (L connue)
            "0", "0",
        ]) + "\n"
        code, out = run_cli(user_input=saisies)
        self.assertEqual(code, 0)
        self.assertIn("CEXCBYG L P'CFFG", out)
        self.assertIn("ATTAQUE A L'AUBE", out)
        self.assertIn("Clé finale : ", out)
        self.assertNotIn("[ERREUR]", out)

    def test_menu_rsa_cles_et_mot(self):
        saisies = "\n".join([
            "2",
            "1", "5", "11", "3",       # générer les clés du test 1
            "2", "", "", "9",          # chiffrer 9 (n et e par défaut)
            "3", "", "", "14",         # déchiffrer 14
            "4", "", "", "BSD",        # chiffrer BSD
            "5", "", "", "1 2 27",     # déchiffrer 1 2 27
            "0", "0",
        ]) + "\n"
        code, out = run_cli(user_input=saisies)
        self.assertEqual(code, 0)
        self.assertIn("n = p x q = 5 x 11 = 55", out)
        self.assertIn("d = 27", out)
        self.assertIn("= 14", out)      # chiffrement de 9
        self.assertIn("= 9", out)       # déchiffrement de 14
        self.assertIn("1 2 27", out)
        self.assertIn("Mot obtenu : BSD", out)

    def test_menu_rsa_casse(self):
        saisies = "\n".join(["2", "6", "3233", "17", "", "0", "0"]) + "\n"
        code, out = run_cli(user_input=saisies)
        self.assertIn("n = 53 x 61", out)
        self.assertIn("d = 2753", out)

    def test_erreurs_ne_plantent_pas(self):
        saisies = "\n".join([
            "2",
            "1", "4", "11", "3",        # p = 4 non premier
            "4", "2", "3", "A B",       # n = 2 trop petit (puis mot invalide)
            "2", "55", "3", "abc",      # nombre invalide
            "2", "55", "3", "70",       # m >= n
            "9",                        # choix invalide
            "0",
            "3", "2", "/chemin/inexistant",   # fichier introuvable
            "0", "0",
        ]) + "\n"
        code, out = run_cli(user_input=saisies)
        self.assertEqual(code, 0)
        self.assertIn("p = 4 n'est pas un nombre premier", out)
        self.assertIn("Choix invalide", out)
        self.assertIn("Fichier introuvable", out)
        self.assertIn("Au revoir", out)
        self.assertGreaterEqual(out.count("[ERREUR]"), 5)

    def test_menu_sha256_texte_fichiers_et_bonus(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = {}
            for name, content in (("a.txt", b"hello"), ("b.txt", b"hello"), ("c.txt", b"hellO")):
                paths[name] = os.path.join(folder, name)
                with open(paths[name], "wb") as stream:
                    stream.write(content)
            saisies = "\n".join([
                "3",
                "1", "abc",                          # texte
                "1", "",                             # texte vide
                "2", paths["a.txt"],                 # empreinte d'un fichier
                "3", paths["a.txt"], paths["b.txt"], # identiques
                "3", paths["a.txt"], paths["c.txt"], # différents
                "4", "",                             # bonus, cible du groupe 45 par défaut
                "0", "0",
            ]) + "\n"
            code, out = run_cli(user_input=saisies)
        self.assertEqual(code, 0)
        self.assertIn("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", out)
        self.assertIn("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", out)
        self.assertIn(sha256_text("hello"), out)
        self.assertIn("FICHIERS IDENTIQUES", out)
        self.assertIn("FICHIERS DIFFÉRENTS OU MODIFIÉS", out)
        self.assertIn("Mot de passe trouvé : ", out)
        self.assertIn("temps d'exécution", out)

    def test_fin_de_saisie_quitte_proprement(self):
        code, out = run_cli(user_input="")
        self.assertEqual(code, 0)
        self.assertIn("Au revoir", out)


if __name__ == "__main__":
    unittest.main()
