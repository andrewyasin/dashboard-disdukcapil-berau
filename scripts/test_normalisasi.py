import unittest

from normalisasi import normalisasi


class NormalisasiTest(unittest.TestCase):
    def test_ulasan(self):
        for sumber, hasil in [
            ("Aq, bantu donk.", "saya bantu"),
            ("donk.,", ""),
            ("aqidah", "aqidah"),
            ("apk nya gk bsa di buka", "aplikasinya tidak bisa dibuka"),
            ("blm ada respon 😔", "belum ada respons"),
            ("🤦‍♀️👍🏻", ""),
            ("Bagus😍sekali!!!", "bagus sekali!"),
            ("#Berau ❤️", "berau"),
            ("NIK dan KK [disamarkan]", "nik dan kk [disamarkan]"),
            ("tak coba login", "tak coba login"),
            ("g bisa login", "tidak bisa login"),
            ("terimakasih disdukcapil berau", "terima kasih disdukcapil berau"),
            ("bukan yg ini", "bukan yang ini"),
            ("KTP 1.2.3", "ktp 1 2 3"),
            ("iPhone", "iphone"),
            ("e-KTP", "e-ktp"),
        ]:
            with self.subTest(sumber=sumber):
                self.assertEqual(normalisasi(sumber), hasil)
                self.assertEqual(normalisasi(hasil), hasil)


if __name__ == "__main__":
    unittest.main()
