import unittest

from normalisasi import normalisasi


class NormalisasiTest(unittest.TestCase):
    def test_ulasan(self):
        for sumber, hasil in [
            ("apk nya gk bsa di buka", "Aplikasinya tidak bisa dibuka"),
            ("blm ada respon 😔", "Belum ada respons"),
            ("🤦‍♀️👍🏻", ""),
            ("Bagus😍sekali!!!", "Bagus sekali!"),
            ("#Berau ❤️", "Berau"),
            ("NIK dan KK [disamarkan]", "NIK dan KK [disamarkan]"),
            ("tak coba login", "Tak coba login"),
            ("g bisa login", "Tidak bisa login"),
            ("terimakasih disdukcapil berau", "Terima kasih Disdukcapil Berau"),
            ("bukan yg ini", "Bukan yang ini"),
            ("KTP 1.2.3", "KTP 1.2.3"),
            ("iPhone", "iPhone"),
            ("e-KTP", "e-KTP"),
        ]:
            with self.subTest(sumber=sumber):
                self.assertEqual(normalisasi(sumber), hasil)
                self.assertEqual(normalisasi(hasil), hasil)


if __name__ == "__main__":
    unittest.main()
