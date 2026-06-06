import re
import sys

TR_ALPHABET = "abcçdefgğhıijklmnoöprsştuüvyz"
TR_LOWER = str.maketrans("Iİ", "ıi")


class HeapNode:
    def __init__(self, word, count=1):
        self.word = word
        self.count = count
        ch = word[0]
        self.first_letter_idx = TR_ALPHABET.index(ch) if ch in TR_ALPHABET else len(TR_ALPHABET)

    # Min-heap key: (TR harf sirasi A->Z, -frekans cok->az, kelime)
    def key(self):
        return (self.first_letter_idx, -self.count, self.word)

    def __lt__(self, other):
        return self.key() < other.key()

    def __eq__(self, other):
        return self.key() == other.key()


class DualKeyHeap:
    """2 anahtarli min-heap: (TR_ilk_harf_idx, -frekans, kelime)"""

    def __init__(self):
        self.heap = []
        self.positions = {}  # word -> index

    def _swap(self, i, j):
        self.positions[self.heap[i].word] = j
        self.positions[self.heap[j].word] = i
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]

    def _heapify_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self.heap[i] < self.heap[parent]:
                self._swap(i, parent)
                i = parent
            else:
                break

    def _heapify_down(self, i):
        n = len(self.heap)
        while True:
            smallest = i
            left = 2 * i + 1
            right = 2 * i + 2
            if left < n and self.heap[left] < self.heap[smallest]:
                smallest = left
            if right < n and self.heap[right] < self.heap[smallest]:
                smallest = right
            if smallest != i:
                self._swap(i, smallest)
                i = smallest
            else:
                break

    def contains(self, word):
        return word in self.positions

    def insert(self, word):
        node = HeapNode(word, 1)
        self.heap.append(node)
        idx = len(self.heap) - 1
        self.positions[word] = idx
        self._heapify_up(idx)

    def update(self, word):
        """Kelime zaten heap'teyse frekansini artir ve yeniden duzenle."""
        idx = self.positions[word]
        self.heap[idx].count += 1
        # count artti -> -count azaldi -> key kucuklesti -> yukari cikmali
        self._heapify_up(idx)
        # heapify_down da gerekebilir (first_letter veya word degismez, sadece count artar)
        self._heapify_down(self.positions[word])

    def extract_min(self):
        if not self.heap:
            return None
        self._swap(0, len(self.heap) - 1)
        node = self.heap.pop()
        del self.positions[node.word]
        if self.heap:
            self._heapify_down(0)
        return node

    def size(self):
        return len(self.heap)


def normalize_word(word):
    """Turkce buyuk harf donusumu yaparak kucuk harfe cevirir."""
    return word.translate(TR_LOWER).lower()


def process_file(filepath):
    heap = DualKeyHeap()

    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    # Turkce karakterleri de kapsayan kelime ayiklama
    words = re.findall(r"[a-zA-ZÇçĞğİıÖöŞşÜü]+", text)

    for raw_word in words:
        word = normalize_word(raw_word)
        if not word:
            continue
        if heap.contains(word):
            heap.update(word)
        else:
            heap.insert(word)

    results = []
    while heap.size() > 0:
        node = heap.extract_min()
        results.append((node.word, node.count))

    return results


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Kullanim: python proje3.py <dosya_yolu>")
        sys.exit(1)

    filepath = sys.argv[1]

    try:
        results = process_file(filepath)
        for word, count in results:
            print(f"{word}: {count}")
    except FileNotFoundError:
        print(f"Hata: '{filepath}' dosyasi bulunamadi.")
        sys.exit(1)