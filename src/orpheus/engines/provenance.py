"""Check that structured context claims are backed by the facts they cite.

These are conservative word checks, not semantic proof. They catch specific overstatements
that matter to a security review; a human must still review the context before approval.
"""

from __future__ import annotations

import re

from orpheus.schemas.context import ApplicationContextData, iter_claims

# Wording that approximates or speculates, so it cannot establish a specific detail.
_HEDGE = re.compile(
    r"\b(like|probably|maybe|may|might|perhaps|possibly|similar to|sort of|kind of"
    r"|i think|i guess|not sure)\b"
)
_CLAUSE = re.compile(r"[^.,;:\n]+")

# Operation in a claim -> wording in the user's text that establishes it.
_OPERATIONS = {
    "create": (r"\bcreat(e|es|ed|ing|ion)\b", r"\b(creat(e|es|ed|ing|ion)|add(s|ed|ing)?)\b"),
    "read": (r"\bread(s|ing)?\b", r"\b(read(s|ing)?|view|list|get|fetch|see|retriev\w+)\b"),
    "update": (r"\bupdat\w+\b", r"\b(updat\w+|edit\w*|modif\w+|chang\w+)\b"),
    "delete": (r"\bdelet\w+\b", r"\b(delet\w+|remov\w+)\b"),
}
_TOKEN_MECHANISMS = ("expir", "revo", "invalidat", "deactivat", "blacklist", "denylist", "rotat")
_SENSITIVE = r"\b(sensitive|confidential|secret|private|personal|pii|phi|regulated)\b"
_EXCLUSIVE_CLAIM = r"\b(only|exclusive(ly)?|solely|(restricted|limited) to)\b"
_EXCLUSIVE_SOURCE = r"\b(only|just|exclusive(ly)?|solely)\b"
# Clauses of the user's text, keeping "..., it can just read" with the subject before it.
_NEW_SUBJECT = r"\band (?=(?:[\w-]+ ){1,3}(?:has|have|can|is)\b)"
_SOURCE_CLAUSE = re.compile(rf";(?!\s*(?:it|they)\b)|{_NEW_SUBJECT}")
# Parts of a claim, keeping lists of operations such as "read, update, and delete" together.
_CLAIM_PART = re.compile(
    rf"[.;\n]|,(?!\s*(?:and |or )?(?:creat|read|updat|delet)\w*\b)|{_NEW_SUBJECT}"
)
_PERMISSION_WORDS = {"acces", "opera", "role", "roles", "permi", "only", "just"}
_GENERIC_WORDS = {"the", "and", "for", "with", "that", "this", "are", "has", "can", "not"}
_GENERIC_WORDS |= {"appli", "uses", "used", "using", "user", "users", "syste"}


def _unhedged(text: str) -> str:
    clauses = (match.group() for match in _CLAUSE.finditer(text.casefold()))
    return "; ".join(clause for clause in clauses if not _HEDGE.search(clause))


def _established_text(quote: str, source_text: str) -> str:
    """Return the quoted words, minus any whose surrounding clause in the source is hedged.

    Looking at the source stops a quote of "CRUD" from hiding that the user said "like CRUD".
    """
    source = source_text.casefold()
    start = source.find(quote.casefold())
    if start < 0:
        return ""
    end = start + len(quote)
    return "; ".join(
        source[max(start, clause.start()) : min(end, clause.end())]
        for clause in _CLAUSE.finditer(source)
        if clause.start() < end and clause.end() > start and not _HEDGE.search(clause.group())
    )


def _words(text: str) -> set[str]:
    return {word[:5] for word in re.findall(r"[a-z0-9]{3,}", text.casefold())} - _GENERIC_WORDS


def _exclusivity_stated(text: str, established: str) -> bool:
    """Require the user to have said "only" about the same role and the same operations.

    Otherwise "content manager can just read" would support "developer can only update" when
    one quote describes both roles.
    """
    clauses = _SOURCE_CLAUSE.split(established)
    all_words = _words(established)
    for part in _CLAIM_PART.split(text.casefold()):
        if not re.search(_EXCLUSIVE_CLAIM, part) or _HEDGE.search(part):
            continue
        permitted = re.sub(r"\b(no|not|cannot|without)\b[^:)]*", "", part)
        operations = [src for pattern, src in _OPERATIONS.values() if re.search(pattern, permitted)]
        # Words the user also used, such as role names, must be in the clause that says "only".
        subject = (_words(permitted) & all_words) - _PERMISSION_WORDS
        if not any(
            re.search(_EXCLUSIVE_SOURCE, clause)
            and all(re.search(operation, clause) for operation in operations)
            and subject <= _words(clause)
            for clause in clauses
        ):
            return False
    return True


def _unestablished(text: str, quotes: list[str], *, sensitive: bool = False) -> list[str]:
    """Name the specific details in text that none of the established quotes state."""
    claim = _unhedged(text)
    combined = "; ".join(quotes)
    missing = []

    missing += [
        name
        for name, (pattern, source) in _OPERATIONS.items()
        if re.search(pattern, claim) and not re.search(source, combined)
    ]
    if re.search(r"\bcrud\b", claim) and not (
        re.search(r"\bcrud\b", combined)
        or all(re.search(source, combined) for _, source in _OPERATIONS.values())
    ):
        missing.append("CRUD")
    if not _exclusivity_stated(text, combined):
        missing.append("exclusivity ('only')")
    missing += [
        f"token mechanism ('{stem}...')"
        for stem in _TOKEN_MECHANISMS
        if re.search(rf"\b{stem}", claim) and not re.search(rf"\b{stem}", combined)
    ]
    if (sensitive or re.search(_SENSITIVE, claim)) and not re.search(_SENSITIVE, combined):
        missing.append("sensitivity")
    return missing


def check_claims(context: ApplicationContextData, source_text: str) -> int:
    """Withdraw citations of overstated claims and restate overstated facts as their quotes.

    Every change is recorded in context.unknowns. Quotes must already have been validated
    against source_text. Returns the number of
    statements that now need confirmation. Claims citing an inference stay inferences.
    """
    notes: list[str] = []
    ids = [item.id for item in (*context.facts, *context.inferences)]
    usable = {item_id for item_id in ids if item_id and ids.count(item_id) == 1}
    inferences = {item.id for item in context.inferences} & usable
    facts = {}
    for fact in context.facts:
        established = _established_text(fact.evidence_quote, source_text)
        missing = _unestablished(fact.statement, [established])
        if missing:
            notes.append(
                f"Needs confirmation (fact {fact.id}, replaced with your own words): "
                f"{fact.statement.rstrip('.')}. "
                f"Reason: the quote does not establish: {', '.join(missing)}."
            )
            fact.statement = fact.evidence_quote
        if fact.id in usable:
            facts[fact.id] = (fact, established)

    for path, claim in iter_claims(context):
        if claim.text.casefold() == "unknown":
            claim.sources = []
        if not claim.sources:
            continue
        invalid = [item for item in claim.sources if item not in facts and item not in inferences]
        if invalid:
            reason = f"cites no usable fact or inference ({', '.join(invalid)})"
        elif any(item in inferences for item in claim.sources):
            continue
        else:
            cited = [facts[item] for item in claim.sources]
            missing = _unestablished(
                claim.text,
                [established for _, established in cited],
                sensitive=path.endswith("sensitive_data"),
            )
            related = _words(
                " ".join(f"{fact.statement} {fact.evidence_quote}" for fact, _ in cited)
            )
            if missing:
                reason = f"the cited quotes do not establish: {', '.join(missing)}"
            elif not _words(claim.text) & related:
                reason = "the cited quotes are unrelated"
            else:
                continue
        notes.append(f"Needs confirmation ({path}): {claim.text.rstrip('.')}. Reason: {reason}.")
        claim.sources = []

    context.unknowns.extend(notes)
    return len(notes)
