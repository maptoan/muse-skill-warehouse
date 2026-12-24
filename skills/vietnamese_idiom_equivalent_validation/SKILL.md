# Validate Vietnamese idiom equivalents

## Define the distinction

- Treat a Sino-Vietnamese reading and a Vietnamese idiom as different things even when they look identical.

- Treat a reading as the pronunciation of the source characters in Vietnamese, and treat an idiom as a phrase with evidence of use as a Vietnamese idiom.

- Blank the equivalent field when no true Vietnamese idiom exists, and never invent one to fill the field.

- Do not move a rejected reading into a separate column unless the user asks for one, and keep the meaning field unchanged when you blank an equivalent.

## Test each candidate equivalent

- Check whether the syllable count matches the source character count and whether every syllable is a confirmed reading of the corresponding character.

- Treat a candidate that passes both checks as suspect, and require independent evidence of idiom use before you keep it.

- Accept a candidate that is also a reading only when you find idiom use that does not depend on the reading itself, such as use in a Vietnamese idiom dictionary or in natural Vietnamese text with idiomatic meaning.

- Reject a candidate such as toi ac chieu chuong when it is only the reading of the source idiom and has no such idiom use.

- Keep a candidate such as tam dau y hop when idiom use is established, even though its syllables also match the source readings.

## Verify readings against an external table

- Check readings against an external reading table such as the Unicode kVietnamese data instead of relying only on frequencies inside the dataset being built.

- Fix misidentified pairs by hand when the table shows a second reading or a different reading, and record each fix.

- Keep rare character readings pending manual review when the table cannot confirm or refute them, and say so in the batch report instead of silently keeping or deleting them.

## Verify a batch before merging

- Check every filled equivalent in the batch before merging, and never leave equivalent validation until the full dataset is merged.

- Report the filled count, the kept count, the blanked count, and the count kept pending manual review for each batch.

- Keep a pre-filter backup before any bulk blanking, and recheck the meaning column and the other columns for drift after the filter runs.

- Hold the batch when the report shows a large blanked share, and explain the pattern instead of presenting the high filled count as progress.


## Alternatives for better results

- Ask the user for a ruling on a borderline literary phrase before blanking it, when the phrase may be both a reading and a genuine idiom.

- Run a manual sweep over residual rare character readings after the main filter, since an automated table check leaves that residue behind.
