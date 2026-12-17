"""Course structures written by hand (no dict, set, deque, sorted, heapq).
A Python list is used only as a fixed-size array (the bucket table)."""


class Node:
    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class LinkedList:
    """Doubly linked list: append O(1), pop front O(1), unlink a node O(1)."""

    def __init__(self):
        self.head = self.tail = None
        self.size = 0

    def append(self, value):
        node = Node(value=value)
        node.prev = self.tail
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.size += 1
        return node

    def unlink(self, node):
        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next
        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev
        node.prev = node.next = None
        self.size -= 1

    def pop_front(self):
        if self.head is None:
            return None
        node = self.head
        self.unlink(node)
        return node.value

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.value
            node = node.next


class HashTable:
    """Separate chaining, doubles when load factor > 0.75.
    get / put: O(1) average, O(n) worst case. Keys are strings."""

    def __init__(self, capacity=16):
        self.capacity = capacity
        self.table = [None] * capacity
        self.size = 0

    def _index(self, key):
        h = 0
        for ch in key:                      # polynomial rolling hash
            h = (h * 31 + ord(ch)) & 0xFFFFFFFF
        return h % self.capacity

    def _find(self, key):
        node = self.table[self._index(key)]
        while node is not None and node.key != key:
            node = node.next
        return node

    def get(self, key, default=None):
        node = self._find(key)
        return default if node is None else node.value

    def put(self, key, value):
        node = self._find(key)
        if node is not None:
            node.value = value
            return
        i = self._index(key)
        new = Node(key, value)
        new.next = self.table[i]
        self.table[i] = new
        self.size += 1
        if self.size * 4 > self.capacity * 3:
            self._grow()

    def __contains__(self, key):
        return self._find(key) is not None

    def _grow(self):
        old = self.table
        self.capacity *= 2
        self.table = [None] * self.capacity
        for node in old:
            while node is not None:
                following = node.next
                i = self._index(node.key)
                node.next = self.table[i]
                self.table[i] = node
                node = following
