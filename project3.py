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

