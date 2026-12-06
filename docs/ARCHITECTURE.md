# Architecture and engineering decisions

## Data flow
CSV source → Bronze Delta (immutable/raw) → Silver Delta (typed and standardized)
→ quarantine (rejected rows with reason codes) → Gold dimensional model → SQL/BI.

## Decisions to explain in interviews
- Why Delta Lake: ACID transactions, schema enforcement/evolution, time travel.
- Why medallion: separate raw preservation, quality refinement and business consumption.
- Idempotency: deterministic keys and MERGE/upsert rather than blind append for repeat loads.
- Data quality: observable rejects, reason codes, reconciliation, no silent drops.
- Scale: avoid small-file proliferation; choose partitioning only after volume/cardinality review.
- Security: least privilege, secret scopes, no credentials in Git; classify PII and mask where needed.
- Cost: use small sample and stop/terminate compute when finished.
