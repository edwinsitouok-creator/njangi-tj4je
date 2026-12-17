"""Njangi core: hash table (find a member / an account) + linked queue (turns)."""
from structures import HashTable, LinkedList

MAX_MEMBERS = 40          # assumption H1


class Member:
    def __init__(self, code):
        self.code = code
        self.node = None          # position in the turn queue
        self.active = True
        self.received = 0         # pot money received
        self.has_received = False
        self.total_paid = 0
        self.history = LinkedList()   # receipts, in order of entry


class Account:
    """What one member paid for one round."""

    def __init__(self):
        self.paid = 0
        self.fine = 0


class Njangi:
    def __init__(self, contribution, fine, max_members=MAX_MEMBERS):
        self.contribution, self.fine = contribution, fine
        self.max_members = max_members
        self.members = HashTable()      # code -> Member
        self.order = LinkedList()       # all members, registration order
        self.due = HashTable()          # round -> due date (YYYY-MM-DD)
        self.queue = LinkedList()       # waiting for the pot, head = next
        self.served = LinkedList()      # already received
        self.accounts = HashTable()     # "code|round" -> Account
        self.receipts = HashTable()     # fingerprint -> True (duplicates)
        self.beneficiary = HashTable()  # closed round -> Member
        self.collected = HashTable()    # round -> contributions collected
        self.closed = 0
        self.active_count = 0

    # ---------- members ----------
    def join(self, code):
        if code in self.members:
            raise ValueError("duplicate member " + code)
        if self.active_count >= self.max_members:
            raise ValueError("group full (%d)" % self.max_members)
        m = Member(code)
        self.members.put(code, m)
        self.order.append(m)
        m.node = self.queue.append(m)          # joiner takes the last turn
        self.active_count += 1
        return m

    def member(self, code):
        m = self.members.get(code)
        if m is None or not m.active:
            raise ValueError("unknown member " + code)
        return m

    def leave(self, code):
        """Base version: only removes the turn. No settlement."""
        m = self.member(code)
        if not m.has_received:
            self.queue.unlink(m.node)
        m.active = False
        self.active_count -= 1

    def swap(self, a, b):
        """Exchange two future turns in O(1)."""
        x, y = self.member(a), self.member(b)
        if x.has_received or y.has_received:
            raise ValueError("cannot swap a turn already served")
        nx, ny = x.node, y.node
        nx.value, ny.value = y, x
        x.node, y.node = ny, nx

    # ---------- money ----------
    def add_round(self, number, due_date):
        self.due.put(str(number), due_date)

    def account(self, code, rnd):
        return self.accounts.get("%s|%d" % (code, rnd))

    def pay(self, code, rnd, date, amount, method="unknown"):
        m = self.member(code)
        if str(rnd) not in self.due:
            raise ValueError("unknown round %s" % rnd)
        if amount <= 0:
            raise ValueError("amount must be positive")
        mark = "%s|%d|%s|%d|%s" % (code, rnd, date, amount, method)
        if mark in self.receipts:
            raise ValueError("duplicate receipt")
        acc = self.account(code, rnd) or Account()
        if acc.paid + amount > self.contribution:
            raise ValueError("more than the contribution for this round")
        self._credit(m, rnd, acc, date, amount)
        self.receipts.put(mark, True)
        m.history.append((rnd, date, amount, method))

    def _credit(self, m, rnd, acc, date, amount):
        acc.paid += amount
        if date and date > self.due.get(str(rnd)) and acc.fine == 0:
            acc.fine = self.fine               # late: one fine per round
        self.accounts.put("%s|%d" % (m.code, rnd), acc)
        m.total_paid += amount
        self.collected.put(str(rnd), self.collected.get(str(rnd), 0) + amount)
        b = self.beneficiary.get(str(rnd))
        if b is not None:                      # arrears go to that winner
            b.received += amount

    # ---------- rounds ----------
    def next_beneficiary(self):
        return None if self.queue.head is None else self.queue.head.value.code

    def close_round(self):
        """Hand the pot of the next round to the head of the queue."""
        rnd = self.closed + 1
        if str(rnd) not in self.due:
            raise ValueError("no round %d" % rnd)
        m = self.queue.pop_front()
        if m is None:
            raise ValueError("nobody left to serve")
        m.has_received = True
        m.node = self.served.append(m)
        m.received += self.collected.get(str(rnd), 0)
        self.beneficiary.put(str(rnd), m)
        self.closed = rnd
        return m.code

    def unpaid(self, rnd):
        """O(n): every active member is checked once."""
        for m in self.order:
            if m.active:
                acc = self.account(m.code, rnd)
                if acc is None or acc.paid < self.contribution:
                    yield m.code

    def history(self, code):
        m = self.members.get(code)
        if m is None:
            raise ValueError("unknown member " + code)
        return m.history
