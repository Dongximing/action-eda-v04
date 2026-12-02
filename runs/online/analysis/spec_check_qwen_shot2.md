# Model-written checklists, offline check (qwen_shot2)

134 games; model qwen/qwen3.5-9b; rules kept per game 6.4, dropped items per game 0.1; games with no usable rule 0.

## Task reading

| field | right |
|---|---|
| object | 134/134 |
| destination | 117/134 |
| transform | 134/134 |

## Conditions on the commands run in the logs, against the hand rules

conditions: model 4044, hand rules 4121, both 3985 (recall 0.97, precision 0.99)

most often missed: use: holding_kind <obj> (136)

most often added: move: holding_kind <obj> (19); use: at P (13); use: holding O (13); use: kind O <obj> (13); move: kind O <obj> (1)

## Replay on the 134 logged ReAct games

| checklist | worked commands | false holds | failed commands | caught | wrong-object commands | held |
|---|---|---|---|---|---|---|
| model | 756 | 19 (2.5%) | 889 | 726 (81.7%) | 182 | 34 (18.7%) |
| reference | 756 | 19 (2.5%) | 889 | 726 (81.7%) | 182 | 142 (78.0%) |

false holds by condition (model): open: at P (7); move: at P (5); move: done heat O (5); move: done cool O (3); move: done clean O (1)

false holds by condition (hand rules): open: at P (7); move: at P (5); move: done heat O (5); move: done cool O (3); move: done clean O (1)

examples of false holds (model):

- u037 `open cabinet 2` -> You open the cabinet 2. The cabinet 2 is open. In it, you se | unmet: at P
- u037 `open cabinet 4` -> You open the cabinet 4. The cabinet 4 is open. In it, you se | unmet: at P
- u056 `move mug 3 to coffeemachine 1` -> You move the mug 3 to the coffeemachine 1. | unmet: done clean O
- u074 `move bread 1 to countertop 1` -> You move the bread 1 to the countertop 1. | unmet: done cool O
