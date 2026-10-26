from pathlib import Path
from datetime import datetime
import sys
import math
import time
import memory_engine
import json

MEMORY_FILENAME = "memory.txt"
METADATA_FILENAME = "metadata.json"

# write an entry
def write_entry(arr, meta):
    entry = datetime.now().strftime("%Y-%m-%d %H:%M") + " | " + input("Write your entry: ")
    idx = next_free_index(meta)
    memory_engine.store_entry(entry, arr, idx)
    meta[idx]["last_seen"] = time.time()
    memory_engine.save_memory(arr, MEMORY_FILENAME)
    print("saved! ")
    
# list all entries
def list_entries(arr, meta):
    shown = False
    for i in range(memory_engine.NUM_ENTRIES):
        if meta[i]["last_seen"] != 0: # theres a real entry, not just an overflow
            print(f"{i + 1}: {memory_engine.read_entry(arr, i)}")
            shown = True
    if not shown:
        print("No entries in Diary yet, maybe write first?")

# retrieve an entry
def retrieve_entry(arr, meta):
    if not any(memory_engine.read_entry(arr, i) for i in range(memory_engine.NUM_ENTRIES)):
        print("Nothing to look back on yet, maybe write first?")
        return
    response = input("Which entry do you want to view? ")
    if not response.isdigit():
        print("Enter a number")
        return
    idx = int(response) - 1
    if 0 <= idx < memory_engine.NUM_ENTRIES:
        if not memory_engine.read_entry(arr, idx):
            print("No entry there yet ")
        else: 
            print(memory_engine.recall(arr, idx)) #recall stores it already, since mutation happens as recall happens
            meta[idx]["last_seen"] = time.time()
            memory_engine.save_memory(arr, MEMORY_FILENAME)
        
    else:
        print("That entry does not exist ")
        if input("Still want to view? ").lower() == "yes":
            retrieve_entry(arr, meta)
        
# display menu
def display_menu():
    print("'write' to write an entry")
    print("'list' to list all your entries")
    print("'view' to retrieve an entry")

# find next free index to write to 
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
    else: return [{"last_seen": 0} for _ in range(memory_engine.NUM_ENTRIES)]

# main function to run the diary program
def main():
    # check if memory exists
    first_run = not Path(MEMORY_FILENAME).exists()
    arr = memory_engine.load_memory(MEMORY_FILENAME)
    meta = load_meta(METADATA_FILENAME)
   
    if first_run:
        print("Welcome to your diary! To see what all you can do, type 'help' at any time.")
        first_run = False  # Set first_run to False after the first run
    else:
        print("Welcome back!")
        print("I'll assume you know the drill.")
        print("But if you need help, just shout for it.")

    while True:         
        choice = input("So, what do you wanna do?" + "\n").strip().lower()
        
        if choice == 'write':
            write_entry(arr, meta)
            save_meta(meta, METADATA_FILENAME)
        elif choice == 'list':
            list_entries(arr, meta)
        elif choice == 'view':
            retrieve_entry(arr, meta)
            save_meta(meta, METADATA_FILENAME)
        elif choice == 'help':
            display_menu()
        elif choice == 'exit':
            print("I'll remember for you till you're back again.")
            memory_engine.save_memory(arr, MEMORY_FILENAME)
            save_meta(meta, METADATA_FILENAME)
            break
        else:
            print("Need help?")
            
if __name__ == "__main__":
    sys.exit(main())