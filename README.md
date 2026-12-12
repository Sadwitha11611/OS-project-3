# CS 4348 Project 3:  B-Tree Index

## Overview

This project implements a file-based B-Tree in Python to store, search, and retrieve unsigned 64-bit key/value pairs. The data is stored in a binary index file and remains available between program executions.

## Requirements

- Python 3.8 or later
- No external packages required

## Running the Program

Open a terminal in the project directory and run the following commands. Use new filenames if the index or output file already exists.

| Command | Example |
| --- | --- |
| Create an index | `python3 project3.py create example.idx` |
| Insert a key/value pair | `python3 project3.py insert example.idx 15 100` |
| Search for a key | `python3 project3.py search example.idx 15` |
| Load a CSV file | `python3 project3.py load example.idx input.csv` |
| Print all entries | `python3 project3.py print example.idx` |
| Extract entries to CSV | `python3 project3.py extract example.idx extracted.csv` |



## B-Tree Implementation

- The minimum degree is 10, allowing up to 19 keys and 20 child pointers per node.
- The index uses 512-byte blocks and big-endian unsigned 64-bit integers.
- The first block stores the magic number (`4348PRJ3`), root block ID, and next available block ID.
- Each node stores its block ID, parent ID, key count, keys, values, and child pointers, with 24 bytes of padding.
- Nodes are accessed by block ID. Splitting and traversal are designed to keep no more than three nodes in memory at a time.



