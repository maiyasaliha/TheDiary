import random

#i kind of want to keep the max words, threshold and chance fed in instead of coded into the functions below
MAX_WORDS = 15
CONFABULATION_THRESHOLD = 4
CONFAB_CHANCE = 0.15

def build_table(entries): 
    table = {}
    for entry in entries:
        words = entry.split()
        for i in range(len(words) - 2):
            table.setdefault((words[i], words[i + 1]), []).append(words[i + 2])
    return table

def generate(table, max_words):
    start_pair = random.choice(list(table.keys()))
    output = list(start_pair)
    while len(output)  < max_words:
        pair = (output[-2], output[-1])
        if pair not in table: break
        output.append(random.choice(table[pair]))
    return " ".join(output)
    
def can_confabulate(table, threshold):
    branch_points = 0
    for continuations in table.values():
        if len(set(continuations)) > 1:
            branch_points += 1
    return branch_points >= threshold

#test
# sentences = ["i think we laughed", "i think we walked"]
# table = build_table(sentences)
# print(table)
# stroll = generate(table, MAX_WORDS)
# print(stroll)
# print(can_confabulate(table, CONFABULATION_THRESHOLD))