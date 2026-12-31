"""Independent, offline S2 cross-check. No detector imports, I/O or logging.

verify() accepts two in-memory dictionaries of parsed JSONL row lists and a
parsed 'masks' list, plus private edits using original Unicode code point
offsets. It returns only fixed aggregate counters. Counts describe screening
signals, not decisions. Even one unaccounted signal requires reconciliation.
Tokenization, pinned input bytes and private rerun digests are external checks.
"""
import collections
import html
import re
import unicodedata

MAIN = "records.jsonl"
UPDATE = "update_records.jsonl"
KEYS = "keys/record_keys.jsonl"
FIRMS = "keys/companies.jsonl"
NEAR = "keys/near_copies.jsonl"
SOURCES = ("contracts_register", "contracts_finder", "find_a_tender", "payments",
           "company_register", "slavery_register", "ownership", "payment_reports")
SETS = ("practice", "main only", "update")
LINKAGE = ("linked", "partial", "unlinked", "no_supplier")
FIELDS = {"id", "source", "set", "period", "text", "tokens", "cleaned"}
EDIT_FIELDS = {"id", "start", "end", "before", "after", "reason"}

# The historical expression serves only to reconcile the old inventory.
HIST = re.compile(r"(?<![\d./-])(?:\+44(?:\s*\(0\))?|0)(?:[\s()-]*\d){9,10}(?![\d/-])")
PHONE = re.compile(r"(?<!\d)(?:(?:\+|00)\s*[1-9](?:[ .()/-]*\d){7,14}|"
                   r"\(?0[ .()/-]*[1-9](?:[ .()/-]*\d){8,9})(?!\d)")
DATE = re.compile(r"(?<!\d)(?:\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|"
                  r"\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4})(?!\d)")
MONEY = re.compile(r"(?i)(?:[£€$]|\b(?:GBP|EUR|USD)\b)\s*[-+]?\s*\d[\d,.]*|"
                   r"(?<![\w.])[-+]?\d+(?:,\d{3})*(?:\.\d+%?|%)(?!\d)")
MAIL = re.compile(r"(?i)@|\b[\w.+'-]+\s*(?:\[at\]|\(at\)| at )\s*"
                  r"[\w-]+(?:\s*(?:\.|\[dot\]|\(dot\)| dot )\s*[a-z]{2,})+")
POST = re.compile(r"(?i)\b(?:GIR\s*0AA|[A-Z]{1,2}\d[\dA-Z]?\s*\d[A-Z]{2})\b")
STREET = re.compile(r"(?i)\b(?:flat|apartment|unit)\s*[\dA-Z]+\b|"
                    r"\b\d+[A-Z]?\s+(?:[\w'’-]+\s+){1,4}(?:road|street|close|"
                    r"lane|way|drive|avenue|terrace|crescent|gardens|rd|st)\b")
IDENTIFIER = re.compile(r"(?i)\b(?:[A-Z]{2}\s*\d{2}\s*\d{2}\s*\d{2}\s*[A-D]|"
                        r"(?:NHS|NI|national insurance|passport|bank account|sort code|"
                        r"company (?:registration )?(?:no\.?|number)|DOB|date of birth)"
                        r"(?:\s+(?:no\.?|number))?\s*[:#-]?\s*[A-Z]{0,2}\d[\d ./-]{4,})\b")
CONTACT = re.compile(r"(?i)\b(?:for the attention of|attn|fao|c/o|care of|"
                     r"contact(?: person| name)?|please ask for|signed by|"
                     r"telephone|mobile|phone|tel|fax|e-?mail|call)\b[\s:.,=-]*")
TITLE = re.compile(r"(?i)\b(?:mr|mrs|miss|ms|mx|dr|prof(?:essor)?|sir|dame)\.?\s+"
                   r"[^\W\d_]{2,}")
INITIAL = re.compile(r"(?<![\w.])(?:[^\W\d_]\.\s*){1,3}[^\W\d_]{3,}|"
                     r"(?<!\w)[A-Z](?:\s+[A-Z])?\s+[A-Z][^\W\d_]{2,}\b")
PLACEHOLDER = re.compile(r"\[(?:phone|personal contact|private address|supplier(?: [A-Za-z0-9]+)?)\]")
OLD_MASK = re.compile(r"\[(?:phone|email|number|personal contact|private address|supplier(?: [\w-]+)?)\]", re.I)
CODE = re.compile(r"\[supplier(?: ([a-z0-9]+))?\]", re.I)
ORG = re.compile(r"(?i)\b(?:council|nhs|university|college|school|academy|borough|"
                 r"association|foundation|society|charity|community|housing|trust|"
                 r"services?|solutions|health|fostering|care|engineering|construction|"
                 r"consultancy|management|partnership|group|centre|hospital|authority|"
                 r"bank|transport|systems?|technology|technologies|company|counselling)\b")
LEGAL = re.compile(r"(?i)\b(?:limited|ltd|plc|llp|cic|inc|llc|co|lp)\.?\s*$")
SUPPLIER = {"supplier", "awarded to", "name", "firm", "company", "organisation"}
EXTRA = {"earlier name", "ultimate parent company", "parent organisation", "buyer", "also written"}
FACT = re.compile(r"(?i)^(?:reference|contract id|published|filed|formed on|type|status|"
                  r"contract period|(?:.* )?date|(?:.* )?value(?: .*|)|total paid|"
                  r"by month|main categories|paying units|stage|procedure|category|"
                  r"department|supplier size|agreement type|accounts type|route to market|"
                  r"contract signed .*|.*(?:percent|days|proportion|ratio).*)$")
AWARD_TAIL = re.compile(r"\. Award date\b|\s+\(lots\b", re.I)
TRADING = re.compile(r"(?i)\s+(?:t/?a|trading as|doing business as)\s+")
TOKEN = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", re.UNICODE)
NUMBER = re.compile(r"(?<!\w)(?:[A-Z]{2}\d{6}|\d{5,8})(?!\w)", re.I)


def _plain(value):
    value = unicodedata.normalize("NFKC", html.unescape(value))
    return "".join(c for c in value if unicodedata.category(c) != "Cf").translate(
        str.maketrans("‐‑‒–—−", "------"))


def _key(value):
    return "".join(x for x in _plain(value).casefold().replace("&", "and") if x.isalnum())


def _business_key(value):
    return _key(LEGAL.sub("", re.sub(r"(?i)^the\s+", "", value)))


def _overlaps(span, spans):
    a, b = span
    return any(a < y and x < b for x, y in spans)


def _link(row):
    if not row["suppliers_named"]:
        return "no_supplier"
    if not row["company_numbers"]:
        return "unlinked"
    return "linked" if row["all_linked"] else "partial"


def _line_parts(text):
    for line in text.splitlines():
        label, sep, body = line.partition(":")
        if not sep or len(label) > 100 or not re.fullmatch(r"[\w ()'’%./&-]+", label):
            yield "", line
        else:
            yield label.strip().casefold(), body.strip()


def _person(value):
    """A possible bare personal name. A legal suffix alone is not proof."""
    value = LEGAL.sub("", OLD_MASK.sub("", value)).strip(" ,.-")
    if not value or ORG.search(value) or re.search(r"\d|[&+/]", value):
        return False
    words = TOKEN.findall(value)
    return 2 <= len(words) <= 5


def _prefixes(body):
    bare = AWARD_TAIL.split(body, maxsplit=1)[0].strip()
    return [bare[:m.start()].strip() for m in re.finditer(",", bare)] + [bare]


def _labels(field, body, known):
    """Retain comma-containing award names and inspect trailing prose separately."""
    if field == "also written":
        return [x.strip() for x in re.split(r"[;|]", body) if x.strip()]
    if field == "earlier name":
        return [re.split(r"\s+\(until ", body, maxsplit=1)[0]]
    if field != "awarded to":
        return [body]
    parts = _prefixes(body)
    supported = [x for x in parts if _key(x) in known]
    if supported:
        return [supported[-1]]
    if len(parts) >= 2:
        following = parts[1][len(parts[0]) + 1:].strip()
        if LEGAL.fullmatch(following) or (len(TOKEN.findall(parts[0])) == 1
                                          and _person(parts[1])):
            return [parts[1]]
    return parts[:1]


def _exact_notice(row, key):
    if row["source"] != "find_a_tender":
        return ""
    first = row["text"].partition("\n")[0]
    match = re.fullmatch(r"Public notice, Find a Tender (\d{6}-\d{4})", first)
    if not match:
        return ""
    number = match[1]
    if (key["draft_id"] == "fts-" + number and key["source_url"] ==
            "https://www.find-tender.service.gov.uk/Notice/" + number):
        return number
    return ""


def _numbers(row, key, out):
    text = row["text"]
    notice = _exact_notice(row, key)
    dates = [m.span() for m in DATE.finditer(text)]
    amounts = [m.span() for m in MONEY.finditer(text)]
    matched = False
    for m in HIST.finditer(text):
        out["historical_matches"] += 1
        if notice and m[0] == notice and m.end() == len(text.partition("\n")[0]):
            out["exact_notice_matches"] += 1
        else:
            matched = True
            out["historical_other_matches"] += 1
            out["historical_date_overlaps"] += _overlaps(m.span(), dates)
            out["historical_amount_overlaps"] += _overlaps(m.span(), amounts)
    out["historical_other_rows"] += matched
    # A second pass deliberately has different lexical rules. Do not erase
    # every occurrence of the heading number elsewhere in the same record.
    for index, line in enumerate(_plain(text).splitlines()):
        if index == 0 and notice:
            continue
        ds = [m.span() for m in DATE.finditer(line)]
        amounts = [m.span() for m in MONEY.finditer(line)]
        for m in PHONE.finditer(line):
            if _overlaps(m.span(), ds):
                out["possible_phone_date_overlap"] += 1
            elif _overlaps(m.span(), amounts):
                out["possible_phone_amount_overlap"] += 1
            else:
                out["possible_phone"] += 1


def _exposure(row, key, out, known, numbers, masks, inventory):
    text = row["text"]
    _numbers(row, key, out)
    normalized = _plain(text)
    out["email"] += len(MAIL.findall(normalized))
    out["personal_identifier"] += len(IDENTIFIER.findall(normalized))
    out["trusted_number_in_text"] += sum(m[0].upper().zfill(8) in numbers
                                          for m in NUMBER.finditer(normalized))
    for rx in masks:
        out["previous_mask_target"] += len(rx.findall(normalized))
    link = _link(key)
    split = row["set"]
    labels = []
    for field, body in _line_parts(normalized):
        out["lines"] += 1
        if not body:
            continue
        # Screen all text, including free prose, rather than relying on the
        # grammar of supplier lines to delimit possible personal information.
        prose = OLD_MASK.sub(" ", body)
        if CONTACT.fullmatch(field):
            out["explicit_contact_fields"] += 1
            out["personal_contact_fields"] += int(
                not body.startswith("[") and _key(body) not in known and _person(body))
        out["honorific"] += len(TITLE.findall(prose))
        out["initials"] += len(INITIAL.findall(prose))
        out["contact_context"] += len(CONTACT.findall(prose))
        out["personal_contact_context"] += sum(
            _person(" ".join(m.string[m.end():].split()[:2]))
            for m in CONTACT.finditer(body)
            if not body[m.end():].startswith("["))
        address = bool(POST.search(prose) or STREET.search(prose))
        out["address_rows_by_line"] += address
        if address:
            if field == "registered address":
                out["registered_address"] += 1
            elif field == "awarded to":
                out["award_address"] += 1
            else:
                out["free_address"] += 1
        if field not in SUPPLIER | EXTRA:
            continue
        if field == "awarded to":
            out["awards"] += 1
            prefixes = _prefixes(body)
            out["comma_awards"] += len(prefixes) > 2
            out["ambiguous_award_prefix"] += int(
                len(prefixes) > 1 and not any(_key(x) in known for x in prefixes)
                and not (LEGAL.search(prefixes[0]) or ORG.search(prefixes[0]))
                and not CODE.fullmatch(prefixes[0]))
            out["multiple_supported_prefixes"] += sum(_key(x) in known for x in prefixes) > 1
        if field in SUPPLIER:
            # Count historical first-comma spellings solely for reconciliation.
            first = _prefixes(body)[0] if field == "awarded to" else body
            inventory["spellings"][link].add(first.strip())
        for label in _labels(field, body, known):
            out["labels"] += 1
            out["alternate_labels"] += field == "also written"
            if field in SUPPLIER or field == "also written":
                labels.append(label)
            for part in TRADING.split(label):
                firm_set = known.get(_key(part), set())
                if len(firm_set) > 1:
                    out["ambiguous_official_alias"] += 1
                if not firm_set and _person(part):
                    out["possible_person_label"] += 1
                    out["possible_person_alternate"] += field == "also written"
                if firm_set and not set(key["company_numbers"]).isdisjoint(firm_set):
                    out["confirmed_label"] += 1
                elif field in SUPPLIER and firm_set and key["all_linked"]:
                    out["unexpected_supplier_number"] += 1
    for label in labels:
        k = _business_key(label)
        if k:
            inventory["aliases"][split][k].add(row["id"])
    out["rows_with_labels"] += bool(labels)
    out["missing_supplier_labels"] += key["suppliers_named"] > 0 and not labels
    out["multi_award_rows"] += sum(1 for line in text.splitlines()
                                    if line.startswith("Awarded to: ")) > 1
    return labels


def _companies(rows, keys, companies, near, out):
    """Rebuild the inverse trusted links from rows, not from the company file."""
    expected = collections.defaultdict(lambda: collections.defaultdict(list))
    updates, main = set(), set()
    key_ids = [k["id"] for k in keys]
    row_ids = [r["id"] for r in rows]
    out["key_order_errors"] = int(key_ids != row_ids)
    out["duplicate_key_ids"] = len(keys) - len(set(key_ids))
    out["duplicate_draft_ids"] = len(keys) - len({k["draft_id"] for k in keys})
    keymap = {k["id"]: k for k in keys}
    for row in rows:
        k = keymap[row["id"]]
        nums = set(k["company_numbers"])
        (updates if row["set"] == "update" else main).update(nums)
        out["key_property_errors"] += int(
            type(k["suppliers_named"]) is not int or k["suppliers_named"] < 0
            or k["company_numbers"] != sorted(nums)
            or not set(k["linked_by_same_name"]).issubset(nums)
            or not nums.isdisjoint(d["number"] for d in k["doubtful"])
            or k["all_linked"] is not (0 < k["suppliers_named"] <= len(nums)))
        for n in nums:
            expected[n][row["source"]].append(row["id"])
    out["trusted_cross_update"] = len(updates & main)
    listed = {c["company_number"] for c in companies}
    out["duplicate_firm_keys"] = len(companies) - len(listed)
    out["firm_key_difference"] = len(listed ^ set(expected))
    known = collections.defaultdict(set)
    for firm in companies:
        n = firm["company_number"]
        sources = {s: sorted(ids) for s, ids in expected[n].items()}
        out["inverse_link_errors"] += int(
            firm["records"] != sources or firm["sources"] != len(sources)
            or firm["in_update_set"] is not (n in updates)
            or not set(firm["names"]).issubset(sources))
        # A number attached to a notice is not evidence that every winner
        # on the notice is that firm. Require a register or cross-source name.
        aliases = collections.Counter(a for names in firm["names"].values()
                                      for a in {_key(x) for x in names})
        active = [firm["official_name"]] + [x["name"] for x in firm["former_names"]]
        for a in active:
            if a and _key(a):
                known[_key(a)].add(n)
        for a, count in aliases.items():
            if a and count > 1:
                known[a].add(n)
    main_ids = {r["id"] for r in rows if r["set"] != "update"}
    for group in near:
        ids = group["ids"]
        out["near_copy_errors"] += int(len(ids) < 2 or len(ids) != len(set(ids))
                                       or not set(ids).issubset(main_ids))
    return keymap, known, listed


def _audit(bundle):
    out = collections.Counter()
    inventory = {
        "aliases": {s: collections.defaultdict(set) for s in SETS},
        "spellings": {s: set() for s in LINKAGE},
        "labels": {},
        "texts": collections.defaultdict(list),
        "keys": {},
    }
    rows = bundle[MAIN] + bundle[UPDATE]
    keymap, known, numbers = _companies(rows, bundle[KEYS], bundle[FIRMS], bundle[NEAR], out)
    inventory["keys"] = keymap
    inventory["known"] = known
    inventory["numbers"] = numbers
    masks = [re.compile(r"(?<!\w)" + re.escape(_plain(x["find"])) + r"(?!\w)", re.I)
             for x in bundle["masks"] if x["find"] and x["find"] != x["put"]]
    out["rows"] = len(rows)
    out["main"] = len(bundle[MAIN])
    out["updates"] = len(bundle[UPDATE])
    out["practice"] = sum(r["set"] == "practice" for r in bundle[MAIN])
    out["count_errors"] = sum(x != y for x, y in (
        (out["main"], 2717), (out["updates"], 190), (out["practice"], 1242)))
    out["duplicate_ids"] = len(rows) - len({r["id"] for r in rows})
    out["cross_file_ids"] = len({r["id"] for r in bundle[MAIN]} &
                                {r["id"] for r in bundle[UPDATE]})
    for fn, prefix in ((MAIN, "rec"), (UPDATE, "upd")):
        for index, r in enumerate(bundle[fn], 1):
            rid = r["id"]
            out["order_errors"] += rid != f"{prefix}-{index:04d}"
            out["split_errors"] += int(r["set"] not in SETS or
                                       (fn == UPDATE) != (r["set"] == "update"))
            out["schema_errors"] += int(set(r) != FIELDS or r["source"] not in SOURCES
                                        or not r["period"] or not r["text"].strip()
                                        or type(r["tokens"]) is not int or r["tokens"] <= 0
                                        or not isinstance(r["cleaned"], list)
                                        or any(type(x) is not str for x in r["cleaned"]))
            if r["set"] not in SETS or r["source"] not in SOURCES:
                continue
            k = keymap[rid]
            for cell in (r["source"], r["set"].replace(" ", "_"), _link(k)):
                out["rows_" + cell] += 1
            inventory["labels"][rid] = _exposure(r, k, out, known, numbers, masks, inventory)
            inventory["texts"][r["text"]].append(rid)
    sp = inventory["spellings"]
    out["unlinked_spellings"] = len(sp["unlinked"])
    out["partial_extra_spellings"] = len(sp["partial"] - sp["unlinked"])
    out["unlinked_or_partial_spellings"] = len(sp["partial"] | sp["unlinked"])
    out["duplicate_text_pairs"] = sum(len(v) * (len(v) - 1) // 2
                                      for v in inventory["texts"].values())
    out["aliases_cross_update"] = len(_cross(inventory))
    out["aliases_cross_practice"] = len(set(inventory["aliases"]["practice"]) &
                                       set(inventory["aliases"]["main only"]))
    return out, inventory


def _cross(inventory):
    aliases = inventory["aliases"]
    return (set(aliases["practice"]) | set(aliases["main only"])) & set(aliases["update"])


def _protected(text):
    """Immutable facts, including exact decimal scale and all award tails."""
    facts = []
    for label, value in _line_parts(text):
        if FACT.fullmatch(label) or value.startswith("Contract signed "):
            facts.append((label, value))
        elif label == "awarded to" and (m := AWARD_TAIL.search(value)):
            facts.append(("award", value[m.start():]))
    return facts


def _valid_edit(edit):
    return (isinstance(edit, dict) and set(edit) == EDIT_FIELDS
            and all(type(edit[k]) is str and edit[k].strip()
                    for k in ("id", "before", "after", "reason"))
            and type(edit["start"]) is int and type(edit["end"]) is int)


def _replay(row, proposed, changes, old_masks, known, out):
    """Replay original-coordinate spans. No caller-provided reasons are trusted."""
    a, b = row["text"], proposed["text"]
    cursor, parts = 0, []
    masks = [m.span() for m in OLD_MASK.finditer(a)]
    for value in old_masks:
        masks.extend(m.span() for m in re.finditer(re.escape(value), a))
    dates = [m.span() for m in DATE.finditer(a)]
    money = [m.span() for m in MONEY.finditer(a)]
    for e in sorted(changes, key=lambda x: (x["start"], x["end"])):
        start, end = e["start"], e["end"]
        before, after = e["before"], e["after"]
        if not cursor <= start < end <= len(a) or a[start:end] != before:
            out["invalid_spans"] += 1
            continue
        parts.extend((a[cursor:start], after))
        cursor = end
        span = start, end
        out["non_neutral_replacements"] += not bool(PLACEHOLDER.fullmatch(after))
        out["existing_mask_edits"] += _overlaps(span, masks)
        out["date_edits"] += _overlaps(span, dates)
        out["amount_edits"] += _overlaps(span, money)
        out["cross_line_edits"] += bool(re.search(r"[\r\n]", before + after))
        out["partial_token_edits"] += int(
            (start > 0 and a[start-1].isalnum() and before[0].isalnum())
            or (end < len(a) and a[end].isalnum() and before[-1].isalnum()))
        pos = a.rfind("\n", 0, start) + 1
        line = a[pos:].partition("\n")[0]
        field, sep, _ = line.partition(":")
        out["heading_or_label_edits"] += int(pos == 0 or (sep == ":" and start <= pos + len(field)))
        out["confirmed_alias_edits"] += _key(before) in known
        out["sensitive_numeric_edits"] += bool(NUMBER.search(before))
        out["numeric_fact_review"] += int(any(c.isdigit() for c in before)
            and not (after == "[phone]" and PHONE.fullmatch(_plain(before)))
            and not (after == "[private address]" and (STREET.search(before) or POST.search(before)))
            and not (after == "[personal contact]" and MAIL.search(before)))
        if after == "[personal contact]" or CODE.fullmatch(after):
            # A continuation has no label. Keep all preceding words in view.
            prefix = a[pos:start]
            left = (prefix.partition(":")[2] if ":" in prefix else prefix).strip()
            right = a[end:].partition("\n")[0].strip()
            ambiguous = (re.match(r"^[A-Z][^\W\d_]{2,}(?:\s|$)", right)
                         or re.search(r"(?:^|\s)[A-Z][^\W\d_]{2,}$", left))
            out["name_boundary_review"] += bool(ambiguous and not MAIL.search(before))

        out["supplier_code_outside_label"] += int(
            bool(CODE.fullmatch(after)) and field.casefold() not in SUPPLIER | EXTRA)
        if after == "[phone]":
            out["unconfirmed_phone_edits"] += not bool(
                PHONE.fullmatch(_plain(before)) or HIST.fullmatch(before))
        if after == "[private address]":
            out["address_edits"] += 1
        if after == "[personal contact]":
            out["contact_edits"] += 1
    parts.append(a[cursor:])
    out["replay_mismatches"] += "".join(parts) != b
    out["business_field_changes"] += _protected(a) != _protected(b)
    out["dates_changed"] += DATE.findall(a) != DATE.findall(b)
    out["money_changed"] += MONEY.findall(a) != MONEY.findall(b)
    out["field_layout_changes"] += [x for x, _ in _line_parts(a)] != [x for x, _ in _line_parts(b)]


def _compare(original, candidate, edits, old, new, out):
    out["edits"] = len(edits)
    out["inventory_changes"] = int(set(original) != set(candidate))
    out["auxiliary_changes"] = sum(original[k] != candidate[k]
                                   for k in set(original) & set(candidate) - {MAIN, UPDATE})
    out["key_file_changes"] = sum(original[k] != candidate[k] for k in (KEYS, FIRMS, NEAR))
    old_masks = {m["put"] for m in original["masks"] if m["put"]}
    grouped = collections.defaultdict(list)
    for edit in edits:
        if not _valid_edit(edit):
            out["invalid_edits"] += 1
        elif edit["id"] not in old["keys"]:
            out["unknown_edits"] += 1
        else:
            grouped[edit["id"]].append(edit)
    codes = collections.defaultdict(set)
    renamed = collections.defaultdict(set)
    spellings = collections.defaultdict(set)
    code_ids = collections.defaultdict(set)
    code_numbers = collections.defaultdict(set)
    code_splits = collections.defaultdict(set)
    for name in MAIN, UPDATE:
        out["length_delta"] += abs(len(original[name]) - len(candidate[name]))
        for row, proposed in zip(original[name], candidate[name]):
            rid = row["id"]
            changes = grouped.get(rid, [])
            out["order_changes"] += rid != proposed["id"]
            out["immutable_changes"] += int(
                {k: v for k, v in row.items() if k not in ("text", "tokens", "cleaned")} !=
                {k: v for k, v in proposed.items() if k not in ("text", "tokens", "cleaned")})
            changed = row["text"] != proposed["text"]
            out["edited_rows"] += changed
            out["edit_coverage_errors"] += changed != bool(changes)
            out["untouched_metadata_changes"] += not changed and row != proposed
            out["lost_cleaning_history"] += proposed["cleaned"][:len(row["cleaned"])] != row["cleaned"]
            if changed:
                out["edited_same_token_count"] += row["tokens"] == proposed["tokens"]
                out["edited_same_cleaning_history"] += row["cleaned"] == proposed["cleaned"]
                if row["source"] in SOURCES and row["set"] in SETS:
                    for cell in (row["source"], row["set"].replace(" ", "_"), _link(old["keys"][rid])):
                        out["edited_" + cell] += 1
            if changed or changes:
                _replay(row, proposed, changes, old_masks, old["known"], out)
            for match in CODE.finditer(proposed["text"]):
                code = (match[1] or "").casefold()
                code_ids[code].add(rid)
                code_splits[code].add(row["set"] == "update")
                code_numbers[code].update(old["keys"][rid]["company_numbers"])
                out["official_number_codes"] += code.upper().zfill(8) in old["numbers"]
            for e in changes:
                if m := CODE.fullmatch(e["after"]):
                    code = (m[1] or "").casefold()
                    codes[code].add(_key(e["before"]))
                    spellings[_key(e["before"])].add(code)
            old_names, new_names = old["labels"].get(rid, []), new["labels"].get(proposed["id"], [])
            out["label_count_changes"] += len(old_names) != len(new_names)
            for x, y in zip(old_names, new_names):
                renamed[_business_key(y)].add(_business_key(x))
                out["supplier_label_changes"] += x != y
                out["verified_supplier_changes"] += x != y and _key(x) in old["known"]
                out["partial_label_edits"] += int(
                    x != y and bool(PLACEHOLDER.search(y)) and bool(_key(PLACEHOLDER.sub("", y))))
    _residuals(candidate, grouped, out)
    out["reused_supplier_codes"] = sum(len(v) > 1 for v in code_ids.values())
    out["codes_multiple_origins"] = sum(len(v) > 1 for v in codes.values())
    out["origins_multiple_codes"] = sum(len(v) > 1 for v in spellings.values())
    out["codes_cross_update"] = sum(len(v) > 1 for v in code_splits.values())
    out["codes_multiple_numbers"] = sum(len(v) > 1 for v in code_numbers.values())
    out["new_supplier_collisions"] = sum(len(v) > 1 for v in renamed.values())
    out["new_cross_update_aliases"] = len(_cross(new) - _cross(old))
    old_text = {rid: text for text, ids in old["texts"].items() for rid in ids}
    for ids in new["texts"].values():
        frequencies = collections.Counter(old_text.get(i) for i in ids)
        out["new_duplicate_pairs"] += (len(ids)**2 - sum(f*f for f in frequencies.values())) // 2


def _words(text):
    # Ignore punctuation and case variations without joining across fields.
    normalized = _plain(text).casefold().replace("’", "").replace("'", "")
    return tuple(re.findall(r"[^\W_]+", normalized))


def _residuals(candidate, grouped, out):
    """Look for a masked term left elsewhere, including ordinary free prose.

    This is additional to the independent full scan. Do not rely on matching
    positions or descriptions supplied by the first pass.
    """
    by_first = collections.defaultdict(set)
    phone_targets = set()
    for changes in grouped.values():
        for e in changes:
            if e["after"] == "[phone]":
                digits = re.sub(r"\D", "", _plain(e["before"]))
                if len(digits) >= 9:
                    phone_targets.add(digits[-9:])
                continue
            words = _words(e["before"])
            if words and len("".join(words)) >= 4:
                by_first[words[0]].add(words)
    found = set()
    for row in candidate[MAIN] + candidate[UPDATE]:
        matched = False
        for line in row["text"].splitlines():
            line = OLD_MASK.sub(" ", line)
            words = _words(line)
            for i, word in enumerate(words):
                for target in by_first.get(word, ()):
                    if words[i:i + len(target)] == target:
                        found.add(target)
                        matched = True
                        out["residual_term_occurrences"] += 1
            if phone_targets and any(re.sub(r"\D", "", m[0])[-9:] in phone_targets
                                     for m in PHONE.finditer(_plain(line))):
                matched = True
                out["residual_phone_lines"] += 1
        out["residual_term_rows"] += matched
    out["residual_distinct_terms"] = len(found)


def verify(original, candidate, edits):
    """Return plain integer counters only. Missing counters are zero on success.

    verification_error=1 means the comparison could not be completed. No input
    value, exception content, file path, identifier or hash is ever returned.
    """
    try:
        result = collections.Counter(verification_error=0)
        if not isinstance(edits, list):
            return {"verification_error": 1}
        prior, old = _audit(original)
        after, new = _audit(candidate)
        for prefix, counts in (("original_", prior), ("candidate_", after)):
            result.update({prefix + k: int(v) for k, v in counts.items()})
        result["original_number_inventory_errors"] = sum(
            prior[k] != n for k, n in (("historical_matches", 145), ("exact_notice_matches", 141),
                                      ("historical_other_matches", 4), ("historical_other_rows", 2)))
        result["original_spelling_inventory_errors"] = sum(
            prior[k] != n for k, n in (("unlinked_spellings", 209), ("partial_extra_spellings", 112),
                                       ("unlinked_or_partial_spellings", 321)))
        _compare(original, candidate, edits, old, new, result)
        return {k: int(v) for k, v in sorted(result.items())}
    except Exception:
        return {"verification_error": 1}
