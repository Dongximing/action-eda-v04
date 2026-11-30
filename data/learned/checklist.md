# Checklist written by the agent's model from training failures

40 failed commands from valid_seen training games; 120 questions merged.

| # | question | applies to | covers |
|---|---|---|---|
| 1 | Is the agent currently at the location of the target object or receptacle? | go to, take, put, open, close, use, clean, heat, cool | 45 |
| 2 | Is the agent currently holding the object named in the command? | take, put, open, close, use, clean, heat, cool | 38 |
| 3 | Is the target object currently located inside the target receptacle? | take, put, open, close, use, clean, heat, cool | 22 |
| 4 | Is the target receptacle currently open? | take, put, close, use, clean, heat, cool | 18 |
| 5 | Is the target receptacle accessible and not locked? | go to, open, close, use, clean, heat, cool | 12 |
| 6 | Is the object currently accessible for the specified action (e.g., not broken, water available, hot enough)? | use, clean, heat, cool | 9 |
| 7 | Is the target location a valid destination for placing the carried object? | put | 5 |
| 8 | Does the agent have the correct permission or key to interact with the target? | open, close, use | 4 |
| 9 | Is the action string exactly matching one of the available actions in the list? | go to, take, put, open, close, use, clean, heat, cool | 3 |
| 10 | Is the target object an appliance that requires a 'use' action rather than a 'go to' action? | go to, use | 2 |
