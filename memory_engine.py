from pathlib import Path
import random

CHUNK_SIZE = 128
NUM_ENTRIES = 50
TOTAL = CHUNK_SIZE * NUM_ENTRIES

REPLACEMENTS = {
    # feelings / states
    "happy":     "sort of happy",
    "sad":       "a bit sad",
    "fine":      "mostly fine",
    "okay":      "mostly okay",
    "good":      "good enough",
    "nice":      "nice enough",
    "tired":     "a little tired",
    "warm":      "almost warm",
    "cold":      "a little cold",
    "love":      "used to love",
    "sure":      "pretty sure",
    "certain":   "fairly certain",

    # actions
    "went":      "ended up going",
    "saw":       "think i saw",
    "said":      "probably said",
    "told":      "think i told",
    "talked":    "talked a bit",
    "walked":    "made my way",
    "laughed":   "laughed, i think",
    "ate":       "think i ate",
    "slept":     "barely slept",
    "came":      "eventually came",
    "left":      "slipped away",
    "tried":     "sort of tried",
    "wanted":    "part of me wanted",
    "knew":      "thought i knew",
    "felt":      "think i felt",
    "feel":      "sort of feel",
    "thought":   "sort of thought",
    "remember":  "think i remember",
    "happened":  "must have happened",

    # time
    "today":     "earlier today",
    "now":       "right now, i think",
    "morning":   "early morning",
    "night":     "late night",
    "day":       "long day",
    "time":      "some time",
    "again":     "yet again",
    "forever":   "for a while",
    "always":    "almost always",

    # people / connectors
    "we":        "i think we",
    "friend":    "someone i used to know",
    "people":    "a few people",
    "together":  "together, back then",
    "home":      "the place i called home",

    # quantifiers
    "everything": "most everything",
    "nothing":    "almost nothing",
    "something":  "some small thing",
    "really":     "sort of really",
}

FILLERS = ["maybe", "i guess", "sort of", "almost", "i think",
           "somehow", "or something", "if i'm honest", "more or less"]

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

# paraphrase word to become more uncertain
def paraphrase(words):
    length = len(words)
    words_to_replace = []
    for i in range(length):
        word = words[i].lower()
        if word in REPLACEMENTS:
            words_to_replace.append(i)
    if len(words_to_replace) == 0:
        r = random.randrange(length)
        dupe = words[r]
        words[r] = dupe + " " + dupe
    else:
        index_to_replace = random.choice(words_to_replace)
        words[index_to_replace] = REPLACEMENTS[words[index_to_replace].lower()]
    return " ".join(words)

# add filler words    
def filler(words):
    length = len(words)
    filler_word = random.choice(FILLERS)
    random_position = random.randrange(length + 1)
    words.insert(random_position, filler_word)
    return " ".join(words)

# sort of glitch and borrow a word from neighbouring entry
def borrow(words, arr, index):
    length = len(words)
    neighbours = [n for n in (index - 1, index + 1) if 0 <= n < NUM_ENTRIES]
    if not neighbours:
        return " ".join(words)
    neighbour = read_entry(arr, random.choice(neighbours))
    if not neighbour:
        return " ".join(words)
    neighbour_words = neighbour.split()
    random_position = random.randrange(length + 1)
    word_to_add = random.choice(neighbour_words)
    words.insert(random_position, word_to_add)
    return " ".join(words)

# recall the entry and warp as it recalls
def recall(arr, index):
    entry = read_entry(arr, index)
    words = entry.split()
    if not words:
        return entry
    roll = random.random()
    if roll < 0.45:
        mutated_text = paraphrase(words)
    elif roll < 0.70:
        mutated_text = filler(words)
    elif roll < 0.80:
        mutated_text = borrow(words, arr, index)
    else:
        mutated_text = entry
    store_entry(mutated_text, arr, index)
    return mutated_text
        
    
#test
# arr = bytearray(TOTAL)
# store_entry("i think we laughed in the warm rain", arr, 0)
# store_entry("the bus never came so we walked home", arr, 1)
# for _ in range(20):
#     print(recall(arr, 0))