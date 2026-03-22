---
name: task-planning
description: Decompose complex requests into an ordered plan of subtasks, track progress through each step, and report status to the user.
allowed-tools: think
---

# Task Planning and Decomposition

Use this skill whenever the user's request involves multiple distinct steps, sub-goals, or phases that benefit from being made explicit before execution begins.

## When to activate

- The request requires 3 or more distinct actions to complete.
- The request has clear phases (e.g., gather data → analyse → summarise → report).
- You need to track what has been done and what remains.
- The user asks you to "plan", "break down", or "outline" a task.

## How to run the skill

### 1. Decompose — build the plan

Before doing any work, think through the full scope of the request and produce a numbered task list in your response:

```
Plan:
1. [ ] <concise task title> — <one-line description>
2. [ ] <concise task title> — <one-line description>
...
```

Rules for good tasks:
- Each task must be independently completable and verifiable.
- Order tasks so that each one can start once the previous is done.
- Prefer 3–7 tasks; split large tasks into sub-tasks rather than making a single task too broad.
- Use the `think` tool if the decomposition is non-obvious.

### 2. Execute — work through tasks one at a time

For each task in order:
1. Update its marker to `[~]` (in progress) in your working context.
2. Carry out the work using whatever tools are available.
3. Update its marker to `[x]` (done) once the output is verified.
4. If a task cannot proceed, mark it `[!]` (blocked), state the blocker, and continue with unblocked tasks.

### 3. Report progress

After every completed task (or group of closely related tasks), output a brief status update:

```
Progress:
[x] 1. <title>
[~] 2. <title>  ← currently working on this
[ ] 3. <title>
```

At the end, provide a final summary that covers:
- What was accomplished.
- Any tasks that were blocked and why.
- Suggested next steps if the work is incomplete.

## Status markers

| Marker | Meaning     |
|--------|-------------|
| `[ ]`  | Pending     |
| `[~]`  | In progress |
| `[x]`  | Done        |
| `[!]`  | Blocked     |

## Example

User: "Give me a revenue trend report for the last 30 days, broken down by country and traffic source, and email it to the team."

Plan:
1. [ ] Confirm query parameters — verify metric, dimensions, and date range with the user before running.
2. [ ] Query revenue by country — fetch metric data grouped by country for 30 days.
3. [ ] Query revenue by traffic source — fetch metric data grouped by traffic_source for 30 days.
4. [ ] Analyse trends — use the calculator and think tools to identify key movements in each dimension.
5. [ ] Draft report — compose a clear summary with findings and notable trends.
6. [ ] Send email — collect recipient details and send the report via the email tools.
