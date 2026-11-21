"""Tiny hand-written fixtures for ``eqbench smoke`` and the test-suite (pipeline checks only;
never used for results). They mirror the real data formats of each loader."""
from __future__ import annotations

import gzip
import json
import os

GSM8K = [
    {"question": "Tom has 3 boxes with 12 apples each. He eats 5 apples. How many apples are left?",
     "answer": "3*12=36, 36-5=31\n#### 31"},
    {"question": "A shirt costs $20 and is discounted by 25%. What is the sale price in dollars?",
     "answer": "20*0.25=5, 20-5=15\n#### 15"},
    {"question": "Sara reads 15 pages a day for 6 days and then 10 pages on day 7. How many pages in total?",
     "answer": "15*6=90, 90+10=100\n#### 100"},
    {"question": "A train travels 60 km per hour for 2.5 hours. How far does it travel in km?",
     "answer": "60*2.5=150\n#### 150"},
]

HOTPOT = [
    {"_id": "hp1", "question": "Which country is the birthplace of the composer of 'The Moldau'?", "answer": "Czech Republic",
     "context": [["The Moldau", ["The Moldau is a symphonic poem composed by Bedřich Smetana."]],
                 ["Bedřich Smetana", ["Bedřich Smetana was born in Litomyšl, in what is now the Czech Republic."]],
                 ["Danube", ["The Danube is a river in Europe."]]],
     "supporting_facts": [["The Moldau", 0], ["Bedřich Smetana", 0]]},
    {"_id": "hp2", "question": "Are both Lake Baikal and Lake Tanganyika rift lakes?", "answer": "yes",
     "context": [["Lake Baikal", ["Lake Baikal is a rift lake in Siberia."]],
                 ["Lake Tanganyika", ["Lake Tanganyika is an African Great Lake and a rift lake."]],
                 ["Lake Superior", ["Lake Superior is the largest of the Great Lakes."]]],
     "supporting_facts": [["Lake Baikal", 0], ["Lake Tanganyika", 0]]},
    {"_id": "hp3", "question": "What year was the university attended by the author of 'Dune' founded?",
     "answer": "1861",
     "context": [["Frank Herbert", ["Frank Herbert, author of Dune, attended the University of Washington."]],
                 ["University of Washington", ["The University of Washington was founded in 1861."]]],
     "supporting_facts": [["Frank Herbert", 0], ["University of Washington", 0]]},
    {"_id": "hp4", "question": "Who directed the film that won Best Picture at the 1998 Academy Awards?",
     "answer": "James Cameron",
     "context": [["70th Academy Awards", ["The 70th Academy Awards in 1998 honored Titanic as Best Picture."]],
                 ["Titanic (1997 film)", ["Titanic is a 1997 film directed by James Cameron."]]],
     "supporting_facts": [["70th Academy Awards", 0], ["Titanic (1997 film)", 0]]},
]

HUMANEVAL = [
    {"task_id": "Toy/0", "entry_point": "add_all",
     "prompt": "def add_all(xs):\n    \"\"\"Return the sum of the integers in xs.\n    >>> add_all([1, 2, 3])\n    6\n    \"\"\"\n",
     "canonical_solution": "    total = 0\n    for x in xs:\n        total = total + x\n    return total\n",
     "test": "def check(f):\n    assert f([1, 2, 3]) == 6\n    assert f([]) == 0\n    assert f([5]) == 5\n"},
    {"task_id": "Toy/1", "entry_point": "count_pos",
     "prompt": "def count_pos(xs):\n    \"\"\"Count how many numbers in xs are strictly positive.\n    >>> count_pos([1, -2, 3])\n    2\n    \"\"\"\n",
     "canonical_solution": "    c = 0\n    for x in xs:\n        if x > 0:\n            c = c + 1\n    return c\n",
     "test": "def check(f):\n    assert f([1, -2, 3]) == 2\n    assert f([0, 0]) == 0\n    assert f([4, 5, 6]) == 3\n"},
    {"task_id": "Toy/2", "entry_point": "max_gap",
     "prompt": "def max_gap(xs):\n    \"\"\"Return the largest difference between consecutive elements of xs (len >= 2).\n    >>> max_gap([1, 4, 6])\n    3\n    \"\"\"\n",
     "canonical_solution": "    best = xs[1] - xs[0]\n    for i in range(1, len(xs) - 1):\n        d = xs[i + 1] - xs[i]\n        if d > best:\n            best = d\n    return best\n",
     "test": "def check(f):\n    assert f([1, 4, 6]) == 3\n    assert f([0, 10]) == 10\n    assert f([5, 6, 20, 21]) == 14\n"},
    {"task_id": "Toy/3", "entry_point": "clip",
     "prompt": "def clip(x, lo, hi):\n    \"\"\"Clamp x into the closed interval [lo, hi].\n    >>> clip(5, 0, 3)\n    3\n    \"\"\"\n",
     "canonical_solution": "    if x < lo:\n        return lo\n    if x > hi:\n        return hi\n    return x\n",
     "test": "def check(f):\n    assert f(5, 0, 3) == 3\n    assert f(-1, 0, 3) == 0\n    assert f(2, 0, 3) == 2\n    assert f(3, 0, 3) == 3\n"},
]

_FEVER_CLAIMS = [
    ("Paris is the capital of France.", "SUPPORTS", [["Paris", 0, "Paris is the capital and largest city of France."]]),
    ("The Nile flows into the Atlantic Ocean.", "REFUTES", [["Nile", 0, "The Nile flows north into the Mediterranean Sea."]]),
    ("Marie Curie won a Nobel Prize in Chemistry.", "SUPPORTS", [["Marie Curie", 3, "She won the 1911 Nobel Prize in Chemistry."]]),
    ("Mount Everest is located in South America.", "REFUTES", [["Mount Everest", 0, "Mount Everest lies in the Himalayas in Asia."]]),
    ("The novelist owned three cats.", "NOT ENOUGH INFO", [["Some novelist", 0, "The novelist was born in 1950."]]),
    ("Water boils at 100 degrees Celsius at sea level.", "SUPPORTS", [["Water", 2, "At sea level water boils at 100 °C."]]),
    ("The band released an album in 2031.", "NOT ENOUGH INFO", [["Some band", 0, "The band formed in 1999."]]),
    ("The Pacific is the smallest ocean.", "REFUTES", [["Pacific Ocean", 0, "The Pacific is the largest ocean."]]),
    ("The painter visited Spain in his youth.", "NOT ENOUGH INFO", [["Some painter", 0, "The painter was Dutch."]]),
    ("Tokyo is in Japan.", "SUPPORTS", [["Tokyo", 0, "Tokyo is the capital of Japan."]]),
    ("Venus is the closest planet to the Sun.", "REFUTES", [["Venus", 0, "Venus is the second planet from the Sun."]]),
    ("The chef has a twin brother.", "NOT ENOUGH INFO", [["Some chef", 0, "The chef trained in Lyon."]]),
]
FEVER = [{"id": i, "claim": c, "label": l, "evidence": e} for i, (c, l, e) in enumerate(_FEVER_CLAIMS * 3)]
# (repeated claims are de-duplicated by the builder; vary text so enough unique claims exist)
for i, r in enumerate(FEVER):
    if i >= len(_FEVER_CLAIMS):
        r["claim"] = r["claim"].rstrip(".") + f" (variant {i // len(_FEVER_CLAIMS)})."


def write_fixture_data(d: str) -> str:
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "gsm8k_test.jsonl"), "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in GSM8K)
    with open(os.path.join(d, "hotpot_dev_distractor_v1.json"), "w") as f:
        json.dump(HOTPOT, f)
    with gzip.open(os.path.join(d, "HumanEval.jsonl.gz"), "wt") as f:
        f.writelines(json.dumps(r) + "\n" for r in HUMANEVAL)
    with open(os.path.join(d, "fever_dev.jsonl"), "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in FEVER)
    return d
