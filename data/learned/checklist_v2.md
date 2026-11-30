# Checklist v2 written by the agent's model (contrasts: worked vs failed, won vs lost)

40 commands with no effect, 10 won/lost episode pairs; 147 questions merged.

| # | question | applies to | covers |
|---|---|---|---|
| 1 | Is the agent currently located at the target location specified in the command? | go to, take, put, open, close, use, clean, heat, cool | 25 |
| 2 | Is the agent currently carrying the object named in the command? | put, clean, heat, cool | 18 |
| 3 | Is the object named in the command currently located at the place named in the command? | take, open, close | 12 |
| 4 | Is the receptacle named in the command currently open? | take, put, open, close, clean, heat, cool | 15 |
| 5 | Is the receptacle named in the command currently empty? | put | 3 |
| 6 | Is the object named in the command currently being carried by the agent? | clean, heat, cool | 9 |
| 7 | Is the object named in the command currently located on the place named in the command? | take, use | 4 |
| 8 | Is the place named in the command a valid destination/source for the current task step? | go to, take, put, clean, heat, cool | 6 |
| 9 | Is the object currently in a state compatible with the action (e.g., dirty for cleaning, cold for heating)? | clean, heat, cool | 5 |
| 10 | Has the agent successfully navigated to the location where the object needs to be placed or interacted with? | take, put, open, close, use, clean, heat, cool | 8 |
