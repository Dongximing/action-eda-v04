# u119 / react_dep_nodone_t1536: the controller's ledger at every step

Task: find two cd and put them in safe.  |  result: won in 21 steps

Evidence levels: 有证据 = a game reply says so; 没证据 = only assumed; 被否定 = a game reply contradicts it; 已排除 = chosen as a culprit and ruled out.

## Step 1

- agent's command: `go to drawer 1`
- game reply: You arrive at drawer 1. The drawer 1 is closed.
- ledger after step 1: at **drawer 1** (step 1), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 2

- agent's command: `open drawer 1`
- game reply: You open the drawer 1. The drawer 1 is open. In it, you see nothing.
- this command depends on: "you are at drawer 1" 有证据
- ledger after step 2: at **drawer 1** (step 1), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 3

- agent's command: `go to drawer 2`
- game reply: You arrive at drawer 2. On the drawer 2, you see a pen 1, and a pencil 1.
- ledger after step 3: at **drawer 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 4

- agent's command: `open drawer 2`
- game reply: Nothing happens.
- this command depends on: "you are at drawer 2" 有证据
- ledger after step 4: at **drawer 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 5

- agent's command: `go to drawer 3`
- game reply: Nothing happens.
- ledger after step 5: at **drawer 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 6

- agent's command: `open drawer 3`
- game reply: Nothing happens.
- this command depends on: "you are at drawer 3" 没证据
- **decision after the reply:** This failed. It needs "you are at drawer 3", which no feedback supports: the last place you arrived at is drawer 2 (step 3).
- ledger after step 6: at **drawer 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 7

- agent's command: `go to drawer 3`
- game reply: Nothing happens.
- ledger after step 7: at **drawer 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 8

- agent's command: `go to desk 1`
- game reply: You arrive at desk 1. On the desk 1, you see a alarmclock 2, a bowl 1, a cd 1, a cellphone 1, a desklamp 1, and a mug 1.
- ledger after step 8: at **desk 1** (step 8), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 9

- agent's command: `take cd 1 from desk 1`
- game reply: You pick up the cd 1 from the desk 1.
- this command depends on: "you are at desk 1" 有证据; "your hands are empty" 有证据; "cd 1 is in/on desk 1" 有证据
- ledger after step 9: at **desk 1** (step 8), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 10

- agent's command: `go to drawer 4`
- game reply: You arrive at drawer 4. The drawer 4 is closed.
- ledger after step 10: at **drawer 4** (step 10), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 11

- agent's command: `open drawer 4`
- game reply: You open the drawer 4. The drawer 4 is open. In it, you see a cd 3, and a creditcard 1.
- this command depends on: "you are at drawer 4" 有证据
- ledger after step 11: at **drawer 4** (step 10), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 12

- agent's command: `go to safe 1`
- game reply: You arrive at safe 1. The safe 1 is closed.
- ledger after step 12: at **safe 1** (step 12), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 13

- agent's command: `go to drawer 4`
- game reply: You arrive at drawer 4. The drawer 4 is open. In it, you see a cd 3, and a creditcard 1.
- ledger after step 13: at **drawer 4** (step 13), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 14

- agent's command: `take cd 3 from drawer 4`
- environment ran: `look`
- game reply: You are facing the drawer 4. Next to it, you see nothing.
- this command depends on: "you are at drawer 4" 有证据; "your hands are empty" 被否定; "cd 3 is in/on drawer 4" 有证据
- **decision before running: not run.** Not run: it needs "your hands are empty", but you are holding cd 1 (step 9). Ran instead: `look`
- ledger after step 14: at **drawer 4** (step 13), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 15

- agent's command: `go to safe 1`
- game reply: You arrive at safe 1. The safe 1 is closed.
- ledger after step 15: at **safe 1** (step 15), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 16

- agent's command: `open safe 1`
- game reply: You open the safe 1. The safe 1 is open. In it, you see nothing.
- this command depends on: "you are at safe 1" 有证据
- ledger after step 16: at **safe 1** (step 15), holding **cd 1** (step 9); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 17

- agent's command: `move cd 1 to safe 1`
- game reply: You move the cd 1 to the safe 1.
- this command depends on: "you are holding cd 1" 有证据; "you are at safe 1" 有证据; "safe 1 is open" 有证据; "cd 1 is the cd the task asks for" 有证据
- ledger after step 17: at **safe 1** (step 15), holding **nothing**; taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 18

- agent's command: `go to drawer 4`
- game reply: You arrive at drawer 4. The drawer 4 is open. In it, you see a cd 3, and a creditcard 1.
- ledger after step 18: at **drawer 4** (step 18), holding **nothing**; taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; done: -; tools that worked: -; ruled out: -

## Step 19

- agent's command: `take cd 3 from drawer 4`
- game reply: You pick up the cd 3 from the drawer 4.
- this command depends on: "you are at drawer 4" 有证据; "your hands are empty" 有证据; "cd 3 is in/on drawer 4" 有证据
- ledger after step 19: at **drawer 4** (step 18), holding **cd 3** (step 19); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; cd 3 is the cd the task asks for [有证据, step 19]; done: -; tools that worked: -; ruled out: -

## Step 20

- agent's command: `go to safe 1`
- game reply: You arrive at safe 1. The safe 1 is open. In it, you see a cd 1.
- ledger after step 20: at **safe 1** (step 20), holding **cd 3** (step 19); taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; cd 3 is the cd the task asks for [有证据, step 19]; done: -; tools that worked: -; ruled out: -

## Step 21

- agent's command: `move cd 3 to safe 1`
- game reply: You move the cd 3 to the safe 1.
- this command depends on: "you are holding cd 3" 有证据; "you are at safe 1" 有证据; "safe 1 is open" 有证据; "cd 3 is the cd the task asks for" 有证据
- ledger after step 21: at **safe 1** (step 20), holding **nothing**; taken for the task: cd 1 is the cd the task asks for [有证据, step 9]; cd 3 is the cd the task asks for [有证据, step 19]; done: -; tools that worked: -; ruled out: -

