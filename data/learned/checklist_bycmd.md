# Checklist per command, written by the agent's model (merged per command from the v2 analyses)

## go to recep  (15 questions from its own failures)

1. Is the agent currently at the location named in the 'go to' command, or is that location the correct target for the current task step? (covers 10)
2. Does the place named in the command contain the object required by the task, and is it a valid destination for the current task step? (covers 4)
3. Is the place named in the command currently accessible, visible, and mentioned in the current environment description? (covers 5)
4. Is the object required for the task currently located at the place named in the command? (covers 3)

## take obj from recep  (15 questions from its own failures)

1. Is the object named in the command currently located in the place named in the command? (covers 1)
2. Does the current observation of the place named in the command list the object named in the command? (covers 2)
3. Has the agent successfully arrived at the place named in the command? (covers 5)
4. Is the receptacle named in the command currently open? (covers 4)

## put obj in/on recep  (15 questions from its own failures)

1. Does the agent currently hold the object named in the command? (covers 5)
2. Is the receptacle named in the command currently open? (covers 3)
3. Is the object named in the command the specific item required by the task goal? (covers 4)
4. Is the place named in the command the correct target location for the task? (covers 2)

## open recep  (15 questions from its own failures)

1. Is the place named in the command currently closed, a container that can be opened, accessible, and is the agent in the immediate vicinity? (covers 10)
2. Is the receptacle already open or is the object already inside it? (covers 2)
3. Does the current task require opening the specific place named in the command? (covers 1)
4. Has the agent previously confirmed that the place named in the command exists and is openable? (covers 1)

## close recep  (12 questions from its own failures)

1. Is the agent currently holding an object and is the target receptacle currently open? (covers 10)

## use obj  (0 questions from its own failures)


## clean obj with recep  (15 questions from its own failures)

1. Is the agent currently carrying the object named in the command, and is that object dirty or in need of cleaning? (covers 5)
2. Is the receptacle named in the command currently open, accessible, and containing water or a cleaning agent? (covers 4)
3. Is the object named in the command currently located at the place named in the command (i.e., not being carried by the agent)? (covers 3)
4. Is the object named in the command already clean? (covers 1)

## heat obj with recep  (15 questions from its own failures)

1. Is the agent currently carrying the object named in the command, and is the receptacle named in the command open and capable of heating? (covers 12)
2. Is the object currently located at the place named in the command (i.e., sitting on the heating appliance)? (covers 6)
3. Is the object in a state compatible with the heating action (e.g., not already hot or in a state that prevents heating)? (covers 4)
4. Is the task goal consistent with heating the specified object? (covers 2)

## cool obj with recep  (15 questions from its own failures)

1. Is the agent currently carrying the object named in the command? (covers 5)
2. Is the receptacle named in the command currently open? (covers 4)
3. Is the agent currently located at the receptacle named in the command? (covers 1)
4. Is the object named in the command currently inside the receptacle named in the command? (covers 1)
