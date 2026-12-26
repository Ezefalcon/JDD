# Reviewing the skill

Do this every 10 finished runs. Run `metrics.py report` and look for:

| What the numbers show | What to do |
|---|---|
| A step found nothing in most runs at a level | Remove it from that level |
| The user found problems that a step should have caught | Strengthen that step, or raise the level for that kind of change |
| Level 0 or 1 runs woke helpers | Tighten when they are used |
| One step takes most of the cost | Shorten what it is asked to do before removing it |
| Many fix rounds | The plans or acceptance criteria are too vague |
| Levels raised after building | Sizing misses something: add it to the project's risk map |

The numbers cannot show what would have happened without the skill, and 10 runs is a small sample. Say so, and ask the user whether each step was worth it.

Propose at most three changes, each tied to a number or a run. Edit the skill only after the user agrees, and prefer removing text to adding it. Then run `metrics.py reviewed`.
