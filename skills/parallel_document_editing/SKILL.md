# Edit a large document with parallel workers

## Split the work

- Divide the document into contiguous chunks with explicit boundaries, such as paragraph ranges or section numbers, and give each worker exactly one chunk.

- Fix the shared rules once before anyone starts: term locks, pronoun locks, name spellings, and the exact output format each worker must return.

- Keep one coordinator that merges the chunks and owns verification. Workers never edit outside their chunk and never merge.

## Brief the workers against mechanical damage

- Ban global find-and-replace on single characters and short tokens in the worker brief. Apply replacements one occurrence at a time and check the surrounding text.

- Give each worker a protected-token list for the language and domain, such as Han-Viet compounds like y hệt, quy y, or y tế where one character changes the meaning. Workers must never replace a listed token.

- Require each worker to report which replacement classes it applied and how many instances it changed, so you know which damage patterns to scan for.

## Scope each locked term before applying it

- Define each locked term by the referent class it covers before you apply it, and write down the classes it does not cover.

- Treat approval of a term form as approval for that referent class only, and never extend it to compounds or descriptions that merely contain the source word.

- Keep a descriptive form where the source describes a material or a kind of object, such as a house, wall, tomb, or unfired figure, even when the locked form is correct for the standalone object.

- List every exception site by position before you apply the lock, and keep those sites out of the script or worker brief.

- Count the applications by referent class after you apply the lock, and read a sample from each class in context before you deliver.

- Search the merged document for the locked form in classes outside its scope, and restore any such site to its descriptive form verbatim before you deliver.

## Verify the merge

- Check that every chunk is present, that boundaries neither overlap nor leave gaps, and that the total paragraph or section count matches the source.

- Confirm each locked term and name kept its approved form across chunk boundaries, since drift hides at the seams.

## Scan the content independently

- Run content-pattern scans over the merged document for the damage classes the workers could introduce, such as replace-all residue, duplicated segments, and dropped sentences. Never treat structural checks as content verification.

- Search for known-bad patterns explicitly, for example protected tokens with the replacement applied, and read a sample of hits in context before clearing them.

- Hold delivery until the scan is clean. When a scan finds damage, fix every instance with a script, re-scan, and log what the script changed.


## Alternatives for better results

- Run one worker over the whole document when it is short enough, since a single pass removes merge and boundary risk entirely.

- Have one worker extract the term and pronoun locks from the source first and approve those locks yourself before the parallel run starts, when the document has many locked terms.
