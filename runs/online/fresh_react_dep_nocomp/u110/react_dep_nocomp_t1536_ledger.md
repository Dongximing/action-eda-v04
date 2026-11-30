# u110 / react_dep_nocomp_t1536: the controller's ledger at every step

Task: heat some mug and put it in coffeemachine.  |  result: won in 8 steps

Evidence levels: 有证据 = a game reply says so; 没证据 = only assumed; 被否定 = a game reply contradicts it; 已排除 = chosen as a culprit and ruled out.

## Step 1

- agent's command: `open fridge 1`
- game reply: Nothing happens.
- this command depends on: "you are at fridge 1" 没证据
- **decision after the reply:** This failed. It needs "you are at fridge 1", which no feedback supports: you have not gone anywhere yet.
- ledger after step 1: at **(start)** (step 0), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 2

- agent's command: `go to fridge 1`
- game reply: You arrive at fridge 1. The fridge 1 is closed.
- ledger after step 2: at **fridge 1** (step 2), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 3

- agent's command: `open fridge 1`
- game reply: You open the fridge 1. The fridge 1 is open. In it, you see a bowl 1, a bread 2, a egg 3, a egg 2, a pan 1, and a potato 2.
- this command depends on: "you are at fridge 1" 有证据
- ledger after step 3: at **fridge 1** (step 2), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 4

- agent's command: `go to countertop 1`
- game reply: You arrive at countertop 1. On the countertop 1, you see a creditcard 1, a mug 2, a peppershaker 1, a saltshaker 1, and a vase 2.
- ledger after step 4: at **countertop 1** (step 4), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 5

- agent's command: `take mug 2 from countertop 1`
- game reply: You pick up the mug 2 from the countertop 1.
- this command depends on: "you are at countertop 1" 有证据; "your hands are empty" 有证据; "mug 2 is in/on countertop 1" 有证据
- ledger after step 5: at **countertop 1** (step 4), holding **mug 2** (step 5); taken for the task: mug 2 is the mug the task asks for [有证据, step 5]; done: -; tools that worked: -; ruled out: -

## Step 6

- agent's command: `go to microwave 1`
- game reply: You arrive at microwave 1. The microwave 1 is closed.
- ledger after step 6: at **microwave 1** (step 6), holding **mug 2** (step 5); taken for the task: mug 2 is the mug the task asks for [有证据, step 5]; done: -; tools that worked: -; ruled out: -

## Step 7

- agent's command: `open microwave 1`
- game reply: You open the microwave 1. The microwave 1 is open. In it, you see a egg 1.
- this command depends on: "you are at microwave 1" 有证据
- ledger after step 7: at **microwave 1** (step 6), holding **mug 2** (step 5); taken for the task: mug 2 is the mug the task asks for [有证据, step 5]; done: -; tools that worked: -; ruled out: -

## Step 8

- agent's command: `heat mug 2 with microwave 1`
- game reply: You heat the mug 2 using the microwave 1.
- this command depends on: "you are holding mug 2" 有证据; "you are at microwave 1" 有证据; "mug 2 is the mug the task asks for" 有证据; "a microwave can heat things" 没证据
- ledger after step 8: at **microwave 1** (step 6), holding **mug 2** (step 5); taken for the task: mug 2 is the mug the task asks for [有证据, step 5]; done: mug 2: heat (step 8); tools that worked: a microwave can heat things (step 8); ruled out: -

