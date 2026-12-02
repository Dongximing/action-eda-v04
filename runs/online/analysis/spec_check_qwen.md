# Model-written checklists, offline check (qwen)

134 games; model qwen/qwen3.5-9b; rules kept per game 2.1, dropped items per game 2.3; games with no usable rule 6.

## Task reading

| field | right |
|---|---|
| object | 134/134 |
| destination | 92/134 |
| transform | 134/134 |

## Conditions on the commands run in the logs, against the hand rules

conditions: model 910, hand rules 4121, both 258 (recall 0.06, precision 0.28)

most often missed: open: at P (554); move: at P (524); move: open P (519); move: holding O (519); move: kind O <obj> (348); take: at P (290); take: hands_empty (134); heat: at P (111)

most often added: move: holding_kind <obj> (240); take: holding_kind <obj> (141); clean: holding_kind <obj> (77); heat: holding_kind <obj> (65); use: holding_kind desklamp (49); move: hands_empty (23); cool: holding_kind <obj> (23); clean: hands_empty (18)

## Replay on the 134 logged ReAct games

| checklist | worked commands | false holds | failed commands | caught | wrong-object commands | held |
|---|---|---|---|---|---|---|
| model | 756 | 108 (14.3%) | 889 | 298 (33.5%) | 182 | 97 (53.3%) |
| reference | 756 | 19 (2.5%) | 889 | 726 (81.7%) | 182 | 142 (78.0%) |

false holds by condition (model): take: holding_kind mug (16); clean: hands_empty (12); take: holding_kind cd (7); move: hands_empty (6); take: holding_kind pencil (6); take: holding_kind pan (6); take: holding_kind soapbar (6); take: holding_kind peppershaker (5)

false holds by condition (hand rules): open: at P (7); move: at P (5); move: done heat O (5); move: done cool O (3); move: done clean O (1)

examples of false holds (model):

- u001 `take alarmclock 1 from desk 2` -> You pick up the alarmclock 1 from the desk 2. | unmet: holding_kind alarmclock, holding_kind desklamp
- u002 `take alarmclock 1 from desk 2` -> You pick up the alarmclock 1 from the desk 2. | unmet: holding_kind alarmclock, holding_kind desklamp
- u007 `move bowl 1 to desk 1` -> You move the bowl 1 to the desk 1. | unmet: hands_empty
- u020 `move mug 1 to desk 1` -> You move the mug 1 to the desk 1. | unmet: hands_empty
- u043 `clean bowl 1 with sinkbasin 1` -> You clean the bowl 1 using the sinkbasin 1. | unmet: hands_empty
- u045 `clean bowl 1 with sinkbasin 1` -> You clean the bowl 1 using the sinkbasin 1. | unmet: hands_empty
