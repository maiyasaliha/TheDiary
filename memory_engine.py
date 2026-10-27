from pathlib import Path
import random
import math
import json

CHUNK_SIZE = 128
NUM_ENTRIES = 50
TOTAL = CHUNK_SIZE * NUM_ENTRIES

# read an entry from memory block(~ram)
def read_entry(arr, index):
    start = index * CHUNK_SIZE
    n = arr[start]
    text_start = start + 1
    stop = text_start + n
    entry = arr[text_start:stop]
    return entry.decode('utf-8', errors='replace')

# store an entry into memory block(~ram) for immediate read
def store_entry(entry, arr, index):
    start = index * CHUNK_SIZE
    length = len(entry.encode())
    arr[start] = length % 256
    text_start = start + 1
    stop = text_start + length
    arr[text_start:stop] = entry.encode()

# save memory block into memory file(~disk) for persitence
def save_memory(arr, filename):
    with open(filename, "wb") as file:
        file.write(arr)

# load memory block from memory file(~disk)     
def load_memory(filename):
    if Path(filename).exists():
        with open(filename, "rb") as file:
            return bytearray(file.read()) # will throw when stroing entry becasue read() returns immutable bytes, not bytearray
    else: return bytearray(TOTAL)
        
 # find next free index to write to (least accessed memory)
def next_free_index(meta):
    smallest = math.inf
    smallest_index = 0
    for i in range(len(meta)):
        if meta[i]["last_seen"] < smallest:
            smallest = meta[i]["last_seen"]
            smallest_index = i
    return smallest_index

# save metadata
def save_meta(meta, filename):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(meta, file)
        
# load metadata
def load_meta(filename):
    if Path(filename).exists():
            with open(filename, "r", encoding="utf-8") as file:
                return json.load(file)
    else: return [{"last_seen": 0} for _ in range(NUM_ENTRIES)]
   
#test
# arr = bytearray(TOTAL)
# store_entry("i think we laughed in the warm rain", arr, 0)
# store_entry("the bus never came so we walked home", arr, 1)
# for _ in range(20):
#     print(recall(arr, 0))