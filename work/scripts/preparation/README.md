# Visible facts for the 260 requested slots

**S3 preparation only.** The task is to build the six-category structure and measure where a writer could look for supporting facts. This cannot allocate or authorize a single item. The [approved goal](../../../plan/GOAL.md), [checkpoint](../../../checkpoints/02-questions-and-scoring.md), [role restrictions](../../../plan/proof-checks.md) and [earlier capacity result](../../../checkpoints/02-source-capacity.md#follow-up-result) control. Do not repeat any completed test. Only fixed aggregate counts may leave the private check. No outside provider or remote agent may see rows, prompts, answer keys, question files or tracebacks.

## Independent text readers

Two separately written offline Python readers implement `extract(rows)`. Input is an ordered list of dictionaries with exactly `source` and `text`, both strings. Output in the same order is a list of dictionaries with exactly seven fields as below. Run within separate constrained local processes. Use only the standard library, with no file, environment, logging, process launch, dynamic module loads, random, model or network access. Unknown or ambiguous fields take the explicit empty value. No inference about supplier identity.

Treat fields as whole lines separated by Python splitlines, case-sensitive labels before the first colon, no leading whitespace before labels. Strip surrounding whitespace from values. A missing, repeated or empty field gives no value. Do not scan the contents of unrelated fields as labels. Require Unicode strings, reject malformed input shapes and unrecognized sources. Do not print or retain any content.

1. **party** is the normalized name from Supplier in contracts_register and payments, Company in payment_reports, Name in company_register, Organisation in slavery_register, Firm in ownership, or Awarded to in contracts_finder and find_a_tender. For awards use only the prefix before the first comma or literal ". Award" if earlier. Repeated awards yield an empty name. Exclude bracketed placeholders (either square bracket anywhere in the extracted name). Normalize with Unicode NFC then casefold, replace & with a space, and, a space. Join the Unicode alphanumeric runs (not underscores) with single spaces and expand any standalone ltd to limited. Keep legal forms and the article. Require at least one letter anywhere. Empty value is the empty string.
2. **start** is the normalized value of Contract on contracts_register or Title on either notice source. Use the same normalization including bracket rejection. Otherwise empty string.
3. **prose** is true only for a notice with at least eight runs of Unicode letters in its single Description line. Split runs on all nonletters, including digits. Count using str.isalpha. This says nothing about the content or factual accuracy of the passage.
4. **quantity** is true only when prose is true and the Description matches the following literal regular expression under Python re.IGNORECASE, without any other transformation of the stripped value. This is a coverage signal, never a proof.

```
(?<![\w.])\d+(?:[.,]\d+)?[ \t-]+(?:years?|months?|weeks?|days?|hours?|units?|homes?|dwellings?|beds?|places?|sites?|lots?|properties|schools?|vehicles?)\b
```

5. **year** is the first year as an integer for payments whose first line ends with the exact case-sensitive suffix "financial year " then four ASCII digits, one of - / or _, and two ASCII digits identifying the following year modulo 100. Strip trailing whitespace first. Otherwise null.
6. **pence** is a signed integer for payments with a single Total paid value matching the following whole pattern, irrespective of year. Use integer arithmetic. Otherwise null.

```
GBP (-?[0-9]+)\.([0-9]{2}) on [0-9]+ lines, [0-9]+ invoice numbers
```

7. **formed** is an ISO date string for company_register with a single Formed on value exactly YYYY-MM-DD or D/M/YYYY with one or two digits each for day and month. Require ASCII digits and a real calendar date in years 1 through 9999. Otherwise empty string.

These strings and numbers are internal comparisons only. The text readers never receive the restricted supplier keys, source IDs, input split, other reader's work or design notes. The trusted local program compares all outputs before using the indicators and discards the text. No fallback if a reader disagrees.
