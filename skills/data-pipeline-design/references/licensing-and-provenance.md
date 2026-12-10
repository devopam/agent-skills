# Licensing and provenance

Data arrives with terms of use, and some of it must never reach certain
destinations. This domain asks whether every record carries its licence and
provenance, and whether exclusion rules are enforced in code and tested.

## The rule

- Store a **licence value per record** from a controlled vocabulary, not only
  per source.
- Store **provenance per input**: source, retrieval date and version.
- Enforce **exclusion rules in code and test them**: for example, evaluation
  or benchmark sets that must not enter a training set, or records whose
  licence forbids the intended use.
- Sources whose licence is unconfirmed are **download-only**: they are
  fetched and kept, but not loaded into curated layers.
- A licence change on a source is an audited event.

## Why it matters

A licence decided "per source" in a document but not stored per record cannot
be enforced downstream: once rows are merged, nobody can say which came from
where. A breach discovered after release (benchmark data in a training set, a
non-commercial record in a commercial product) is expensive and public.

## Design guidance

Ask what the data will be used for and which sources have restrictions.
Record in section 7 of the design record: the licence vocabulary, where the
per-record licence is stored, the provenance fields, each exclusion rule and
its test, and the list of download-only sources. If the data is purely
internal with no external terms, say so and mark this domain N/A with that
reason. Do not drop it.

## Audit: evidence to look for

- A `licence` (or `license`) column on curated tables, and a controlled list.
- Provenance fields: source, retrieved_at, version on the input registry.
- Filter code applying exclusion rules; tests exercising it, including a
  negative case.
- A configuration list of download-only sources.
- Documentation of licence terms that is not mirrored in code.

## Scoring anchors

- **0:** no licence information stored; sources merged freely.
- **5:** licence recorded per source in a document; code does not enforce it.
- **10:** per-record licence, provenance, enforced and tested exclusions,
  download-only status for unconfirmed sources.

## Common violations

- Excluded data reaches a destination it must not (Critical).
- Licence decided per source but not stored per record (High).
- Exclusion rule with no test (High).
- Unconfirmed-licence source loaded to curated (High; Critical if released).
- Provenance missing retrieval date or version (Medium).

## Example

```python
# a record may be used for training only if its licence allows it
# and it does not come from an evaluation set
TRAINING_OK = {"cc-by", "cc0", "internal"}


def allowed_for_training(record: dict) -> bool:
    return record["licence"] in TRAINING_OK and not record.get("is_eval_set", False)


def test_eval_records_never_enter_training():
    assert not allowed_for_training({"licence": "cc0", "is_eval_set": True})
    assert not allowed_for_training({"licence": "unknown"})
    assert allowed_for_training({"licence": "cc-by"})
```

## Related domains

- [Audit trail and lineage](audit-trail-and-lineage.md)
- [Identity and idempotency](identity-and-idempotency.md)
- [Sample gate and data quality](sample-gate-and-data-quality.md)
