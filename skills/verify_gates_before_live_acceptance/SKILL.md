# Verify the gate before live acceptance

## List every acceptance criterion and wire it into the gate

- Write the full list of criteria that live acceptance will judge before you run any code verification.

- Match each acceptance criterion to the in-loop gate condition that blocks on it, and treat a criterion with no blocking condition as a gap to fix before you trust a pass.

- Name the deciding metric and its threshold for every criterion, and require every approval or gate report to state that metric value beside its threshold.

- Treat an easier proxy as unverified evidence, such as recall within five results standing in for a rank one gate, catalog presence or a fresh token standing in for an eligibility probe, or a secondary source value standing in for an official close.

- Run the deciding probe itself before you report a pass, and keep the proxy result labelled as a proxy until that probe returns.

- Check that a criterion measured only in a report field still triggers the repair or retry path, because a measured but non-blocking criterion never gets repaired.

- Sum the gate list against the acceptance list after every fix round, since a fix round can add a criterion to acceptance without wiring it into the gate.

- Trace every input a gate, repair or post check needs from the stage that produces it to the stage that consumes it in the real flow, and treat a missing handoff as a gap even when a fixture supplies that input directly.

- Put an arrival assertion or a logged count at the consuming stage for each such input, so a run where the input never arrives fails loudly instead of passing silently.

## Test the gate with control cases

- Feed the gate a known bad case for every criterion and confirm it fails, and feed it a known good case and confirm it passes.

- Add boundary cases at the exact threshold value and cases in every surface the output can take, such as body text, bullet lines, headings, captions and exported forms.

- Add a control case for every form your own transforms can produce, because a transform that renames a violation into a new form can hide it from a gate that only knows the old form.

- Add a control case where a downstream model judge or adjudicator rewrites a deterministically merged value back to a rejected variant and adds a plausible note for the change, and confirm the final gate still fails that output.

- Prove the measurement environment matches production before you measure, and confirm the fonts, assets and data the real surface loads are present in the test environment.

- Run a condition matrix across the conditions that can change the result, such as viewport width, content length and workflow phase, and report which combinations fail and which pass.

- Treat a disagreement between a test measurement and a real browser observation as a measurement environment defect until a production faithful remeasurement settles it.

- Label each fix as required under a named failing condition or defensive, so a conditional defect never reads as a universal one.

- Keep every live failure you have ever seen in a regression corpus and run the gate over the whole corpus after each fix round.

- Classify each failure you find before you fix it, as a gate that misses, a repair that cannot fix, an acceptance check that rejects a good repair, or a measurement artifact in the gate itself.

- Fix the class you found, and never answer a measurement artifact with more repair attempts.

## Keep the fixer and the gate measuring the same thing

- Make the fixer and the gate share one counting implementation for every measured value, and test both against the same sample text.

- Run every transform and repair step, then audit the transformed output again, because the verdict that matters is the one on the final form.

- Reapply every deterministic invariant mechanically after the last model step that can rewrite the output, and never rely on a prompt instruction asking the model to preserve a merge, a spelling or a canonical form.

- Limit that reapplication to pairs and forms established in the current run, and keep deliberate pre-existing distinctions that the record marks as separate.

- Log how many items the post model reapplication changed, and treat a zero count on a run known to contain the triggering pairs as a sign the inputs never arrived.

- Search the transformed output for renamed or reworded forms of each violation, and add any form the gate cannot see to the control cases.

- Check the gate script itself against a hand-checked sample, and read the flagged lines in context before you accept a surprising count.

- Treat a count that merges lines, drops a surface or splits a unit differently from the acceptance count as a gate defect, and fix the gate before the next run.

## Measure generation separately from retrieval

- Split every retrieval metric from every generation metric in the gate report, and never let retrieval parity, recall or rank results pass a generation criterion.

- Score the generated prose claim by claim against the retrieved content, and count unsupported propositions, wrong version applications and empty or evasive answers as separate failure classes.

- Require the post check to inspect the propositions in the prose itself, because a check that reads only citations, headings or format can pass fabricated text that carries a correct looking citation.

- Add control cases where a correct citation sits beside an unsupported prose claim, where the answer is empty, and where current rules are applied to an event from an earlier period, and confirm the gate fails each one.

- Require a generation contract that answers only from the retrieved content, supports each material proposition from that content, and refuses in a controlled way when the content is missing, insufficient or from the wrong version.

- Report the unsupported proposition count beside its threshold for every run, and label grader disagreements and unadjudicated cases instead of folding them into a single pass number.

- Keep the sealed evaluation set closed while the development generation gate fails, and repair generation and its post check before any sealed run spends the held out evidence.

## Run blind grading so the passes stay independent

- Write the independence arrangement into the pre-registered protocol before generation starts, naming who grades each pass, what each grader may see, and when scores are unsealed.

- Freeze the rubric, the answer set and the grading inputs by hash before the first pass, and give every grader the same frozen inputs with no run labels, expected verdicts or prior scores.

- Run each blind pass in a separate session or context that cannot read another pass, its scores or the coordinator discussion of them.

- Seal each pass score file by hash as soon as it finishes, and open the seals only after every pass is sealed.

- Keep the coordinator from relaying findings, disagreement counts or borderline cases from one pass into a later pass, because a shared coordinator who has seen the first scores breaks independence even when the graders differ.

- Treat two passes run sequentially under one coordinator who could see the first result as one correlated grading, not as two independent passes, and label the disagreement rate with that limit in the gate report.

- Rerun the grading under the registered arrangement before you use low disagreement as gate evidence, and keep the sealed evaluation set closed while the independence defect is unresolved.

## Feed the measured deficit back to the repair

- Give each repair attempt the exact rejection reason from the previous attempt, including the criterion, the place and the measured deficit.

- Tell a repair attempt how far the output sits from the floor or ceiling, such as words still missing in a named section, so the attempt can aim at the deficit instead of guessing.

- Put a deterministic fix before a model rewrite for every failure a script can settle, such as splitting a sentence at a clause boundary or replacing a fixed pattern.

- Check what the acceptance check compares before you blame the repair, and narrow the comparison to the tokens the criterion actually protects.

- Stop the loop when the same criterion fails after a repair attempt that received the full deficit, and report the criterion, the deficit and the attempts made.

## Diagnose a batch gate that fails every remaining item

- Stop advising blind retries when every remaining batch item fails the same completeness gate, and treat the pattern as a mechanism to measure rather than bad luck to rerun.

- Record the exact failing set with its failure class counts before you change anything, such as tail loss versus paragraph block collapse, and keep that set as the remeasurement target.

- Log each segment with input size, output size, output to input ratio, paragraph block count in and out, tail anchor presence, prompt overhead and the client bundle or version that actually ran.

- Persist every rejected candidate, or a bounded local copy with its hash and head and tail extracts, before the gate verdict discards it, because a failure class count without the candidate cannot separate real content loss from false rejection.

- Record provenance on every lot before you attribute a result, including the engine and model that actually ran, the run identifier, the infrastructure state during the run and whether the lot had already failed under another engine.

- Never infer the engine from the plan, the selected setting or the intended arm, and correct the attribution openly when provenance shows a different engine ran or the failures predate the run.

- Keep guest or third party candidates on their own device when diagnostics would otherwise move their content to a server, and record that boundary beside the diagnostic design.

- Separate output cap truncation from model compression with those numbers, because output far below the cap with a low ratio points at compression or prompt burden rather than a token ceiling.

- Check whether a continuation or tail repair step actually triggered on the failing segments, and record why it did not rescue the output when it stayed silent.

- Test the gate itself for false rejection on the tail anchor and block count before you blame the model, using a known complete output and a known truncated output as controls.

- Fix the measured cause with smaller segments sized by expected output, a leaner prompt that carries only the reference material the segment needs, or recursive completeness checks down to a stated floor.

- Never loosen a completeness gate to pass output that really lost content, and keep the original threshold while you repair the generation path.

- Remeasure on the exact failing set, or on a faithful copy of it, and label a synthetic pass as provisional until the real failing items pass.

## Probe live on fresh output before you declare a pass

- Generate fresh output in the real runtime after code verification passes, because fixtures from earlier failures prove the old cases and say nothing about new forms.

- Run the live probe through the production data path from end to end rather than a fixture that injects gate inputs directly, and confirm the arrival counts in the probe log match the inputs the probe created.

- Compare the live result criterion by criterion against the gate verdicts, and treat any live failure the gate passed as a gate defect until you prove otherwise.

- State the deciding metric, its threshold and the conditions the live probe exercised in the pass report, and name any condition combination the probe did not exercise.

- Add every new live failure form to the regression corpus and the control cases before the next fix round starts.

- Declare the round passed only when the live probe passes the same criteria the gate claims to cover, and name any criterion the live probe did not exercise.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with skill hệ thống tương ứng (Custom Connectors and MCPs), or build a custom connector.

## Alternatives for better results

- Run a second independent gate implementation over the same output when the verdict decides a release, and investigate every disagreement between the two gates.

- Shrink the fix round to one criterion at a time when several criteria fail together, so each repair attempt carries one clear deficit.

- Ask the user to rule on a criterion that live output keeps failing in new forms, since the criterion wording itself may need to change.
