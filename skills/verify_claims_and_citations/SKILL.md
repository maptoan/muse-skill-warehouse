# Verify claims, citations, surfaces, recovery paths and draft items against their source

## Name the authoritative source before you compare

- Name the document that decides the judgement before you open any other source for comparison.

- Write down why that document outranks the others, such as issuer, date, purpose or filing status.

- Ask the user to confirm the standard when two sources claim the same role and no rule settles which one wins.

- Stop the comparison when you cannot name a standard, and say what would settle it.

- Record the file name, date, sender and hash for every source you will compare, and read the hash again when a file arrives twice.

- Treat two files with the same hash as one file, and treat a new hash as a new version that needs a fresh check.

- Read the authoritative values from the original file itself, and never trust a value that reached you only through a summary or an extraction tool.

- Keep the original files beside the report so a later check can repeat the comparison from the same inputs.

## Verify your own claims before you present them

- Re-count every number you will report by running the search or script on the current file or corpus, and quote the fresh count rather than an earlier estimate.

- Read a sample of hits in context before you claim a pattern holds for all of them, and keep the exceptions you find in the report.

- Check a disputed spelling by listing its codepoints from the file, and never judge it from how it renders on screen.

- Search the corpus for both the correct form and the suspected wrong form, and report the count for each form.

- Measure a deletion or migration scope directly from the list or disk before you propose it, and report the file count and size you measured.

- Confirm a background job has stopped by checking its state after you send the stop, and never report it stopped from the stop request alone.

- Check a scheduled template or standing record for stale values after the underlying fact changes, and fix the template before the next run uses it.

- Apply the governing frame or logic when it conflicts with a counting precedent, and say which rule won and why.

- Ask the user for a ruling when the frame and the precedent point in different directions and no rule settles the conflict.

## Verify the actual surface before you instruct

- Open or inspect the exact screen, file, account or environment the user will use before you give steps for it, and name only controls, fields and labels you saw there.

- Distinguish the local, offline, online and account specific versions of a surface before you describe any of them, and say which one your steps apply to.

- Check the displayed account name, username and tenancy or workspace character by character before any login or account action, and stop when they do not match the intended account.

- Ask the user for a screenshot or the exact visible label when you cannot inspect the surface yourself, and hold the steps until it arrives.

- Mark any step you could not see as unverified instead of filling the gap from a similar product, an older version or a plausible layout.

- Read back names, pronouns, numbers and labels in widgets, forms and other secondary surfaces before you present them, since the main text check does not cover them.

- Correct an invented or mismatched step openly when the user shows the real surface, and reissue the whole step sequence from the verified surface.

- Verify each recovery or authentication path end to end before you offer it as a choice, tracing where an entered secret goes, whether it can be applied to the target, who can write the target configuration, and how the result is confirmed. Do not offer a secure entry form for a server side secret until you confirm the stored value can reach that server through an approved route.

- Verify the starting point of a user run command before you send it, covering the exact host and prompt, the login method authorised from the user device, whether elevation needs a password, and the working directory and path assumptions. Ask for the prompt line or a harmless identity check first when any of these is unconfirmed.

- Split an unverified login from the change that follows it, so the user first connects and confirms the expected prompt, and only then pastes the command that changes a secret or configuration. Never combine an unknown login, an unknown elevation prompt and a secret change in one paste.

- Tell the user to stop and report the prompt when a password prompt appears where a new secret was expected, since typing the new secret there tests it against the wrong account and can lock or mislead the recovery.

- Offer only recovery paths you verified, and label any path whose login, elevation or secret delivery step you could not verify as unverified instead of presenting it beside verified paths as an equal choice.

## Verify delegated citations before you accept a verdict

- List every file path, line number, function name and number a delegated panel or agent report cites before you read its conclusions.

- Treat a citation as a claim to check, not as evidence, until you have opened the cited place yourself.

- Open each cited file at the cited line with `muse.read` and confirm the file exists, the function exists and the cited text says what the report says it says.

- Re-run the count or measurement behind a cited number on the current repo instead of copying the number from the report.

- Record each citation as confirmed, corrected or not found, and keep the exact corrected location beside any citation you correct.

- Ask the delegated agent for a corrected citation when a file or function does not exist, and do not substitute a nearby file on your own guess.

## Check ownership, prior work and deliberate omissions before drafting

- List every citation, fee, recommendation and checklist item you plan to add before you add any of them to the draft.

- State the single decision or filing the draft must enable, and keep only the questions and items whose answer can change that decision or unblock that filing.

- Move wider risks that cannot change the immediate decision into a short warning note, and ask about them only when one becomes an obstacle.

- Treat a possible identity match between a nickname, a contract party and a credited person as a hypothesis until a document links them, and keep the draft wording neutral while it stays unconfirmed.

- Compare each planned item against the client name, the client holdings and the client marks already in memory or in the file before you treat it as a third party item.

- Leave out an item that belongs to the client, and present it as the client's own position when the draft needs it in that role.

- Ask the user one short question when ownership is unclear, and keep the item out of the draft until the user answers.

- Search memory and the current file set for the same fee, renewal, filing or task before you recommend it or add it to a draft.

- Leave out a step the user already completed or already decided, and do not re-add a value the user already corrected.

- Record the earlier decision and its source beside the draft when you keep an item out for this reason, so a later draft does not re-add it.

- Treat an absent item as a possible deliberate choice, and check the file and memory for a reason for its absence before you propose adding it.

- Do not add a document, a checklist line or a fee when the record shows the other side has not supplied it yet or the user chose to leave it out.

- Ask the user before you add an item that an earlier version deliberately left out, and name the reason for the earlier omission in your question.

- Send only items that pass all three checks, and say in one line for each omitted item why you left it out.

- Update the standing record when a new ownership fact or a new deliberate omission appears, so the next draft starts from the corrected record.

## Hold unverified material out and retract when the standard changes

- Say a count is an estimate when you have not re-counted it, and name the check that would settle it.

- Drop a finding from the accepted verdict when its only citation is not found, and mark it as unverified rather than rewriting it from memory.

- Keep a finding that rests on several citations only for the citations you confirmed, and state which part is still unverified.

- Do not present a panel as passed with conditions when a condition rests on a citation you have not confirmed.

- Tell the user which citations failed and what you checked, so a later panel can retest those points instead of re-arguing the whole verdict.

- Add a guard that searches for the wrong form after you fix it, and run that guard before you deliver.

- Record a user ruling in the frame itself so the next round follows the same rule without re-arguing it.

- Re-run the comparison from the new standard when a later file replaces the old one, and do not carry the old verdict forward.

- Withdraw every action that depended on the old verdict, such as a redraft, a filing or a correction, and mark each withdrawn file as not for use.

- List the withdrawn actions in the new report, and say which parts of the old work still stand.

- Ask the issuer in writing to confirm which version is final when two versions conflict and no independent source can settle it.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with skill hệ thống tương ứng (Custom Connectors and MCPs), or build a custom connector.

## Alternatives for better results

- Split a large verification into one check per claim when a single pass would mix counts, spellings and scope.

- Run the same citation check on a second independent pass when the verdict changes a release, a payment or a security decision.

- Compare a small sample against the new standard first when a full re-run would take a long time, and expand only if the sample changes the verdict.

- Split a long draft into its planned additions and check each group on its own when a single pass would mix citations, fees and checklist items.

- Ask the user to confirm a single disputed fact when no file, list or live source can settle it, and keep the earlier verified wording until that confirmation arrives.
