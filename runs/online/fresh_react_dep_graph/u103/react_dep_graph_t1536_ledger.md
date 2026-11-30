# u103 / react_dep_graph_t1536: the controller's ledger at every step

Task: put a hot cup in cabinet.  |  result: won in 25 steps

Evidence levels: 有证据 = a game reply says so; 没证据 = only assumed; 被否定 = a game reply contradicts it; 已排除 = chosen as a culprit and ruled out.

## Step 1

- agent's command: `open cabinet 1`
- game reply: Nothing happens.
- this command depends on: "you are at cabinet 1" 没证据
- **decision after the reply:** This failed. It needs "you are at cabinet 1", which no feedback supports: you have not gone anywhere yet.
- ledger after step 1: at **(start)** (step 0), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 2

- agent's command: `go to cabinet 1`
- game reply: You arrive at cabinet 1. On the cabinet 1, you see a plate 2, and a plate 1.
- ledger after step 2: at **cabinet 1** (step 2), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 3

- agent's command: `go to drawer 1`
- game reply: You arrive at drawer 1. The drawer 1 is closed.
- ledger after step 3: at **drawer 1** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 4

- agent's command: `open drawer 1`
- game reply: You open the drawer 1. The drawer 1 is open. In it, you see a creditcard 2, and a spatula 2.
- this command depends on: "you are at drawer 1" 有证据
- ledger after step 4: at **drawer 1** (step 3), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 5

- agent's command: `go to drawer 2`
- game reply: You arrive at drawer 2. The drawer 2 is closed.
- ledger after step 5: at **drawer 2** (step 5), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 6

- agent's command: `open drawer 2`
- game reply: You open the drawer 2. The drawer 2 is open. In it, you see a creditcard 3, and a spoon 1.
- this command depends on: "you are at drawer 2" 有证据
- ledger after step 6: at **drawer 2** (step 5), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 7

- agent's command: `go to drawer 3`
- game reply: You arrive at drawer 3. The drawer 3 is closed.
- ledger after step 7: at **drawer 3** (step 7), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 8

- agent's command: `open drawer 3`
- game reply: You open the drawer 3. The drawer 3 is open. In it, you see nothing.
- this command depends on: "you are at drawer 3" 有证据
- ledger after step 8: at **drawer 3** (step 7), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 9

- agent's command: `go to countertop 1`
- game reply: You arrive at countertop 1. On the countertop 1, you see a bowl 1, a mug 1, and a soapbottle 1.
- ledger after step 9: at **countertop 1** (step 9), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 10

- agent's command: `take mug 1 from countertop 1`
- game reply: You pick up the mug 1 from the countertop 1.
- this command depends on: "you are at countertop 1" 有证据; "your hands are empty" 有证据; "mug 1 is in/on countertop 1" 有证据
- ledger after step 10: at **countertop 1** (step 9), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: -; tools that worked: -; ruled out: -

## Step 11

- agent's command: `go to microwave 1`
- game reply: You arrive at microwave 1. The microwave 1 is closed.
- ledger after step 11: at **microwave 1** (step 11), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: -; tools that worked: -; ruled out: -

## Step 12

- agent's command: `open microwave 1`
- game reply: You open the microwave 1. The microwave 1 is open. In it, you see a potato 1.
- this command depends on: "you are at microwave 1" 有证据
- ledger after step 12: at **microwave 1** (step 11), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: -; tools that worked: -; ruled out: -

## Step 13

- agent's command: `heat mug 1 with microwave 1`
- game reply: You heat the mug 1 using the microwave 1.
- this command depends on: "you are holding mug 1" 有证据; "you are at microwave 1" 有证据; "mug 1 is the cup the task asks for" 没证据; "a microwave can heat things" 没证据
- ledger after step 13: at **microwave 1** (step 11), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: -

## Step 14

- agent's command: `go to cabinet 1`
- game reply: You arrive at cabinet 1. On the cabinet 1, you see a plate 2, and a plate 1.
- ledger after step 14: at **cabinet 1** (step 14), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: -

## Step 15

- agent's command: `open cabinet 1`
- game reply: Nothing happens.
- this command depends on: "you are at cabinet 1" 有证据
- ledger after step 15: at **cabinet 1** (step 14), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: -

## Step 16

- agent's command: `go to cabinet 1`
- game reply: Nothing happens.
- ledger after step 16: at **cabinet 1** (step 14), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: -

## Step 17

- agent's command: `go to cabinet 2`
- game reply: You arrive at cabinet 2. The cabinet 2 is closed.
- ledger after step 17: at **cabinet 2** (step 17), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: -

## Step 18

- agent's command: `open cabinet 2`
- game reply: You open the cabinet 2. The cabinet 2 is open. In it, you see a cup 1.
- this command depends on: "you are at cabinet 2" 有证据
- ledger after step 18: at **cabinet 2** (step 17), holding **mug 1** (step 10); taken for the task: mug 1 is the cup the task asks for [没证据, step 10]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: -

## Step 19

- agent's command: `move mug 1 to cabinet 2`
- game reply: You move the mug 1 to the cabinet 2.
- this command depends on: "you are holding mug 1" 有证据; "you are at cabinet 2" 有证据; "cabinet 2 is open" 有证据; "mug 1 is the cup the task asks for" 没证据; "mug 1 has been heated" 有证据
- **decision after the reply:** The task is not finished. It relies on "mug 1 is the cup the task asks for" (assumed at step 10), which no feedback supports: the task names "cup"; you took mug 1 at step 10, and no feedback says it is a cup. That is now ruled out.
- ledger after step 19: at **cabinet 2** (step 17), holding **nothing**; taken for the task: mug 1 is the cup the task asks for [已排除, step 19]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: mug 1 is the cup the task asks for (step 19)

## Step 20

- agent's command: `take cup 1 from cabinet 2`
- game reply: You pick up the cup 1 from the cabinet 2.
- this command depends on: "you are at cabinet 2" 有证据; "your hands are empty" 有证据; "cup 1 is in/on cabinet 2" 有证据
- ledger after step 20: at **cabinet 2** (step 17), holding **cup 1** (step 20); taken for the task: mug 1 is the cup the task asks for [已排除, step 19]; cup 1 is the cup the task asks for [有证据, step 20]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: mug 1 is the cup the task asks for (step 19)

## Step 21

- agent's command: `go to microwave 1`
- game reply: You arrive at microwave 1. The microwave 1 is open. In it, you see a potato 1.
- ledger after step 21: at **microwave 1** (step 21), holding **cup 1** (step 20); taken for the task: mug 1 is the cup the task asks for [已排除, step 19]; cup 1 is the cup the task asks for [有证据, step 20]; done: mug 1: heat (step 13); tools that worked: a microwave can heat things (step 13); ruled out: mug 1 is the cup the task asks for (step 19)

## Step 22

- agent's command: `heat cup 1 with microwave 1`
- game reply: You heat the cup 1 using the microwave 1.
- this command depends on: "you are holding cup 1" 有证据; "you are at microwave 1" 有证据; "cup 1 is the cup the task asks for" 有证据; "a microwave can heat things" 有证据
- ledger after step 22: at **microwave 1** (step 21), holding **cup 1** (step 20); taken for the task: mug 1 is the cup the task asks for [已排除, step 19]; cup 1 is the cup the task asks for [有证据, step 20]; done: mug 1: heat (step 13), cup 1: heat (step 22); tools that worked: a microwave can heat things (step 22); ruled out: mug 1 is the cup the task asks for (step 19)

## Step 23

- agent's command: `move cup 1 to cabinet 2`
- game reply: Nothing happens.
- this command depends on: "you are holding cup 1" 有证据; "you are at cabinet 2" 没证据; "cabinet 2 is open" 有证据; "cup 1 is the cup the task asks for" 有证据; "cup 1 has been heated" 有证据
- **decision after the reply:** This failed. It needs "you are at cabinet 2", which no feedback supports: the last place you arrived at is microwave 1 (step 21).
- ledger after step 23: at **microwave 1** (step 21), holding **cup 1** (step 20); taken for the task: mug 1 is the cup the task asks for [已排除, step 19]; cup 1 is the cup the task asks for [有证据, step 20]; done: mug 1: heat (step 13), cup 1: heat (step 22); tools that worked: a microwave can heat things (step 22); ruled out: mug 1 is the cup the task asks for (step 19)

## Step 24

- agent's command: `go to cabinet 2`
- game reply: You arrive at cabinet 2. The cabinet 2 is open. In it, you see a mug 1.
- ledger after step 24: at **cabinet 2** (step 24), holding **cup 1** (step 20); taken for the task: mug 1 is the cup the task asks for [已排除, step 19]; cup 1 is the cup the task asks for [有证据, step 20]; done: mug 1: heat (step 13), cup 1: heat (step 22); tools that worked: a microwave can heat things (step 22); ruled out: mug 1 is the cup the task asks for (step 19)

## Step 25

- agent's command: `move cup 1 to cabinet 2`
- game reply: You move the cup 1 to the cabinet 2.
- this command depends on: "you are holding cup 1" 有证据; "you are at cabinet 2" 有证据; "cabinet 2 is open" 有证据; "cup 1 is the cup the task asks for" 有证据; "cup 1 has been heated" 有证据
- ledger after step 25: at **cabinet 2** (step 24), holding **nothing**; taken for the task: mug 1 is the cup the task asks for [已排除, step 19]; cup 1 is the cup the task asks for [有证据, step 20]; done: mug 1: heat (step 13), cup 1: heat (step 22); tools that worked: a microwave can heat things (step 22); ruled out: mug 1 is the cup the task asks for (step 19)

