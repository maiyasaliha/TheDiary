import memory_engine
import retelling
import ledger
import confabulator
from datetime import datetime
import time
import uuid
import random

class Diary:    
    def __init__(self, memory_file, meta_file, ledger_file):
        self.arr = memory_engine.load_memory(memory_file)
        self.meta = memory_engine.load_meta(meta_file)
        self.ledger = ledger.load_ledger(ledger_file)
        self.memory_file = memory_file
        self.meta_file = meta_file
        self.ledger_file = ledger_file
    
    # write an entry
    def write_entry(self, text):
        entry = datetime.now().strftime("%Y-%m-%d %H:%M") + " | " + text
        idx = memory_engine.next_free_index(self.meta)
        entry_id = str(uuid.uuid4())
        memory_engine.store_entry(entry, self.arr, idx)
        self.meta[idx]["last_seen"] = time.time()
        self.meta[idx]["id"] = entry_id
        self.ledger[entry_id] = {"original": entry, "real": True, "written": time.time()} # for every real entry written
        self.save() #save both memory and metadata and ledger
        print("saved! ")
        
    # list all entries
    def list_entries(self):
        shown = False
        for i in range(memory_engine.NUM_ENTRIES):
            if self.meta[i]["last_seen"] != 0: # theres a real entry, not just an overflow
                print(f"{i + 1}: {memory_engine.read_entry(self.arr, i)}")
                shown = True
        if not shown:
            print("No entries in Diary yet, maybe write first?")

    # retrieve an entry
    def retrieve_entry(self, n):
        if not n.isdigit():
            print("Enter a number")
            return False
        idx = int(n) - 1
        if 0 <= idx < memory_engine.NUM_ENTRIES:
            if not memory_engine.read_entry(self.arr, idx):
                print("No entry there yet ")
                return False
            else: 
                print(retelling.recall(self.arr, idx)) #recall stores it already, since mutation happens as recall happens
                self.meta[idx]["last_seen"] = time.time()
                self.save() #save both memory and metadata
                self.maybe_confabulate() #viewing can choose to confabulate
                return True
        else:
            print("That entry does not exist ")
            return False
    
    def has_entries(self):
        return any(slot["last_seen"] != 0 for slot in self.meta)
    
    def maybe_confabulate(self):
        entries = []
        for i in range(memory_engine.NUM_ENTRIES):
            if self.meta[i]["last_seen"] != 0:
                entries.append(memory_engine.read_entry(self.arr, i))
        table = confabulator.build_table(entries)
        if not confabulator.can_confabulate(table, confabulator.CONFABULATION_THRESHOLD): return
        if random.random() >= confabulator.CONFAB_CHANCE : return
        fake_entry = datetime.now().strftime("%Y-%m-%d %H:%M") + " | " + confabulator.generate(table, confabulator.MAX_WORDS)
        idx = memory_engine.next_free_index(self.meta)
        entry_id = str(uuid.uuid4())
        memory_engine.store_entry(fake_entry, self.arr, idx)
        self.meta[idx]["last_seen"] = time.time()
        self.meta[idx]["id"] = entry_id
        self.ledger[entry_id] = {"original": fake_entry, "real": False, "written": time.time()} # save the false entries into the ledger as well
        self.save() #save both memory and metadata and ledger

    def save_memory(self):
        memory_engine.save_memory(self.arr, self.memory_file)

    def save_meta(self):
        memory_engine.save_meta(self.meta, self.meta_file)
        
    def save_ledger(self):
        ledger.save_ledger(self.ledger, self.ledger_file)
        
    def save(self):
        self.save_memory()
        self.save_meta()
        self.save_ledger()

    def reveal(self):
        with open("reveal.txt", "w", encoding="utf-8") as file:
            current_ids = {self.meta[i]["id"] for i in range(memory_engine.NUM_ENTRIES) if self.meta[i]["last_seen"] != 0}
            for idx in range(memory_engine.NUM_ENTRIES):
                if self.meta[idx]["last_seen"] == 0: continue
                entry_id = self.meta[idx]["id"] #uuid
                record = self.ledger[entry_id]
                remembered_record = memory_engine.read_entry(self.arr, idx)
                
                #what is in the memory currently: for every real record show original vs now
                if record["real"]:
                    file.write("original:\n" + record["original"] + "\n")
                    file.write("remembered:\n" + remembered_record + "\n")
                
                #never happened: fully confabulated
                if not record["real"]:
                    file.write("never happened:\n")
                    file.write("planted:\n" + record["original"] + "\n")
                    file.write("now:\n" + remembered_record + "\n")
                    
            #originally written but overwritten
            for ledger_id in self.ledger:
                if ledger_id not in current_ids:
                    if self.ledger[ledger_id]["real"]:
                        file.write("real and forgotten:\n" + self.ledger[ledger_id]["original"] + "\n")
                    else:
                        file.write("confab and forgotten:\n" + self.ledger[ledger_id]["original"] + "\n")
                        