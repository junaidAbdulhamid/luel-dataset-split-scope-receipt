# Dataset Split Scope Receipt (Luel-inspired)

A standalone offline preflight for a *synthetic* machine-learning dataset manifest and a proposed training/evaluation split. It checks explicit intended-use grants, active status, record revision, and source-family separation before a run.

Luel already delivers rights and provenance information with its data. Its official buying documentation describes the distinct roles of signed delivery receipts, legal agreements and active entitlement. This prototype explores a separate internal ML-pipeline preflight, not a gap in Luel or legal interpretation.

## Run

Python 3.9+, standard library only. No real recordings, contributors, training, SDKs, accounts, external data or network calls.

```sh
python main.py demo.json  # intentionally returns HOLD, exit 1
python -m unittest -v    # 9 tests, including malformed-input subcases
```

Expected HOLD: 1/7 planned records READY; 1 family spans both splits.

| Synthetic clip | Planned use | Receipt outcome |
|---|---|---|
| clip-a | train | READY |
| clip-b | train | HOLD: same session family as clip-c |
| clip-c | eval | HOLD: same session family as clip-b |
| clip-d | eval | HOLD: eval absent from toy grant |
| clip-e | eval | HOLD: planned v1, current v2 |
| clip-f | train | HOLD: grant inactive |
| clip-g | eval | HOLD: no manifest record |

The fixture illustrates that distinct clip IDs can still share the same lineage and undermine split independence.

## Contract and limitations

- A manifest record is a unique asset ID, opaque revision and precomputed synthetic source-family ID, boolean active flag and list of permitted purposes (train and/or eval).
- A proposed assignment lists asset, revision and one purpose. Repeating the same asset/purpose is malformed. Assigning one asset to both purposes is HOLD.
- Every planned item must have a matching active manifest record, exact revision and matching declared purpose. The dataset planner also rejects any family placed in both train and eval, including overlaps involving stale or inactive records. One synthetic source family might represent one recording session; stronger grouping (e.g. verified speaker disjointness) would be a separate requirement.
- A nonempty plan may use one purpose only; this is not a requirement to have both train and eval datasets.
- Exit 0 all planned records READY, 1 review needed, 2 malformed input/IO error. Duplicate JSON object keys are rejected.
- All grants and identities are fictitious toy metadata. READY means these specific rules match supplied metadata, not that the proposed use is legally authorized, consent has been independently proved, leakage is absent (e.g. content duplicates across families), documents or digests are authentic, the manifest is current, or distribution is permitted. Actual rights come from reviewed agreements and entitlement with applicable law.

## Product grounding (verified December 28, 2026)

- [Luel launch, February 12, 2026](https://www.luel.ai/blog/launching-luel-yc-w26): rights-cleared multimodal data marketplace and collection engine, with manifests, QA, provenance and consent.
- [Buyer documentation](https://www.luel.ai/docs/data/buying): versioned datasets, signed delivery assertions, active entitlements, internal model training/evaluation scope and distinction between consent descriptions and grants. The fixture does not represent actual Luel grants.
- [November 24, 2026 company update](https://www.luel.ai/blog/one-million-contributors): reports testing an accent model on calls from people held out of training, directly motivating grouping-based split validation.
- [YC company listing](https://www.ycombinator.com/companies/luel) W26, active team of 12; [YC jobs](https://www.ycombinator.com/companies/luel/jobs) zero postings. [Official careers](https://www.luel.ai/careers) lists full-time jobs and a Research Fellowship, but public details on fellowship class year, eligibility and dates were not verified. No qualifying internship established.
