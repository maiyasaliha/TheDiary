from pathlib import Path
from datetime import datetime
import sys

# write an entry
def write_entry():
    with open("memory.txt", "a") as f:
        entry_heading = ("Entry on : " + datetime.now().strftime("%A, %B %d, %Y  %H:%M:%S"))
        entry = input("Write your entry: ")
        f.write(entry_heading + "\n")
        f.write(entry + "\n")
    
# list all entries
def list_entries():
    with open("memory.txt") as f:
        for line in f:
            if "Entry on : " in line:
                print(line.strip())

# retrieve an entry
def retrieve_entry():
    with open("memory.txt") as f:
        content = f.read()
    print("which entry do you wanna retrive?")
    entry_to_retrieve = input()    
    # retrieved_entry = content.split(entry_to_retrieve)
    retrieved_entry = content
    print(retrieved_entry)
        
# display menu
def display_menu():
    print("'write' to write an entry")
    print("'list' to list all your entries")
    print("'view' to retrieve an entry")

# main function to run the diary program
def main():
    # check if memory exists
    memory_file = Path("memory.txt")
    first_run = False

    if not memory_file.exists():
        first_run = True
        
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
            write_entry()
        elif choice == 'list':
            if first_run:
                continue
            list_entries()
        elif choice == 'view':
            if first_run:
                continue
            retrieve_entry()
        elif choice == 'help':
            display_menu()
        elif choice == 'exit':
            print("I'll remember for you till you're back again.")
            break
        else:
            print("Need help?")
            
if __name__ == "__main__":
    sys.exit(main())