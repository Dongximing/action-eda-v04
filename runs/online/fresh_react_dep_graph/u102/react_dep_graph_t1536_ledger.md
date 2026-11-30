# u102 / react_dep_graph_t1536: the controller's ledger at every step

Task: put a hot cup in cabinet.  |  result: won in 17 steps

Evidence levels: 有证据 = a game reply says so; 没证据 = only assumed; 被否定 = a game reply contradicts it; 已排除 = chosen as a culprit and ruled out.

## Step 1

- agent's command: `open cabinet 1`
- game reply: Nothing happens.
- this command depends on: "you are at cabinet 1" 没证据
- **decision after the reply:** This failed. It needs "you are at cabinet 1", which no feedback supports: you have not gone anywhere yet.
- ledger after step 1: at **(start)** (step 0), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 2

- agent's command: `go to cabinet 1`
- game reply: You arrive at cabinet 1. On the cabinet 1, you see a pan 1.
- ledger after step 2: at **cabinet 1** (step 2), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 3

- agent's command: `go to cabinet 2`
- game reply: You arrive at cabinet 2. The cabinet 2 is closed.
- ledger after step 3: at **cabinet 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 4

- agent's command: `open cabinet 2`
- game reply: You open the cabinet 2. The cabinet 2 is open. In it, you see nothing.
- this command depends on: "you are at cabinet 2" 有证据
- ledger after step 4: at **cabinet 2** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 5

- agent's command: `go to cabinet 3`
- game reply: You arrive at cabinet 3. On the cabinet 3, you see a cup 1, and a peppershaker 1.
- ledger after step 5: at **cabinet 3** (step 5), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 6

- agent's command: `take cup 1 from cabinet 3`
- game reply: You pick up the cup 1 from the cabinet 3.
- this command depends on: "you are at cabinet 3" 有证据; "your hands are empty" 有证据; "cup 1 is in/on cabinet 3" 有证据
- ledger after step 6: at **cabinet 3** (step 5), holding **cup 1** (step 6); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 7

- agent's command: `go to stoveburner 1`
- game reply: You arrive at stoveburner 1. On the stoveburner 1, you see a pot 1.
- ledger after step 7: at **stoveburner 1** (step 7), holding **cup 1** (step 6); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 8

- agent's command: `move cup 1 to stoveburner 1`
- game reply: Nothing happens.
- this command depends on: "you are holding cup 1" 有证据; "you are at stoveburner 1" 有证据; "stoveburner 1 is open" 有证据
- ledger after step 8: at **stoveburner 1** (step 7), holding **cup 1** (step 6); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: -

## Step 9

- agent's command: `heat cup 1 with stoveburner 1`
- game reply: Nothing happens.
- this command depends on: "you are holding cup 1" 有证据; "you are at stoveburner 1" 有证据; "cup 1 is the cup the task asks for" 有证据; "a stoveburner can heat things" 没证据
- **decision after the reply:** This failed. It relies on "a stoveburner can heat things" (assumed at step 9), which no feedback supports: no stoveburner has worked for heat yet. That is now ruled out.
- ledger after step 9: at **stoveburner 1** (step 7), holding **cup 1** (step 6); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: a stoveburner can heat things (step 9)

## Step 10

- agent's command: `go to microwave 1`
- game reply: You arrive at microwave 1. The microwave 1 is closed.
- ledger after step 10: at **microwave 1** (step 10), holding **cup 1** (step 6); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: a stoveburner can heat things (step 9)

## Step 11

- agent's command: `open microwave 1`
- game reply: You open the microwave 1. The microwave 1 is open. In it, you see a mug 1.
- this command depends on: "you are at microwave 1" 有证据
- ledger after step 11: at **microwave 1** (step 10), holding **cup 1** (step 6); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: a stoveburner can heat things (step 9)

## Step 12

- agent's command: `move cup 1 to microwave 1`
- game reply: You move the cup 1 to the microwave 1.
- this command depends on: "you are holding cup 1" 有证据; "you are at microwave 1" 有证据; "microwave 1 is open" 有证据
- ledger after step 12: at **microwave 1** (step 10), holding **nothing**; taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: a stoveburner can heat things (step 9)

## Step 13

- agent's command: `heat cup 1 with microwave 1`
- environment ran: `look`
- game reply: You are facing the microwave 1. Next to it, you see nothing.
- this command depends on: "you are holding cup 1" 被否定; "you are at microwave 1" 有证据; "cup 1 is the cup the task asks for" 有证据; "a microwave can heat things" 没证据
- **decision before running: not run.** Not run: it needs "you are holding cup 1", but step 12: "You move the cup 1 to the microwave 1.". Ran instead: `look`
- ledger after step 13: at **microwave 1** (step 10), holding **nothing**; taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: a stoveburner can heat things (step 9)

## Step 14

- agent's command: `take cup 1 from microwave 1`
- game reply: You pick up the cup 1 from the microwave 1.
- this command depends on: "you are at microwave 1" 有证据; "your hands are empty" 有证据; "cup 1 is in/on microwave 1" 有证据
- ledger after step 14: at **microwave 1** (step 10), holding **cup 1** (step 14); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: -; tools that worked: -; ruled out: a stoveburner can heat things (step 9)

## Step 15

- agent's command: `heat cup 1 with microwave 1`
- game reply: You heat the cup 1 using the microwave 1.
- this command depends on: "you are holding cup 1" 有证据; "you are at microwave 1" 有证据; "cup 1 is the cup the task asks for" 有证据; "a microwave can heat things" 没证据
- ledger after step 15: at **microwave 1** (step 10), holding **cup 1** (step 14); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: cup 1: heat (step 15); tools that worked: a microwave can heat things (step 15); ruled out: a stoveburner can heat things (step 9)

## Step 16

- agent's command: `go to cabinet 1`
- game reply: You arrive at cabinet 1. On the cabinet 1, you see a pan 1.
- ledger after step 16: at **cabinet 1** (step 16), holding **cup 1** (step 14); taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: cup 1: heat (step 15); tools that worked: a microwave can heat things (step 15); ruled out: a stoveburner can heat things (step 9)

## Step 17

- agent's command: `move cup 1 to cabinet 1`
- game reply: You move the cup 1 to the cabinet 1.
- this command depends on: "you are holding cup 1" 有证据; "you are at cabinet 1" 有证据; "cabinet 1 is open" 有证据; "cup 1 is the cup the task asks for" 有证据; "cup 1 has been heated" 有证据
- ledger after step 17: at **cabinet 1** (step 16), holding **nothing**; taken for the task: cup 1 is the cup the task asks for [有证据, step 6]; done: cup 1: heat (step 15); tools that worked: a microwave can heat things (step 15); ruled out: a stoveburner can heat things (step 9)

