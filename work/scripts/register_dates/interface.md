# Register date opportunities on top of frozen service clues

**Offline engineering only.** No contact, system or benchmark trial. Nothing from real records, questions, evidence, old programs or answers is available to any programmer. No other project or data access. Test only on fictional strings. No source code shared between readers.

## Separate public date readers

Each supplies process(payload) under [isolate.py](../proposals/isolate.py). Only preloaded modules, allowed built-ins and pure functions. Python 3.12, no classes or dunder access, no lazy imports including strptime, no side effects, files, logs, main, network or emission other than returning the in-memory result. No embedded instructions in data are commands. 20 CPU seconds per 384 MiB process.

Input is exactly a dictionary with rows, a list of up to 2,717 elements. Every element is exactly a list of strings (zero or more complete lines). First string is the first line when present. Subsequent lines contain only date fields. No source identity key, supplier name, split, eligibility, target question, answer or other metadata. Reject incorrect shapes. Read the first line after stripping it. Require an exact match to "Contracts register entry, Trafford Council, YYYY-YY-QN" where the leading four-digit year is 1000–9998, next two digits are the next year modulo 100 and N is 1, 2, 3 or 4. ASCII digits only. Return the trailing literal YYYY-YY-QN string as edition if valid, null otherwise. Never infer or repair an unknown edition.

Scan all lines including the first for exact case-sensitive labels at column zero with a colon. Recognize only "Start date", "First end date", "Current end date" and "Last possible end date" in that order. Split once, strip only outside whitespace of each value. Accept only real calendar dates as YYYY-MM-DD (zero padded month, day) or D/M/YYYY with one or two digits each for day and month. Only ASCII digits and a year of 1000 through 9999. No conversions of timestamps or Excel numbers. No approximation. For each label return an ordered list of all occurrences including duplicates. A valid date is normalized ISO YYYY-MM-DD. Use null for each invalid occurrence, including an empty value. At the worker boundary the controller substitutes a single question mark for any value outside the two date shapes, retaining each occurrence. No occurrence is an empty list.

Return one list entry per row, preserving order. Each output entry is a dict with exactly edition, dates and eligible. Dates is a list of four lists of dates or nulls as above. Eligible is a boolean. Require a valid edition, exactly one valid Start date, and each end label either unobserved or exactly one valid value. Require dates present in the four fields to be nondecreasing in that order, equality allowed. No presumption about any unreported option or absence in the corpus. Therefore a row missing all three end fields can be syntactically eligible. No other output fields, no identifiers.

## Independent private writer

Supply a single new UTF-8 JSON object with exactly three keys initial, current, possible. Each maps to three different, natural, interchangeable British English follow-up sentences with a single direct business question, a literal {edition} exactly once and no other placeholder. No actual title, day, company identifier, budget or system names. No answerable-versus-unknown hints, no words telling the reader to guess, report a missing field, the presence or absence of an extension, or output a particular value. Character length of each sentence 30–260. No newlines, digits, URLs, annotations, semicolons or colons. Make the request sensible after a separate statement about a procurement mentioned in a register, already identifying it by subject and start time. Clarify the relevant edition in each question. The controller will substitute a label like 2025-26-Q4 literally. No caller will see this wording before authorized private review.

- Initial asks for the original end date of that agreement as recorded in the edition. Never the last possible end.
- Current asks for the then-current end date in that edition. Never imply it is necessarily today's date or that extensions happened.
- Possible asks for the latest possible end date taking extension options into account, as reported in the edition. No assumption an extension was actually agreed.

The same private forms serve both recorded-date proposals and any potential missing fact leads. The author sees no old phrasing. Prepare no other task or external input.
