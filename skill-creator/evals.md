# Evals - skill-creator

Binary checks, cap ~12, graded against any skill this skill produces or revises.
Grading loop: references/self-improving.md.

1. Does the description lead with when-to-use triggers (not a workflow summary or a what-it-is definition), in third person?
2. Does the description fire on a realistic user phrasing of the job, read cold?
3. Is the SKILL.md body under ~500 words, or is every excess section tied to a failing check?
4. Does every instruction in the body counter a failure observed in the baseline run (nothing the bare model already did right)?
5. Is every bundled file linked from SKILL.md with the condition for reading it?
6. Are all shipped directories non-empty and free of placeholder/TODO content?
7. Has every script been run once successfully on the current platform?
8. Does `python scripts/quick_validate.py <skill-dir>` pass?
9. Does the draft survive the anti-patterns.md sweep with nothing flagged?
10. If the skill produces gradeable output, do evals.md and memory.md exist with binary checks and a bounded log?
