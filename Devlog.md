# CS4348 Project 3: Development Log

## 12-11-2026 8:38 AM

### Understanding the project and planning the B-Tree:
I went through the project description and grading rubric to understand the requirements and decided to use Python for this project. And commited the given documents to the github.  The main goal is to create an index file using a B-Tree that allows users to insert, search, load, print, and extract key/value pairs. Before starting the implementation, I wanted to understand how a B-Tree works. Since the minimum degree is 10, each node can store up to 19 keys, 19 values, and 20 child pointers. I also needed to make sure that no more than three nodes are stored in memory at a time.

I started by defining constants for the block size, minimum degree, maximum number of keys, and magic number. I created the `Node` class to store the block ID, parent ID, keys, values, and child pointers. I also implemented the `uint()` function to check if the input is a valid unsigned 64-bit integer. From this part, I understood why keys and values need to stay in the same order and how child pointers help navigate the B-Tree when searching for a key.

## 12-11-2026 10:46 AM

### Planning the index file implementation:

After setting up the basic structure of the B-Tree, I started working on how to store it in a file without keeping the entire tree in memory. I decided to use Python's `struct` module to store integers in the required 8-byte big-endian format. I first worked on creating the index file and storing the magic number, root block ID, and next available block ID in the first 512-byte block. After that, I worked on reading and writing individual nodes using their block IDs.

While working on this part, I figured out that I could access a specific node by multiplying its block ID by 512. Since each node takes up 488 bytes, I filled the remaining 24 bytes with zeros to maintain the required block size. I also added a function to allocate new blocks and update the header whenever a new block is created. Finally, I added a few validation checks to handle invalid files and node information and made sure that creating a new index file would not overwrite an existing one.

## 12-11-2026 1:43PM

### Planning the search and insertion operations:

After completing the file structure, I started working on the search and insert operations. I decided to use `bisect_left()` to find the position of a key within a node. If the key is not found, the search continues through the appropriate child until it finds the key or reaches a leaf node. I also worked on handling insertion into an empty tree by creating a root node. Since the project does not specify how to handle duplicate keys, I decided to update the existing value instead of inserting the same key again.

I found the insertion part more challenging because each node can only hold 19 keys. I had to figure out how to split a full node, move the middle key and value to the parent, and distribute the remaining entries between two nodes. I also needed to handle situations where the root node becomes full.

One of the main things I had to keep in mind was the three-node memory limit, especially when updating the parent pointers of the children after splitting a node. To handle this, I decided to return only the necessary block IDs from the `split()` function and release the nodes before updating the parent pointers using `reparent()`.

## 12-11-2026 3:42PM

### Planning how to traverse the B-Tree:

The print and extract commands need to access every key/value pair in the index. I planned to implement a common traversal function for both commands so that I would not need to write the same logic twice. I also needed to make sure that traversing the tree would not keep all the parent nodes in memory. A recursive traversal that retains node objects could exceed the memory limit when the tree becomes larger.

The `pairs()` function uses a stack to store block IDs and traversal positions instead of storing the actual nodes. It reads a node when needed and visits its children and keys in the correct order. Each node is released before the next iteration or before yielding a key/value pair. This allows the print and extract commands to receive the key/value pairs in sorted order.

## 12-11-2026 5:17PM

### Planning the command-line commands:

After completing the B-Tree operations, I started working on connecting them to the command-line interface so that users could interact with the program. I decided to use Python's `argparse` module to handle the six commands: create, insert, search, load, print, and extract. I worked on the `main()` function to connect each command to its corresponding operation. For the load command, I decided to read the CSV file one row at a time instead of loading the entire file into memory. Since I had already implemented the `pairs()` function, I was able to reuse it for both the print and extract commands.

## 12-11-2026 6:46PM

### Planning the tests:
After connecting all six commands, I started working on testing the program to make sure everything worked as expected. I first focused on the basic operations, such as creating an index file, inserting and searching for keys, loading data from a CSV file, printing the stored entries, and extracting them into another file. I also wanted to see how the program would handle situations like duplicate keys, missing files, invalid integers, missing arguments, and existing output files.

I created a separate test_project3.py file with three test methods to check the command-line operations, error handling, and larger B-Trees. I realized that inserting only a few keys would not be enough to properly test node splitting, so I included a test that inserts 5,000 keys in random order. I also included checks for whether the data remains correct after reopening the index file and whether the entries are returned in sorted order.

## 12-11-2026 8:06 PM

### Final review of the project:

After completing the implementation and testing, I went back through the project description and grading rubric to make sure I had covered all the requirements. I also worked on the `README.md` file, where I included instructions on how to run each command. Before submitting, I wanted to make sure that all the required files, including the source code, README, and development log, were included in Git.

Overall, this project helped me better understand how B-Trees work and how they can be used to store and retrieve data from a binary file. I also learned how to work with larger amounts of data without loading everything into memory and understood why memory management is important when developing programs.


