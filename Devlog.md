# CS4348 Project 3: Development Log

## 12-11-2026 8:38 AM

### Understanding the project and planning the B-Tree:
I went through the project description and grading rubric to understand the requirements and decided to use Python for this project. And commited the given documents to the github.  The main goal is to create an index file using a B-Tree that allows users to insert, search, load, print, and extract key/value pairs. Before starting the implementation, I wanted to understand how a B-Tree works. Since the minimum degree is 10, each node can store up to 19 keys, 19 values, and 20 child pointers. I also needed to make sure that no more than three nodes are stored in memory at a time.

I started by defining constants for the block size, minimum degree, maximum number of keys, and magic number. I created the `Node` class to store the block ID, parent ID, keys, values, and child pointers. I also implemented the `uint()` function to check if the input is a valid unsigned 64-bit integer. From this part, I understood why keys and values need to stay in the same order and how child pointers help navigate the B-Tree when searching for a key.

