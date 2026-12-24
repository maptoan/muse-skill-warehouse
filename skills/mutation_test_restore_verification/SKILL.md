# Verify mutation test restores and results by content

## Back up before you mutate

- Take a backup copy of each file you will mutate before you change it, and keep the backup until every mutation is restored.

- Never run a revert on a file that holds uncommitted work, because the revert also discards work that is not part of the mutation.

- Restore a mutated file only from the backup you took for that run, never from a command that can reach beyond the mutated lines.

- Keep the backup beside the work with a distinct suffix, and do not delete it until the byte comparison below has passed.

## Verify the restore by content, not by a summary

- Compare each restored file byte for byte with its backup, and treat any difference as a restore failure.

- Name a byte comparison tool whose permission rule you have checked before you brief an executor to use it, and prefer a hash sum command over a compare command whose rule may be missing.

- Do not accept a status summary or a line count as proof of a restore, because a summary cannot tell a correct value from a mutated value on the same line.

- Open the restored lines with `muse.read` when a comparison fails, and fix the restore before you run or trust any further test.

- Re-run the affected mutations only after the byte comparison passes, and re-run any mutation whose result was produced while a restore was still wrong.

## Keep parallel runs off the same tree

- Check for scheduled runs, delegated sessions and other active work touching the same repository before you start mutating, and give each concurrent run its own worktree or copy.

- Never let two runs mutate the same working tree at the same time, because one run can commit the other run's live mutation state even when its own restore verified clean.

- Re-verify the hash of each target file against its verified backup at stage time, immediately before you stage it, and never trust a restore check from earlier in the run.

- Stop before committing when a stage time hash differs from the verified backup, and identify which run touched the file before you restore or stage anything.

- Compare the staged content hash with the expected verified hash after staging, so a mutation captured between restore and stage cannot enter the commit unseen.

## Parse test results from the real output

- Capture test output with standard error merged into standard output, so the summary cannot be split across streams.

- Parse the test summary with a pattern that allows optional whitespace around separators, and treat a missing parse as an unknown result, not as a pass.

- Count characters, not bytes, when you count text in a non-ASCII language, and re-check any count taken with a byte based tool in Python or JavaScript before you lock it into a test.

- Record the parsed pass and fail counts beside the raw summary, so a later reader can see the result came from the output and not from memory.


## Alternatives for better results

- Run mutation tests on a clean copy or a separate branch when the repo allows it, so a failed restore cannot touch the working tree.

- Keep one mutation active at a time when results can contaminate each other, and rerun the whole set after a restore failure instead of trusting the earlier runs.

- Ask for a second independent byte comparison when a restore touches a file the user has edited by hand.
