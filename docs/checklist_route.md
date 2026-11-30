# 检查清单路线：怎么跑的、清单在哪里

这份文档记录"用一份检查清单代替手写前提"这条路线：已经跑过的两次先导实验，每次用的是哪份清单、哪条命令、什么设置，结果在哪里；所有清单文件的位置；以及怎么复现和接着做。主 README 的"最新进展"一节有更短的总结。

## 一句话

agent（qwen3.5-9b 标准 ReAct）不改。旁边的控制器每一步做两件事：

1. **记小本子**：本地的 Jev（OneJev1.6-4B）读游戏回复，记下在哪、拿着什么、哪些地方开着或关着、东西上次在哪里看到。
2. **执行前查清单**：agent 要执行一条命令前，把这类命令的清单题交给 Jev 回答（是 / 否 / 小本子看不出来）。**有一道答"否"就不执行**，改成 `look`，并告诉 agent 是哪道题没过，例如：
   `Not run: before this command, the check "Is the agent at the specified location?" was answered no.`

除此之外控制器什么都不做：没有手写的前提规则，没有"先加工再放"的规则，没有完成检查，也没有失败后回溯。代码在 `scripts/dep_graph_jev.py` 的 `ChecklistGraph`，运行时组名是 `--arm react_dep_checklist`。

## 清单在哪里

| 文件 | 是什么 | 谁写的 |
|---|---|---|
| `data/learned/checklist_v2.json` | 第 1 步的原始分析：40 条失败命令和 10 对赢局 / 输局，每条附 qwen 写的"为什么错"和 1–3 道题（`analyses` 字段） | qwen3.5-9b |
| `data/learned/checklist_vote.json` / `.md` | **候选清单**：按命令合并后的题，每种命令 5 份草稿加投票，共 82 道候选题（`per_command.<命令>.groups`，归并失败的命令看 `drafts`） | qwen3.5-9b |
| **`data/learned/checklist_handpicked.json`** | **两次先导实验用的清单**：从 82 道候选题里**人工挑出的 14 道**，原样照抄，没有改写也没有新增，文件里的 `note` 写明了这一点 | 人工挑选（Claude） |
| `data/learned/checklist_checked.json` / `.md` | 第 2 步的产出：用 Jev 在训练局上检验后留下的题。**还没生成**（第 2 步暂停了） | 数据筛选 |
| `data/learned/checklist_checked_qwen.json` / `.md` | 同上，但由 qwen 答题检验（方案 2）。**还没生成** | 数据筛选 |
| `data/learned/checklist.json`、`checklist_v2.md`、`checklist_bycmd.*` | 早期版本（v1、v2 合并版、不投票的按命令合并版），只作记录 | qwen3.5-9b |

运行时读哪份清单：默认读 `data/learned/checklist_checked.json`，用环境变量 `CHECKLIST_FILE=...` 可以换成别的文件（先导用的就是这个办法）。只有 `kept: true` 的题才会被问到。清单文件不存在、或者一道题都没留下时，程序会直接报错退出，不会空跑。

### 先导用的 14 道题（`checklist_handpicked.json`）

| 命令 | 题目 |
|---|---|
| take | Is the specified object located at the specified place? / Is the agent at the specified location? |
| put | Does the agent currently hold the object named in the command? / Is the receptacle named in the command currently open? / Is the agent currently at the location of the receptacle named in the command? |
| open | Is the place named in the command currently closed? / Has the agent successfully arrived at the location of the place named in the command? |
| close | Is the target receptacle open? |
| use | Does the agent currently carry the specific object required by the task? |
| clean | Is the agent currently holding or carrying the object? |
| heat | Does the agent currently carry the object named in the command? / Is the object named in the command the one required to complete the task? |
| cool | Is the agent currently located at the receptacle named in the command? / Is the object named in the command currently being carried by the agent? |
| go to | 不检查（候选题都不对，比如"已经在那里了吗"方向是反的） |

挑选时的两个取舍：put 下面没有放"东西是不是任务要的"，否则拿错东西后放不下，就会卡死；clean 和 heat 下面没有"你在那里吗"，因为候选题里没有这道题，不能自己加。

## 跑过的两次先导

两次用的是同一份清单（`checklist_handpicked.json`）、同一个 agent（qwen3.5-9b，OpenRouter，parasail 线路，ReAct 提示词，每次最多输出 1536 个 token，每局最多 50 步，seed 0，4 局并行），读回复和答题都是本地的 Jev（OneJev1.6-4B，`http://127.0.0.1:8000/v1/systemone`）。每次都是全新运行，不复用任何旧答案。

### 先导 1：是 / 否回答，小本子是两张总表 → 1 / 35

```bash
CHECKLIST_FILE=data/learned/checklist_handpicked.json OUT=runs/online/pilot_react_dep_checklist_handpicked \
  scripts/run_arm35.sh react_dep_checklist
```

- 结果：`runs/online/pilot_react_dep_checklist_handpicked/`（汇总在 `summary_react_dep_checklist_t1536.md`）。
- 1082 次检查里拦了 710 次（66%）。用手写规则核对，有 501 次（71%）拦下的其实是能成功的命令。
- 原因：小本子只列了"关着的地方"，Jev 把"看不出来"答成了"否"；而且 4B 模型在总表里查名字查不准。光是开关类的三道题就拦了 629 次。
- 运行日志最后那行 `line 14: 1536: command not found`，是因为运行期间改了脚本；它出现在全部跑完之后，不影响结果。

### 先导 2：三选一回答，小本子逐项写 → 6 / 9

改了两处（提交 `b3b841e`）：

1. 每道题三选一：是 / 否 / 小本子看不出来（`ANSWER_OPTS`），**只有"否"才拦**；
2. 小本子改成逐项写出命令里提到的每样东西的状态（`notebook_for`），例如
   `cabinet 1: nothing read about it yet`、`drawer 2: read as closed (step 9)`、`saltshaker 1: carried by the agent`。

```bash
GAMES=u013,u047,u072,u083,u095,u097,u101,u102,u115 \
CHECKLIST_FILE=data/learned/checklist_handpicked.json OUT=runs/online/pilot2_react_dep_checklist_handpicked_9 \
  scripts/run_arm35.sh react_dep_checklist
```

结果：`runs/online/pilot2_react_dep_checklist_handpicked_9/`

| 局 | 先导 2 | ReAct 重跑 | 安慰剂 | 只有状态（Jev 读） | 完整版 |
|---|---|---|---|---|---|
| u013 | ✅ 20 步 | ✅ | ✅ | ✅ | ✅ |
| u047 | ❌ | ❌ | ❌ | ❌ | ✅ |
| u072 | ✅ 24 步 | ✅ | ✅ | ✅ | ✅ |
| u083 | ❌ | ❌ | ❌ | ❌ | ✅ |
| u095 | ✅ 36 步 | ✅ | ❌ | ✅ | ✅ |
| u097 | ✅ 9 步 | ✅ | ❌ | ✅ | ✅ |
| u101 | ✅ 21 步 | ✅ | ❌ | ✅ | ✅ |
| u102 | ✅ 30 步 | ❌ | ✅ | ❌ | ✅ |
| u115 | ❌ | ❌ | ✅ | ✅ | ✅ |
| **合计** | **6** | 5（另一次重跑 3） | 4 | 6 | 9 |

- 138 次检查里拦了 36 次（26%）。用手写规则核对，23 次拦对，13 次拦错（36%）。
- 输掉的 3 局：
  - u047：拿了 handtowel 当 cloth。清单里没有"是不是任务要的东西"这道题，所以没拦住。
  - u083：拿了 cup 当 mug；人在冰箱前，"你在那里吗"却被答成"否"，误拦。
  - u115：人在微波炉前，put 时被"你在那里吗"反复误拦。
- 还在误拦的题：cool 的 "Is the agent currently located at the receptacle…"（6 次拦截里 4 次错），put 的 "Is the agent currently at the location of the receptacle…"（9 次里 3 次错），以及开关类的题。

"拦对还是拦错"是用手写规则（`scripts/dep_graph.py`，正则读回复）重放同一局来判断的。它只覆盖在哪、拿着什么、手是否空着、东西在哪、开没开这几类前提，所以只是近似的统计。

## 怎么看一局里每次检查问了什么、答了什么

每局的 `<局号>/react_dep_checklist_t1536.json` 里：

- `dep_graph.events` 里 `type == "checklist"` 的记录：第几步、命令、每道题的回答（`answers`：yes / no / not shown）、答"否"的题（`no`）。先导 1 那次还没有 `answers` 字段。
- `dep_graph.blocked`：哪几步被拦、告诉了 agent 什么、实际执行了什么。
- `history`：每一步执行的命令和游戏回复。

Jev 的原始请求和回答在同一个文件夹的 `calls.sqlite` 里（表 `requests`、`answers`，`operation` 为 `judge-depchecklist-checklist` 的是答清单，`judge-depchecklist-read` 的是读回复）。

## 准备

- 跑游戏用装有 textworld 和 alfworld 的 Python，默认路径是 `~/state-audit-pilot/.venv/bin/python`，可以用 `ALFWORLD_PYTHON=...` 换。
- OpenRouter key：`export OPENROUTER_API_KEY=...`，或者把 key 存进仓库根目录的 `.openrouter_key`（已加入 git 忽略），例如 `pbpaste > .openrouter_key`。
- Jev 服务：`scripts/onejev_mac_server.py`，地址 `http://127.0.0.1:8000/v1/systemone`。它一次只处理一个请求，所以 9 局大约要 40–60 分钟，35 局要 3–4 小时。**运行期间不要改 `scripts/run_arm35.sh`**：bash 是边跑边读脚本的，改了会出错。

## 接着做

1. **第 2 步：用训练数据筛掉误拦的题**（只用本地 Jev，不需要 key）：
   ```bash
   python3 scripts/learn_rules.py read           # Jev 把训练局读成小本子（可续跑）
   python3 scripts/check_checklist.py ask        # Jev 用同样的三选一方式回答 82 道候选题
   python3 scripts/check_checklist.py score      # -> data/learned/checklist_checked.md
   ```
   打分规则：答"否"的命令其实成功了、而且那局最后赢了，算误拦；答"否"的命令失败了（Nothing happens），或者命令成功但那局最后输了，算拦对。误拦率不超过 10%、至少答过 3 次"否"、至少拦对 2 次的题才保留。
   **注意**：`runs/online/analysis/rule_readings.jsonl` 里已经读过的那部分，是在小本子加上"开着的地方"之前读的，最好删掉重新读，这样训练时和测试时的小本子才一致。
2. **用筛选后的清单跑 35 局**：`scripts/run_arm35.sh react_dep_checklist`，默认就读 `checklist_checked.json`。
3. **全部用 qwen（方案 2，不用 Jev，更快）**：`scripts/run_qwen_plan2.sh`。
4. **还缺的题**："拿的东西是不是任务要的"在 take 和 put 下面都没有候选题（u047、u083 就输在这里），"拿东西时手要空"也没有。要补上这些，得在第 1 步多给模型一些赢局 / 输局的对比，或者换一个更强的模型来出题。

## 第二个环境：TextCraft（ReAct 基线已接好）

`scripts/run_textcraft.py`：和 ALFWorld 用同一个 agent（qwen3.5-9b，OpenRouter，parasail 线路，标准 ReAct，temperature 0，关闭推理，每次最多输出 1536 个 token，不复用旧答案），每局最多 40 步（和 ADaPT 一样）。测试局是种子 0–199（ADaPT / StateAct 的测试集大小）。提示词里的示范对局是种子 200：根据开局给出的配方自动解出，并在环境里逐步验证过，所以没有用到任何测试局。

```bash
python3 -m venv .venv-textcraft && .venv-textcraft/bin/pip install textcraft     # 只需一次
.venv-textcraft/bin/python scripts/run_textcraft.py --out runs/textcraft/react_v2 --seeds 0-19     # 先小跑 20 局
.venv-textcraft/bin/python scripts/run_textcraft.py --out runs/textcraft/react_v2 --seeds 0-199    # 全部，中断可续跑
```

每局一个 `s<种子>.json`（开局、每一步模型的输出、命令、回复），汇总在 `summary.json`（赢了几局、哪些局输了）。和 ALFWorld 一样，之后在 ReAct 输掉的局上测我们的方法：TextCraft 的状态是背包和配方，小本子和清单都要换成 TextCraft 的，框架不变。

两个坑：textcraft 0.0.3 的默认数据路径在新版 Python 上会出错（脚本里已传入路径绕过）；命令必须和开局列出的配方写法完全一致（原料有时是类别名，比如 "planks"）。Codex 写的 `run_prefix_textcraft.py` 没用：它 `from textcraft import TextCraft` 会导入失败，而且没有示范对局。

### TextCraft 前 20 局（提示词版本 1）：15/20

结果在 `runs/textcraft/react/`。输掉的 5 局：s13（purple bed）和 s14（blue bed）卡在配方里的类别名 `planks`——必须写成 `oak planks` 才能合成（在环境里验证过：`craft 1 purple bed using 3 purple wool, 3 oak planks` → Crafted），而版本 1 的提示词要求"照抄配方"；s3（lodestone）把同一个合成命令重复 17 次、数量没算对；s5（cyan banner）做齐 6 份青色羊毛却忘了还要 1 根木棍；s17（light blue banner）一份一份做羊毛，40 步不够。屏幕上大量的 `Wrong Item Count for: ...` 是 textcraft 自己的调试输出（agent 把配方两边的数量都乘了倍数），不是输局；版本 2 已把它关掉。

提示词版本 2（`PROMPT_VERSION = 2`）改了这一句规则说明，是看了这 20 局之后改的：改的是一句写错的游戏规则，不是为了提分。正式的 200 局用版本 2，结果放 `runs/textcraft/react_v2/`。
