# u013 / react_dep_nodone_t1536: the controller's ledger at every step

Task: look at mug under the desklamp.  |  result: won in 8 steps

Evidence levels: 有证据 = a game reply says so; 没证据 = only assumed; 被否定 = a game reply contradicts it; 已排除 = chosen as a culprit and ruled out.

## Step 1

- agent's command: `go to desk 1`
- game reply: You arrive at desk 1. On the desk 1, you see a creditcard 1, a desklamp 1, a laptop 1, a pencil 2, and a pencil 1.
- ledger after step 1: at **desk 1** (step 1), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 2

- agent's command: `go to desk 2`
- game reply: You arrive at desk 2. On the desk 2, you see a alarmclock 1, a book 2, a bowl 1, a cd 2, and a mug 3.
- ledger after step 2: at **desk 2** (step 2), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 3

- agent's command: `take mug 3 from desk 2`
- game reply: You pick up the mug 3 from the desk 2.
- this command depends on: "you are at desk 2" 有证据; "your hands are empty" 有证据; "mug 3 is in/on desk 2" 有证据
- ledger after step 3: at **desk 2** (step 2), holding **mug 3** (step 3); taken for the task: mug 3 is the mug the task asks for [有证据, step 3]; done: -; tools that worked: -; ruled out: -

## Step 4

- agent's command: `go to desk 1`
- game reply: You arrive at desk 1. On the desk 1, you see a creditcard 1, a desklamp 1, a laptop 1, a pencil 2, and a pencil 1.
- ledger after step 4: at **desk 1** (step 4), holding **mug 3** (step 3); taken for the task: mug 3 is the mug the task asks for [有证据, step 3]; done: -; tools that worked: -; ruled out: -

## Step 5

- agent's command: `take bowl 1 from shelf 2 ... Action: go to desk 1 ... Action: go to sidetable 2 (where desklamp 1 is) Action: use desklamp 1`
- game reply: Nothing happens.
- ledger after step 5: at **desk 1** (step 4), holding **mug 3** (step 3); taken for the task: mug 3 is the mug the task asks for [有证据, step 3]; done: -; tools that worked: -; ruled out: -

## Step 6

- agent's command: `move mug 3 to desk 1`
- game reply: You move the mug 3 to the desk 1.
- this command depends on: "you are holding mug 3" 有证据; "you are at desk 1" 有证据; "desk 1 is open" 有证据
- ledger after step 6: at **desk 1** (step 4), holding **nothing**; taken for the task: mug 3 is the mug the task asks for [有证据, step 3]; done: -; tools that worked: -; ruled out: -

## Step 7

- agent's command: `use desklamp 1`
- game reply: You turn on the desklamp 1.
- this command depends on: "you are at desk 1" 有证据
- **decision after the reply:** The task is not finished. It needs "you are holding mug 3", but step 6: "You move the mug 3 to the desk 1.".
- ledger after step 7: at **desk 1** (step 4), holding **nothing**; taken for the task: mug 3 is the mug the task asks for [有证据, step 3]; done: -; tools that worked: -; ruled out: -

## Step 8

- agent's command: `take mug 3 from desk 1`
- game reply: You pick up the mug 3 from the desk 1.
- this command depends on: "you are at desk 1" 有证据; "your hands are empty" 有证据; "mug 3 is in/on desk 1" 有证据
- ledger after step 8: at **desk 1** (step 4), holding **mug 3** (step 8); taken for the task: mug 3 is the mug the task asks for [有证据, step 3]; done: -; tools that worked: -; ruled out: -

