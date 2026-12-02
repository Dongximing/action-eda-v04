# Model-written checklists, offline check (qwen_shot)

134 games; model qwen/qwen3.5-9b; rules kept per game 4.4, dropped items per game 0.0; games with no usable rule 0.

## Task reading

| field | right |
|---|---|
| object | 134/134 |
| destination | 128/134 |
| transform | 133/134 |

## Conditions on the commands run in the logs, against the hand rules

conditions: model 3904, hand rules 4121, both 3558 (recall 0.86, precision 0.91)

most often missed: use: holding_kind <obj> (136); move: kind O <obj> (128); open: at P (99); move: open P (80); move: holding O (57); move: at P (57); take: hands_empty (3); take: at P (3)

most often added: use: at P (136); use: holding O (103); use: kind O desklamp (85); use: kind O <obj> (10); use: holding_kind desklamp (8); move: holding_kind <obj> (4)

## Replay on the 134 logged ReAct games

| checklist | worked commands | false holds | failed commands | caught | wrong-object commands | held |
|---|---|---|---|---|---|---|
| model | 756 | 12 (1.6%) | 889 | 672 (75.6%) | 182 | 154 (84.6%) |
| reference | 756 | 19 (2.5%) | 889 | 726 (81.7%) | 182 | 142 (78.0%) |

false holds by condition (model): move: at P (5); move: done heat O (5); move: done cool O (3); move: done clean O (1)

false holds by condition (hand rules): open: at P (7); move: at P (5); move: done heat O (5); move: done cool O (3); move: done clean O (1)

examples of false holds (model):

- u056 `move mug 3 to coffeemachine 1` -> You move the mug 3 to the coffeemachine 1. | unmet: done clean O
- u074 `move bread 1 to countertop 1` -> You move the bread 1 to the countertop 1. | unmet: done cool O
