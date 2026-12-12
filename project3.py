#!/usr/bin/env python3
""" CS4348 Project 3 """
import argparse
from bisect import bisect_left
import csv
import os
import struct
import sys
from dataclasses import dataclass

BLOCK = 512
T = 10
MAX = 2*T-1
MAGIC = b'4348PRJ3'
HEADER = struct.Struct('>8sQQ')
NODE = struct.Struct('>61Q')
LIMIT = 2**64-1


def uint(text):
    if not text or not text.isascii() or not text.isdecimal():
        raise ValueError(f'invalid unsigned integer: {text!r}')
    n = int(text)
    if n > LIMIT:
        raise ValueError('integer exceeds 64-bit range')
    return n


@dataclass
class Node:
    id: int
    parent: int
    keys: list
    values: list
    children: list


class Index:
    def __init__(self, file):
        self.file = file
        raw = file.read(BLOCK)
        if len(raw) != BLOCK:
            raise ValueError('invalid index header')
        magic, self.root, self.next = HEADER.unpack_from(raw)
        size = os.fstat(file.fileno()).st_size
        if (magic != MAGIC or self.next < 1 or size != self.next*BLOCK
                or self.root >= self.next or (self.root == 0) != (self.next == 1)):
            raise ValueError('invalid index file')
        if self.root:
            node = self.read(self.root)
            if node.parent != 0:
                raise ValueError('invalid root parent')

    @staticmethod
    def create(path):
        with open(path, 'xb') as f:
            f.write(HEADER.pack(MAGIC, 0, 1).ljust(BLOCK, b'\0'))

    def header(self):
        self.file.seek(0)
        self.file.write(HEADER.pack(MAGIC, self.root, self.next).ljust(BLOCK, b'\0'))
        self.file.flush()

    def read(self, bid):
        if not 0 < bid < self.next:
            raise ValueError('invalid block pointer')
        self.file.seek(bid*BLOCK)
        raw = self.file.read(BLOCK)
        if len(raw) != BLOCK:
            raise ValueError('truncated node')
        data = NODE.unpack_from(raw)
        ident, parent, n = data[:3]
        if ident != bid or parent >= self.next or parent == bid or not 1 <= n <= MAX:
            raise ValueError('invalid node header')
        keys = list(data[3:3+n])
        values = list(data[22:22+n])
        children = list(data[41:42+n])
        if any(a >= b for a,b in zip(keys, keys[1:])):
            raise ValueError('unordered keys')
        if any(children):
            if any(not 0 < c < self.next or c == bid for c in children) or len(set(children)) != len(children):
                raise ValueError('invalid child pointers')
        else:
            children = []
        return Node(bid, parent, keys, values, children)

    def write(self, node):
        n = len(node.keys)
        data = [node.id, node.parent, n]
        data += node.keys + [0]*(MAX-n)
        data += node.values + [0]*(MAX-n)
        data += node.children + [0]*(2*T-len(node.children))
        self.file.seek(node.id*BLOCK)
        self.file.write(NODE.pack(*data).ljust(BLOCK, b'\0'))
        self.file.flush()

    def allocate(self, parent, keys, values, children):
        node = Node(self.next, parent, keys, values, children)
        self.next += 1
        self.write(node)
        self.header()
        return node

    def search(self, key):
        bid = self.root
        parent = 0
        while bid:
            node = self.read(bid)
            if node.parent != parent:
                raise ValueError('invalid parent pointer')
            i = bisect_left(node.keys, key)
            if i < len(node.keys) and node.keys[i] == key:
                return node.values[i]
            parent = bid
            bid = node.children[i] if node.children else 0
            del node
        return None

    def split(self, parent, child, i):
  
        middle_key, middle_value = child.keys[T-1], child.values[T-1]
        right = self.allocate(parent.id, child.keys[T:], child.values[T:], child.children[T:])
        child.keys = child.keys[:T-1]
        child.values = child.values[:T-1]
        child.children = child.children[:T]
        parent.keys.insert(i, middle_key)
        parent.values.insert(i, middle_value)
        parent.children.insert(i+1, right.id)
        self.write(child)
        self.write(parent)

        return right.id, tuple(right.children)

    def reparent(self, right_id, moved):
        for bid in moved:
            node = self.read(bid)
            node.parent = right_id
            self.write(node)
            del node

    def insert(self, key, value):

        if not self.root:
            node = self.allocate(0, [key], [value], [])
            self.root = node.id
            self.header()
            return

        bid = self.root
        while bid:
            node = self.read(bid)
            i = bisect_left(node.keys, key)
            if i < len(node.keys) and node.keys[i] == key:
                node.values[i] = value
                self.write(node)
                return
            bid = node.children[i] if node.children else 0
            del node
        node = self.read(self.root)
        if len(node.keys) == MAX:
            parent = self.allocate(0, [], [], [node.id])
            node.parent = parent.id
            self.root = parent.id
            right_id, moved = self.split(parent, node, 0)
            self.header()
            del parent, node
            self.reparent(right_id, moved)
        else:
            del node
        bid = self.root
        while True:
            node = self.read(bid)
            i = bisect_left(node.keys, key)
            if not node.children:
                node.keys.insert(i, key)
                node.values.insert(i, value)
                self.write(node)
                return
            child = self.read(node.children[i])
            if child.parent != node.id:
                raise ValueError('invalid parent pointer')
            if len(child.keys) == MAX:
                right_id, moved = self.split(node, child, i)
                bid = right_id if key > node.keys[i] else child.id
                del node, child
                self.reparent(right_id, moved)
            else:
                bid = child.id
                del node, child

    def pairs(self):
    
        stack = [(self.root, 0)] if self.root else []
        while stack:
            bid, pos = stack.pop()
            node = self.read(bid)
            n = len(node.keys)
            if pos > 2*n:
                del node
                continue
            stack.append((bid, pos+1))
            if pos % 2 == 0:
                if node.children:
                    stack.append((node.children[pos//2], 0))
                del node
            else:
                pair = node.keys[pos//2], node.values[pos//2]
                del node
                yield pair


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name, args in {'create': [], 'insert': ['key','value'], 'search': ['key'],
                       'load': ['csv_file'], 'print': [], 'extract': ['csv_file']}.items():
        p = sub.add_parser(name)
        p.add_argument('index')
        for arg in args:
            p.add_argument(arg)
    a = parser.parse_args(argv)
    try:
        if a.command == 'create':
            Index.create(a.index)
            return 0
        mode = 'r+b' if a.command in ('insert','load') else 'rb'
        with open(a.index, mode) as f:
            tree = Index(f)
            if a.command == 'insert':
                tree.insert(uint(a.key), uint(a.value))
            elif a.command == 'search':
                key = uint(a.key)
                value = tree.search(key)
                if value is None:
                    raise ValueError(f'key {key} not found')
                print(f'{key},{value}')
            elif a.command == 'load':
                with open(a.csv_file, newline='', encoding='utf-8') as source:
                    if os.path.samestat(os.fstat(f.fileno()), os.fstat(source.fileno())):
                        raise ValueError('CSV cannot be the index itself')
                    for line, row in enumerate(csv.reader(source, strict=True), 1):
                        if len(row) != 2:
                            raise ValueError(f'CSV line {line}: expected two fields')
                        try:
                            key, value = (uint(x.strip()) for x in row)
                        except ValueError as exc:
                            raise ValueError(f'CSV line {line}: {exc}') from exc
                        tree.insert(key, value)
            elif a.command == 'print':
                for key, value in tree.pairs():
                    print(f'{key},{value}')
            elif a.command == 'extract':
                with open(a.csv_file, 'x', newline='', encoding='utf-8') as dest:
                    csv.writer(dest, lineterminator='\n').writerows(tree.pairs())
        return 0
    except (OSError, ValueError, csv.Error, struct.error) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
