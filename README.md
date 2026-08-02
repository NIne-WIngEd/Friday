# Friday

Host-neutral, local-first personal intelligence product.

**Friday is an internal product codename. Each future host selects the assistant's identity.**

> [!IMPORTANT]
> **OWNER-RATIFIED FLAGSHIP CAPABILITY RULE:** A.L.I.C.E. is the flagship and mandatory default capability upstream. Through at least completion of A.L.I.C.E. Phase 15, Friday must receive every transferable A.L.I.C.E. capability. Friday may gain a new capability only after A.L.I.C.E. has implemented, evaluated, approved, and gained it, unless MK Rayan records an explicit exact-scope owner override.

## Current state

Friday is foundation-only and awaiting A.L.I.C.E. Phase 6.5 readiness certification.

The repository exists independently, but no production personal-intelligence runtime or real host state is activated.

## Capability authority

- A.L.I.C.E. is the flagship and default capability-precedent product.
- Friday-originated capability ideas are submitted upstream first.
- A.L.I.C.E. must implement, evaluate, approve, and gain the capability before Friday becomes eligible by default.
- After formal team handover, the team may manage maintenance and roadmap planning, but every new capability still requires A.L.I.C.E. and Rayan permission.
- Rayan may explicitly authorize a recorded Friday-first exception.

## Governing documents

- `docs/ALICE_FRIDAY_FLAGSHIP_GOVERNANCE.md`
- `docs/PRODUCT_FAMILY_CAPABILITY_PARITY.md`
- `docs/FRIDAY_PRODUCTION_GOVERNANCE.md`
- `docs/FRIDAY_PRE_PHASE_6_5_READINESS.md`

## Privacy boundary

Friday never receives A.L.I.C.E.'s private memories, personality state, credentials, adapters, weights, owner-specific policies, or private integrations.

## Validation

Run `python -B -m pytest tests/governance -q -p no:cacheprovider`.
