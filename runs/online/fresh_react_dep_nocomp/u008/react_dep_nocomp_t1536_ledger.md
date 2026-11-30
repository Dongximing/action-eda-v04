# u008 / react_dep_nocomp_t1536: the controller's ledger at every step

Task: look at bowl under the desklamp.  |  result: won in 12 steps

Evidence levels: 有证据 = a game reply says so; 没证据 = only assumed; 被否定 = a game reply contradicts it; 已排除 = chosen as a culprit and ruled out.

## Step 1

- agent's command: `go to desk 1`
- game reply: You arrive at desk 1. On the desk 1, you see a alarmclock 1, a desklamp 1, a mug 1, and a pencil 1.
- ledger after step 1: at **desk 1** (step 1), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 2

- agent's command: `go to shelf 1`
- game reply: You arrive at shelf 1. On the shelf 1, you see a pencil 2.
- ledger after step 2: at **shelf 1** (step 2), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 3

- agent's command: `go to shelf 2`
- game reply: You arrive at shelf 2. On the shelf 2, you see a pen 1.
- ledger after step 3: at **shelf 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 4

- agent's command: `go to shelf 3`
- game reply: You arrive at shelf 3. On the shelf 3, you see a desklamp 1, and a pencil 1.
- ledger after step 4: at **shelf 3** (step 4), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 5

- agent's command: `go to desk 2`
- game reply: You arrive at desk 2. On the desk 2, you see a bowl 2, a bowl 1, a cd 2, a cd 1, and a creditcard 3.
- ledger after step 5: at **desk 2** (step 5), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 6

- agent's command: `take bowl 1 from desk 2`
- game reply: You pick up the bowl 1 from the desk 2.
- this command depends on: "you are at desk 2" 有证据; "your hands are empty" 有证据; "bowl 1 is in/on desk 2" 有证据
- ledger after step 6: at **desk 2** (step 5), holding **bowl 1** (step 6); taken for the task: bowl 1 is the bowl the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 7

- agent's command: `go to shelf 3`
- game reply: You arrive at shelf 3. On the shelf 3, you see a desklamp 1, and a pencil 1.
- ledger after step 7: at **shelf 3** (step 7), holding **bowl 1** (step 6); taken for the task: bowl 1 is the bowl the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 8

- agent's command: `move bowl 1 to shelf 3`
- game reply: You move the bowl 1 to the shelf 3.
- this command depends on: "you are holding bowl 1" 有证据; "you are at shelf 3" 有证据; "shelf 3 is open" 有证据
- ledger after step 8: at **shelf 3** (step 7), holding **nothing**; taken for the task: bowl 1 is the bowl the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 9

- agent's command: `use bowl 1`
- game reply: Nothing happens.
- this command depends on: "you are at shelf 3" 有证据
- ledger after step 9: at **shelf 3** (step 7), holding **nothing**; taken for the task: bowl 1 is the bowl the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 10

- agent's command: `use desklamp 1`
- game reply: You turn on the desklamp 1.
- this command depends on: "you are at shelf 3" 有证据
- ledger after step 10: at **shelf 3** (step 7), holding **nothing**; taken for the task: bowl 1 is the bowl the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 11

- agent's command: `use desklamp 1`
- game reply: You turn on the desklamp 1.
- this command depends on: "you are at shelf 3" 有证据
- ledger after step 11: at **shelf 3** (step 7), holding **nothing**; taken for the task: bowl 1 is the bowl the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 12

- agent's command: `take bowl 1 from shelf 3`
- game reply: You pick up the bowl 1 from the shelf 3.
- this command depends on: "you are at shelf 3" 有证据; "your hands are empty" 有证据; "bowl 1 is in/on shelf 3" 有证据
- ledger after step 12: at **shelf 3** (step 7), holding **bowl 1** (step 12); taken for the task: bowl 1 is the bowl the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

