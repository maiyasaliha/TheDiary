from pathlib import Path
import sys
import diary

MEMORY_FILENAME = "memory.txt"
METADATA_FILENAME = "metadata.json"
LEDGER_FILE = "ledger.json"
        
# display menu
def display_menu():
    print("'write' to write an entry")
    print("'list' to list all your entries")
    print("'view' to retrieve an entry")
    print("'ciao' to leave")
    print("'reveal' to ... wait reveal?")

# main function to run the diary program
def main():
    d = diary.Diary(MEMORY_FILENAME, METADATA_FILENAME, LEDGER_FILE)
    # check if memory exists
    first_run = not Path(MEMORY_FILENAME).exists()
    
    if first_run:
        print("Welcome to your diary! To see what all you can do, type 'help' at any time.")
        first_run = False  # Set first_run to False after the first run
    else:
        print("Welcome back!")
        print("I'll assume you know the drill.")
        print("But if you need help, just shout for it.")

    while True:         
        choice = input("So, what next?" + "\n").strip().lower()
        
        if choice == 'write':
            text = input("Write your entry: ")
            d.write_entry(text)
        elif choice == 'list':
            d.list_entries()
        elif choice == 'view':
            if not d.has_entries():
                print("Nothing to look back on yet, maybe write first?")
            else:
                while True:
                    n = input("Which entry do you want to view? ")
                    if d.retrieve_entry(n):
                        break
                    if input("Still want to view? ").strip().lower() != "yes":
                        break
        elif choice == 'help':
            display_menu()
        elif choice == 'reveal':
            d.reveal()
            print("reveal what exactly?")
        elif choice == 'ciao':
            print("I'll remember for you till you're back again.")
            d.save()
            break
        else:
            print("Need help?")
            
if __name__ == "__main__":
    sys.exit(main())