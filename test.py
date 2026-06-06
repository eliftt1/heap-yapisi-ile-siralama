import unittest
import sys
import os
import tempfile

# proje3.py'yi import edebilmek için aynı dizine koy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proje3 import HeapNode, DualKeyHeap, normalize_word, process_file


# ─────────────────────────────────────────────
# T01 – HeapNode anahtar ve karşılaştırma
# ─────────────────────────────────────────────
class T01_HeapNode(unittest.TestCase):

    def test_key_yapisi(self):
        """key() (first_letter_idx, -count, word) demetini doğru döndürmeli."""
        node = HeapNode("araba", 3)
        key = node.key()
        self.assertEqual(len(key), 3)
        self.assertEqual(key[1], -3)      # negatif frekans
        self.assertEqual(key[2], "araba")

    def test_lt_harf_onceligi(self):
        """'a' ile başlayan düğüm 'b' ile başlayandan küçük olmalı."""
        a = HeapNode("araba", 1)
        b = HeapNode("balon", 1)
        self.assertLess(a, b)

    def test_lt_frekans_onceligi(self):
        """Aynı harfle başlayan düğümlerde yüksek frekans daha küçük key üretmeli."""
        yuksek = HeapNode("araba", 5)
        dusuk  = HeapNode("at", 1)
        self.assertLess(yuksek, dusuk)

    def test_turkce_harf_sirasi(self):
        """ç, ö, ş, ü Türkçe alfabe sırasına göre z'den önce olmalı."""
        c  = HeapNode("çiçek", 1)
        z  = HeapNode("zebra", 1)
        self.assertLess(c, z)

    def test_bilinmeyen_harf_en_sona(self):
        """q/w/x ile başlayan kelimeler Türkçe alfabede olmadığından en sona düşmeli."""
        w = HeapNode("web", 1)
        z = HeapNode("zebra", 1)
        self.assertGreater(w, z)


# ─────────────────────────────────────────────
# T02 – normalize_word
# ─────────────────────────────────────────────
class T02_NormalizeWord(unittest.TestCase):

    def test_kucuk_harf(self):
        self.assertEqual(normalize_word("ANKARA"), "ankara")

    def test_buyuk_I_donusumu(self):
        """Türkçe büyük İ → i olmalı."""
        self.assertEqual(normalize_word("İSTANBUL"), "istanbul")

    def test_buyuk_noktas_I_donusumu(self):
        """Türkçe büyük I → ı olmalı."""
        self.assertEqual(normalize_word("IZMIR"), "ızmır")

    def test_karisik(self):
        self.assertEqual(normalize_word("GÜNeŞ"), "güneş")

    def test_zaten_kucuk(self):
        self.assertEqual(normalize_word("python"), "python")


# ─────────────────────────────────────────────
# T03 – DualKeyHeap temel işlemler
# ─────────────────────────────────────────────
class T03_DualKeyHeap_Temel(unittest.TestCase):

    def test_bos_heap(self):
        h = DualKeyHeap()
        self.assertEqual(h.size(), 0)
        self.assertIsNone(h.extract_min())

    def test_insert_ve_size(self):
        h = DualKeyHeap()
        h.insert("araba")
        h.insert("balon")
        self.assertEqual(h.size(), 2)

    def test_contains(self):
        h = DualKeyHeap()
        h.insert("elma")
        self.assertTrue(h.contains("elma"))
        self.assertFalse(h.contains("armut"))

    def test_extract_min_sirasi(self):
        """A'dan Z'ye sıralı çıkarılmalı."""
        h = DualKeyHeap()
        for w in ["zebra", "araba", "balon"]:
            h.insert(w)
        ilk = h.extract_min()
        self.assertEqual(ilk.word, "araba")

    def test_extract_min_hepsini_bosalt(self):
        h = DualKeyHeap()
        kelimeler = ["elma", "armut", "balon"]
        for w in kelimeler:
            h.insert(w)
        cikti = []
        while h.size() > 0:
            cikti.append(h.extract_min().word)
        self.assertEqual(cikti, sorted(kelimeler))


# ─────────────────────────────────────────────
# T04 – DualKeyHeap güncelleme (update)
# ─────────────────────────────────────────────
class T04_DualKeyHeap_Update(unittest.TestCase):

    def test_frekans_artar(self):
        h = DualKeyHeap()
        h.insert("elma")
        h.update("elma")
        self.assertEqual(h.heap[h.positions["elma"]].count, 2)

    def test_yuksek_frekans_one_gecer(self):
        """Aynı harfle başlayan kelimeler arasında en yüksek frekanslı önce çıkmalı."""
        h = DualKeyHeap()
        h.insert("araba")   # count=1
        h.insert("at")      # count=1
        # araba'yı 3 kez daha güncelle → count=4
        for _ in range(3):
            h.update("araba")
        ilk = h.extract_min()
        self.assertEqual(ilk.word, "araba")
        self.assertEqual(ilk.count, 4)

    def test_positions_tutarliligi(self):
        """update sonrası positions sözlüğü heap listesiyle tutarlı olmalı."""
        h = DualKeyHeap()
        for w in ["araba", "at", "armut"]:
            h.insert(w)
        h.update("armut")
        h.update("armut")
        for word, idx in h.positions.items():
            self.assertEqual(h.heap[idx].word, word)


# ─────────────────────────────────────────────
# T05 – process_file: sıralama doğruluğu
# ─────────────────────────────────────────────
class T05_ProcessFile_Siralama(unittest.TestCase):

    def _tmp(self, icerik):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".txt",
                                        encoding="utf-8", delete=False)
        f.write(icerik)
        f.close()
        return f.name

    def tearDown(self):
        # Geçici dosyaları temizle
        for attr in ("dosya",):
            p = getattr(self, attr, None)
            if p and os.path.exists(p):
                os.unlink(p)

    def test_temel_ingilizce(self):
        """T01 örneği: apple×4 banana×2 cat×1 cherry×1 dog×2 elephant×1"""
        self.dosya = self._tmp(
            "apple banana apple cherry banana apple dog cat dog elephant apple"
        )
        sonuc = process_file(self.dosya)
        sozluk = dict(sonuc)
        self.assertEqual(sozluk["apple"], 4)
        self.assertEqual(sozluk["banana"], 2)
        self.assertEqual(sozluk["dog"], 2)
        self.assertEqual(sozluk["cat"], 1)

    def test_harf_sirasi(self):
        """Çıktı Türkçe alfabe sırasıyla gelmelidir: a < b < ç < z"""
        self.dosya = self._tmp("zebra çiçek balon araba")
        sonuc = process_file(self.dosya)
        ilk_harfler = [k[0] for k, _ in sonuc]
        self.assertEqual(ilk_harfler, sorted(ilk_harfler,
            key=lambda c: "abcçdefgğhıijklmnoöprsştuüvyz".index(c)
                          if c in "abcçdefgğhıijklmnoöprsştuüvyz" else 99))

    def test_frekans_sirasi_ayni_harf(self):
        """Aynı harfle başlayan kelimeler frekans büyükten küçüğe sıralı olmalı."""
        self.dosya = self._tmp("araba araba araba at at armut ay")
        sonuc = process_file(self.dosya)
        a_grubu = [(k, c) for k, c in sonuc if k.startswith("a")]
        frekanslar = [c for _, c in a_grubu]
        self.assertEqual(frekanslar, sorted(frekanslar, reverse=True))

    def test_buyuk_kucuk_harf_birlesir(self):
        """ANKARA, Ankara, ankara aynı kelime sayılmalı → count=3"""
        self.dosya = self._tmp("ANKARA Ankara ankara")
        sonuc = process_file(self.dosya)
        sozluk = dict(sonuc)
        self.assertEqual(sozluk.get("ankara"), 3)

    def test_turkce_normalizasyon(self):
        """İSTANBUL ve istanbul aynı kelime olmalı."""
        self.dosya = self._tmp("İSTANBUL istanbul")
        sonuc = process_file(self.dosya)
        sozluk = dict(sonuc)
        self.assertIn("istanbul", sozluk)
        self.assertEqual(sozluk["istanbul"], 2)

    def test_noktalama_yok_sayilir(self):
        """Noktalama işaretleri kelime olarak sayılmamalı."""
        self.dosya = self._tmp("merhaba, dünya! python.")
        sonuc = process_file(self.dosya)
        kelimeler = [k for k, _ in sonuc]
        for k in kelimeler:
            self.assertTrue(k.isalpha() or all(
                c in "abcçdefgğhıijklmnoöprsştuüvyz" for c in k))

    def test_bos_dosya(self):
        """Boş dosya → boş liste döndürmeli, hata vermemeli."""
        self.dosya = self._tmp("")
        sonuc = process_file(self.dosya)
        self.assertEqual(sonuc, [])

    def test_sadece_rakam_ve_noktalama(self):
        """Yalnızca rakam/noktalama içeren dosya → boş liste."""
        self.dosya = self._tmp("123 456!!! ???")
        sonuc = process_file(self.dosya)
        self.assertEqual(sonuc, [])

    def test_tek_kelime(self):
        """Tek kelime dosyası → bir eleman, frekans=1."""
        self.dosya = self._tmp("python")
        sonuc = process_file(self.dosya)
        self.assertEqual(len(sonuc), 1)
        self.assertEqual(sonuc[0], ("python", 1))

    def test_turkce_alfabe_sirasi_ozel_harfler(self):
        """ç < ö < ş < ü < z Türkçe alfabe sırasında olmalı."""
        self.dosya = self._tmp("zebra üzüm şeker ördek çiçek")
        sonuc = process_file(self.dosya)
        kelimeler = [k for k, _ in sonuc]
        TR = "abcçdefgğhıijklmnoöprsştuüvyz"
        indeksler = [TR.index(k[0]) if k[0] in TR else 99 for k in kelimeler]
        self.assertEqual(indeksler, sorted(indeksler))


# ─────────────────────────────────────────────
# T06 – Hata yönetimi
# ─────────────────────────────────────────────
class T06_HataYonetimi(unittest.TestCase):

    def test_olmayan_dosya(self):
        """Olmayan dosya → FileNotFoundError fırlatmalı."""
        with self.assertRaises(FileNotFoundError):
            process_file("/tmp/kesinlikle_olmayan_dosya_xyz123.txt")


if __name__ == "__main__":
    unittest.main(verbosity=2)