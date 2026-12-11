#!/usr/bin/env python3
"""CS4348 Project 3""" 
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
