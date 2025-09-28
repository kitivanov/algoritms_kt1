import heapq
import itertools
import time
import random


class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.frequency = 0


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, frequency=1):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True
        node.frequency = frequency

    def search(self, word):
        node = self.root
        for ch in word:
            if ch not in node.children:
                return False
            node = node.children[ch]
        return node.is_end

    def _collect_words(self, node, prefix, result):
        """Собираем слова для автодополнения"""
        if node.is_end:
            result.append((node.frequency, prefix))
        for ch, child in node.children.items():
            self._collect_words(child, prefix + ch, result)

    def autocomplete(self, prefix, top_n=5):
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]

        result = []
        self._collect_words(node, prefix, result)

        heap = [(-freq, word) for freq, word in result]
        heapq.heapify(heap)

        top_words = []
        for _ in range(min(top_n, len(heap))):
            freq, word = heapq.heappop(heap)
            top_words.append(word)

        return top_words

    def delete(self, word):
        def _delete(node, word, depth=0):
            if depth == len(word):
                if not node.is_end:
                    return False  # слова нет
                node.is_end = False
                node.frequency = 0
                return len(node.children) == 0  # можно ли удалить узел
            ch = word[depth]
            if ch not in node.children:
                return False
            can_delete = _delete(node.children[ch], word, depth + 1)
            if can_delete:
                del node.children[ch]
                return not node.is_end and len(node.children) == 0
            return False

        return _delete(self.root, word)


class PriorityQueue:
    def __init__(self):
        self.queue = []
        self.counter = itertools.count()

    def enqueue(self, request, priority):
        # кладём (-priority, порядковый номер, запрос)
        heapq.heappush(self.queue, (-priority, next(self.counter), request))

    def dequeue(self):
        if not self.queue:
            return None
        _, _, request = heapq.heappop(self.queue)
        return request


if __name__ == "__main__":
    words = {
        "apple": 10, "application": 5, "banana": 3,
        "book": 8, "binary": 1, "bee": 7, "bat": 4, "ball": 2
    }

    trie = Trie()
    for word, freq in words.items():
        trie.insert(word, freq)

    pq = PriorityQueue()

    pq.enqueue({"prefix": "b"}, priority=0)
    pq.enqueue({"prefix": "ba"}, priority=0)
    pq.enqueue({"prefix": "app"}, priority=1)  # VIP запрос

    while True:
        req = pq.dequeue()
        if not req:
            break
        prefix = req["prefix"]
        suggestions = trie.autocomplete(prefix)
        print(f"Запрос: prefix='{prefix}' - {suggestions}")


    req_count = 10000
    prefixes = ["a", "ap", "app", "b", "ba", "be", "bo"]
    for _ in range(req_count):
        prefix = random.choice(prefixes)
        priority = random.choice([0, 1])
        pq.enqueue({"prefix": prefix}, priority)

    print()
    print(f"Начало тестирования: замер скорости обработки {req_count}...")
    start = time.time()

    count = 0
    while True:
        req = pq.dequeue()
        if not req:
            break
        trie.autocomplete(req["prefix"])
        count += 1

    end = time.time()
    print(f"Обработано {count} запросов за {end - start:.3f} секунд")
