# Check inclusive thresholds in translation

## Identify every threshold in the source

- Search the source for every threshold marker before you translate or check a translation, and list each one with its number and its position.

- Include Chinese markers such as 以上 and 以下 and 以内 and 以外, and symbols such as >= and <= and > and <, and words for at least and at most and up to and over in any source language.

- Count the markers you found, and keep the count so you can compare it with the count of threshold renderings in the translation.

## Verify inclusivity against the source

- Treat a Chinese 以上 or 以下 threshold as inclusive of the stated number unless the surrounding source text proves a different reading, and render it with an inclusive form in the target language.

- Treat a Chinese 以内 threshold as inclusive of the stated number, and treat a Chinese 以外 threshold as exclusive of the stated number.

- Treat >= and <= as inclusive and > and < as exclusive, and keep the comparison in the translation matching the source symbol.

- Check each threshold in its own sentence against the source, and never change a whole set of thresholds with one global replacement.

- Keep the source marker beside the translation when the inclusivity is genuinely uncertain, and explain the uncertainty in a short note.

- Read the translated sentence as the intended reader would, and confirm that a reader at exactly the threshold value falls on the correct side of the rule.

## Check numeric relations with the threshold

- Check the number and the unit and the comparison direction together for every threshold, since a correct number with a reversed direction still changes the meaning.

- Check relative changes such as an increase by one half against the source numbers, and confirm that the translated numbers still give the same result as the source numbers.

- Check age and time and dose limits the same way, since a dropped tier or a shifted boundary changes eligibility or safety even when the other numbers are correct.


## Alternatives for better results

- Ask the user to confirm a single disputed threshold when the source gives no way to settle whether the boundary is inclusive.

- Run a second pass that searches only for threshold renderings in the translation when the first pass mixed thresholds with other meaning checks.
