#sentence-building-function

import csv
import json
import copy
import random

random.seed(42)

with open('../data/s_problems.json') as f:
    data = json.load(f)

with open('../data/lexicon.csv') as f:
    lexicon = list(csv.DictReader(f))

#funstion to generate sentences from the data
def build_sentence(part):
    if part["form"] == "A":
        if part["needs_are"]:
            return f"All {part['subj']} are {part['pred']}."
        else:
            return f"All {part['subj']} {part['pred']}."
    elif part["form"] == "E":
        if part["needs_are"]:
            return f"No {part['subj']} are {part['pred']}."
        else:
            return f"No {part['subj']} {part['pred']}."
    elif part["form"] == "I":
        if part["needs_are"]:
            return f"Some {part['subj']} are {part['pred']}."
        else:
            return f"Some {part['subj']} {part['pred']}."
    elif part["form"] == "O":
        if part["needs_are"]:
            return f"Some {part['subj']} are not {part['pred']}."
        else:
            return f"Some {part['subj']} do not {part['pred']}."
    raise ValueError(f"Unknown form: {part['form']}")

def print_problems(data):
    for problem in data:
        print(problem["id"])
        print("P1:", build_sentence(problem["premises"][0]))
        print("P2:", build_sentence(problem["premises"][1]))
        print("H: ", build_sentence(problem["hypothesis"]))
        print()
#print_problems(data)

def more_general(term):
    general = []
    for row in lexicon:
        if row["specific"] == term:
            general.append(row["general"])
    return general

def more_specific(term):
    specific = []
    for row in lexicon:
        if row["general"] == term:
            specific.append(row["specific"])
    return specific

#function to swap subj or pred 
def swap_slot(problem, premise_index, slot, wrong=False):
    premise = problem["premises"][premise_index]
    if slot == "subj":
        term = premise["subj"]
        if premise["form"] in ["A", "E"]:
            if wrong:
                new_terms = more_specific(term)
            else:
                new_terms = more_general(term)
        else:
            if wrong:
                new_terms = more_general(term)
            else:
                new_terms = more_specific(term)
        if new_terms:
            premise["subj"] = random.choice(new_terms)
            return True
    elif slot == "pred":
        term = premise["pred"]
        if premise["form"] in ["A", "I"]:
            if wrong:
                new_terms = more_general(term)
            else:
                new_terms = more_specific(term)
        else:
            if wrong:
                new_terms = more_specific(term)
            else:
                new_terms = more_general(term)
        if new_terms:
            premise["pred"] = random.choice(new_terms)
            return True
    return False

#new_problem = copy.deepcopy(data[1])
#print(swap_slot(new_problem, 0, "subj"))
#print_problems([new_problem])

#function to make sm problems
def make_sm(problem, k):
    copy_problem = copy.deepcopy(problem)
    slots = [(0, "subj"), (0, "pred"), (1, "subj"), (1, "pred")]
    random.shuffle(slots)
    done = 0
    for premise_index, slot in slots:
        if swap_slot(copy_problem, premise_index, slot):
            done += 1
            if done == k:
                break
    if done < k:
        return None
    copy_problem["id"] = f"{problem['id']}_SM_k{k}"
    copy_problem["k"] = k
    copy_problem["premises_text"] = [build_sentence(p) for p in copy_problem["premises"]]
    copy_problem["hypothesis_text"] = build_sentence(copy_problem["hypothesis"])
    return copy_problem

#for k in [1, 2, 3, 4]:
#   print_problems([make_sm(data[1], k)])

def generate_sm_problems(data):
    all_sm = []
    for problem in data:
        for k in [1, 2, 3, 4]:
            sm = make_sm(problem, k)
            if sm is not None:
                all_sm.append(sm)
    return all_sm

all_sm = generate_sm_problems(data)
#print(len(all_sm))
#print_problems(all_sm)

def save_jsonl(problems, path):
    with open(path, 'w') as f:
        for problem in problems:
            f.write(json.dumps(problem) + '\n')

#function to make non-entailment problems
def make_non_entailment(problem):
    found = False
    copy_problem = copy.deepcopy(problem)
    slots = [(0, "subj"), (0, "pred"), (1, "subj"), (1, "pred")]
    random.shuffle(slots)
    for premise_index, slot in slots:
        if swap_slot(copy_problem, premise_index, slot, wrong=True):
            found = True
            break
    if not found:
        return None
    copy_problem["label"] = "non-entailment"
    copy_problem["k"] = 1
    copy_problem["id"] = f"{problem['id']}_NON_{premise_index}{slot}"
    copy_problem["premises_text"] = [build_sentence(p) for p in copy_problem["premises"]]
    copy_problem["hypothesis_text"] = build_sentence(copy_problem["hypothesis"])
    return copy_problem

def generate_all_non_entailment(data):
    all_non_entailment = []
    for problem in data:
        ids = []
        tries = 0
        while len(ids) < 4 and tries < 50:
            n = make_non_entailment(problem)
            tries += 1
            if n is not None and n["id"] not in ids:
                ids.append(n["id"])
                all_non_entailment.append(n)
    return all_non_entailment

all_problems = all_sm + generate_all_non_entailment(data)
save_jsonl(all_problems, '../data/sm_problems.jsonl')
