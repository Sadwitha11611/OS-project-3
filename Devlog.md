# CS4348 Project 3: Development Log

## 12-11-2026 8:38 AM

### Understanding the project and planning the B-Tree:
I went through the project description and grading rubric to understand the requirements and decided to use Python for this project. And commited the given documents to the github.  The main goal is to create an index file using a B-Tree that allows users to insert, search, load, print, and extract key/value pairs. Before starting the implementation, I wanted to understand how a B-Tree works. Since the minimum degree is 10, each node can store up to 19 keys, 19 values, and 20 child pointers. I also needed to make sure that no more than three nodes are stored in memory at a time.

I started by defining constants for the block size, minimum degree, maximum number of keys, and magic number. I created the `Node` class to store the block ID, parent ID, keys, values, and child pointers. I also implemented the `uint()` function to check if the input is a valid unsigned 64-bit integer. From this part, I understood why keys and values need to stay in the same order and how child pointers help navigate the B-Tree when searching for a key.

## 12-11-2026 10:46 AM

### Planning the index file implementation:

After setting up the basic structure of the B-Tree, I started working on how to store it in a file without keeping the entire tree in memory. I decided to use Python's `struct` module to store integers in the required 8-byte big-endian format. I first worked on creating the index file and storing the magic number, root block ID, and next available block ID in the first 512-byte block. After that, I worked on reading and writing individual nodes using their block IDs.

While working on this part, I figured out that I could access a specific node by multiplying its block ID by 512. Since each node takes up 488 bytes, I filled the remaining 24 bytes with zeros to maintain the required block size. I also added a function to allocate new blocks and update the header whenever a new block is created. Finally, I added a few validation checks to handle invalid files and node information and made sure that creating a new index file would not overwrite an existing one.