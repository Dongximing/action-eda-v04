# u095 / react_dep_graph_t1536: the controller's ledger at every step

Task: heat some apple and put it in fridge.  |  result: won in 35 steps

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
- game reply: You open the fridge 1. The fridge 1 is open. In it, you see a bread 3, a bread 2, a bread 1, a lettuce 1, a tomato 2, and a tomato 1.
- this command depends on: "you are at fridge 1" 有证据
- ledger after step 3: at **fridge 1** (step 2), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 4

- agent's command: `go to cabinet 1`
- game reply: You arrive at cabinet 1. On the cabinet 1, you see a glassbottle 1.
- ledger after step 4: at **cabinet 1** (step 4), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 5

- agent's command: `go to cabinet 2`
- game reply: You arrive at cabinet 2. The cabinet 2 is closed.
- ledger after step 5: at **cabinet 2** (step 5), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 6

- agent's command: `open cabinet 2`
- game reply: You open the cabinet 2. The cabinet 2 is open. In it, you see a dishsponge 1, and a plate 1.
- this command depends on: "you are at cabinet 2" 有证据
- ledger after step 6: at **cabinet 2** (step 5), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 7

- agent's command: `go to cabinet 3`
- game reply: You arrive at cabinet 3. On the cabinet 3, you see a plate 2.
- ledger after step 7: at **cabinet 3** (step 7), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 8

- agent's command: `go to cabinet 4`
- game reply: You arrive at cabinet 4. On the cabinet 4, you see nothing.
- ledger after step 8: at **cabinet 4** (step 8), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 9

- agent's command: `go to cabinet 5`
- game reply: You arrive at cabinet 5. The cabinet 5 is closed.
- ledger after step 9: at **cabinet 5** (step 9), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 10

- agent's command: `open cabinet 5`
- game reply: You open the cabinet 5. The cabinet 5 is open. In it, you see a dishsponge 2, a peppershaker 1, and a soapbottle 1.
- this command depends on: "you are at cabinet 5" 有证据
- ledger after step 10: at **cabinet 5** (step 9), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 11

- agent's command: `go to cabinet 6`
- game reply: You arrive at cabinet 6. The cabinet 6 is closed.
- ledger after step 11: at **cabinet 6** (step 11), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 12

- agent's command: `open cabinet 6`
- game reply: You open the cabinet 6. The cabinet 6 is open. In it, you see nothing.
- this command depends on: "you are at cabinet 6" 有证据
- ledger after step 12: at **cabinet 6** (step 11), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 13

- agent's command: `go to countertop 1`
- game reply: You arrive at countertop 1. On the countertop 1, you see a cellphone 1, a creditcard 3, a creditcard 1, and a pan 1.
- ledger after step 13: at **countertop 1** (step 13), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 14

- agent's command: `go to countertop 2`
- game reply: You arrive at countertop 2. On the countertop 2, you see a creditcard 2, a knife 2, a knife 1, a statue 1, and a tomato 3.
- ledger after step 14: at **countertop 2** (step 14), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 15

- agent's command: `go to countertop 3`
- game reply: You arrive at countertop 3. On the countertop 3, you see a bowl 2, a bowl 1, a butterknife 1, a cellphone 3, a cellphone 2, a cup 1, a houseplant 1, a knife 3, a plate 3, a soapbottle 2, a spatula 1, a spoon 1, a vase 3, and a vase 2.
- ledger after step 15: at **countertop 3** (step 15), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 16

- agent's command: `go to drawer 1`
- game reply: You arrive at drawer 1. The drawer 1 is closed.
- ledger after step 16: at **drawer 1** (step 16), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 17

- agent's command: `open drawer 1`
- game reply: You open the drawer 1. The drawer 1 is open. In it, you see a fork 1.
- this command depends on: "you are at drawer 1" 有证据
- ledger after step 17: at **drawer 1** (step 16), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 18

- agent's command: `go to drawer 2`
- game reply: You arrive at drawer 2. The drawer 2 is closed.
- ledger after step 18: at **drawer 2** (step 18), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 19

- agent's command: `open drawer 2`
- game reply: You open the drawer 2. The drawer 2 is open. In it, you see a fork 2.
- this command depends on: "you are at drawer 2" 有证据
- ledger after step 19: at **drawer 2** (step 18), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 20

- agent's command: `go to drawer 3`
- game reply: You arrive at drawer 3. The drawer 3 is closed.
- ledger after step 20: at **drawer 3** (step 20), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 21

- agent's command: `open drawer 3`
- game reply: You open the drawer 3. The drawer 3 is open. In it, you see nothing.
- this command depends on: "you are at drawer 3" 有证据
- ledger after step 21: at **drawer 3** (step 20), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 22

- agent's command: `go to shelf 1`
- game reply: You arrive at shelf 1. On the shelf 1, you see a papertowelroll 1, a saltshaker 1, and a statue 2.
- ledger after step 22: at **shelf 1** (step 22), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 23

- agent's command: `go to shelf 2`
- game reply: You arrive at shelf 2. On the shelf 2, you see a dishsponge 3, a mug 1, and a vase 1.
- ledger after step 23: at **shelf 2** (step 23), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 24

- agent's command: `go to shelf 3`
- game reply: You arrive at shelf 3. On the shelf 3, you see nothing.
- ledger after step 24: at **shelf 3** (step 24), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 25

- agent's command: `go to microwave 1`
- game reply: You arrive at microwave 1. The microwave 1 is closed.
- ledger after step 25: at **microwave 1** (step 25), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 26

- agent's command: `open microwave 1`
- game reply: You open the microwave 1. The microwave 1 is open. In it, you see nothing.
- this command depends on: "you are at microwave 1" 有证据
- ledger after step 26: at **microwave 1** (step 25), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 27

- agent's command: `go to toaster 1`
- game reply: You arrive at toaster 1. On the toaster 1, you see nothing.
- ledger after step 27: at **toaster 1** (step 27), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 28

- agent's command: `go to coffeemachine 1`
- game reply: You arrive at coffeemachine 1. On the coffeemachine 1, you see nothing.
- ledger after step 28: at **coffeemachine 1** (step 28), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 29

- agent's command: `go to stoveburner 1`
- game reply: You arrive at stoveburner 1. On the stoveburner 1, you see a pan 1.
- ledger after step 29: at **stoveburner 1** (step 29), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 30

- agent's command: `go to garbagecan 1`
- game reply: You arrive at garbagecan 1. On the garbagecan 1, you see a apple 2, a apple 1, a egg 2, a egg 1, a potato 2, and a potato 1.
- ledger after step 30: at **garbagecan 1** (step 30), holding **nothing**; taken for the task: -; done: -; tools that worked: -; ruled out: -

## Step 31

- agent's command: `take apple 1 from garbagecan 1`
- game reply: You pick up the apple 1 from the garbagecan 1.
- this command depends on: "you are at garbagecan 1" 有证据; "your hands are empty" 有证据; "apple 1 is in/on garbagecan 1" 有证据
- ledger after step 31: at **garbagecan 1** (step 30), holding **apple 1** (step 31); taken for the task: apple 1 is the apple the task asks for [有证据, step 31]; done: -; tools that worked: -; ruled out: -

## Step 32

- agent's command: `go to microwave 1`
- game reply: You arrive at microwave 1. The microwave 1 is open. In it, you see nothing.
- ledger after step 32: at **microwave 1** (step 32), holding **apple 1** (step 31); taken for the task: apple 1 is the apple the task asks for [有证据, step 31]; done: -; tools that worked: -; ruled out: -

## Step 33

- agent's command: `heat apple 1 with microwave 1`
- game reply: You heat the apple 1 using the microwave 1.
- this command depends on: "you are holding apple 1" 有证据; "you are at microwave 1" 有证据; "apple 1 is the apple the task asks for" 有证据; "a microwave can heat things" 没证据
- ledger after step 33: at **microwave 1** (step 32), holding **apple 1** (step 31); taken for the task: apple 1 is the apple the task asks for [有证据, step 31]; done: apple 1: heat (step 33); tools that worked: a microwave can heat things (step 33); ruled out: -

## Step 34

- agent's command: `go to fridge 1`
- game reply: You arrive at fridge 1. The fridge 1 is open. In it, you see a bread 3, a bread 2, a bread 1, a lettuce 1, a tomato 2, and a tomato 1.
- ledger after step 34: at **fridge 1** (step 34), holding **apple 1** (step 31); taken for the task: apple 1 is the apple the task asks for [有证据, step 31]; done: apple 1: heat (step 33); tools that worked: a microwave can heat things (step 33); ruled out: -

## Step 35

- agent's command: `move apple 1 to fridge 1`
- game reply: You move the apple 1 to the fridge 1.
- this command depends on: "you are holding apple 1" 有证据; "you are at fridge 1" 有证据; "fridge 1 is open" 有证据; "apple 1 is the apple the task asks for" 有证据; "apple 1 has been heated" 有证据
- ledger after step 35: at **fridge 1** (step 34), holding **nothing**; taken for the task: apple 1 is the apple the task asks for [有证据, step 31]; done: apple 1: heat (step 33); tools that worked: a microwave can heat things (step 33); ruled out: -

