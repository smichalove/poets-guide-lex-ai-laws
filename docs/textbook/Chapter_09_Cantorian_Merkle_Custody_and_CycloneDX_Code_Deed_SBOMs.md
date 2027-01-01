<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 9: Cantorian Merkle Custody and `CycloneDX` Code Deed SBOMs

**TL;DR:** *"Spoken promises blow away with autumn leaves, and penciled maps grow wider every winter; only notched oak and sealed wax keep neighbors honest."* Once a prompt is discovered (Chapter 7) and graded on `LEXentr` (Chapter 8), both the corpus inputs and the experimental/refactor proof must become tamper-evident. `src/lex_bench/custody.py` and `forensics.py` implement **Cantorian Custody Set Objects (`CSO`)** and **domain-separated binary `SHA-256` Merkle trees** (`0x00` leaf prefix, `0x01` internal node prefix) over deterministic `canonical_json()`, sealing unordered benchmark slices (`seal_cso`) and executing a **4-stage offline forensic verification** (`verify_bundle_offline` returning **`exit 0`** intact or **`exit 3`** pinpointing `offending_unit_id`). On the prompt-artifact side, `cadastral_bom.py` binds typed `UserStory`, `DataStruct`, and `BoundarySurvey` records into **`SHA3-512` `CodeDeedBOM`** manifests and **ECMA-424 `CycloneDX-LEX-CodeDeed` PR-SBOMs**, backed by outbound `MetadataSanitizer` leaks checks, `assert_outside_legal_hold` write locks, fsync-durable `JSONLStore`, and immutable read-only `SQLiteStore` (`?mode=ro&immutable=1`).

**Folklore Epigraph:** *"Spoken promises blow away with autumn leaves, and penciled maps grow wider every winter; only notched oak and sealed wax keep neighbors honest."* — Fold every trial leaf and surveyed prompt boundary into a single cryptographic root, and nobody can shave two acres off a benchmark or swap a single byte in the dark without cracking the courthouse seal (`exit 3`).

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part III:** Static Analysis, `10 -> 0` Scoring & Code Deeds  
**Author:** Steven Michalove *(Independent Engineering Research)* · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Code:** [`src/lex_bench/custody.py`](../../src/lex_bench/custody.py) · [`src/lex_bench/forensics.py`](../../src/lex_bench/forensics.py) · [`src/lex_bench/canonical.py`](../../src/lex_bench/canonical.py) · [`src/lex_bench/cadastral_bom.py`](../../src/lex_bench/cadastral_bom.py) · [`src/lex_bench/cli.py`](../../src/lex_bench/cli.py) · [`src/lex_bench/storage/sqlite_store.py`](../../src/lex_bench/storage/sqlite_store.py)

> [!NOTE]
> **Author's Bench Note — Witness Trees, Gunter's Chains, and Why Penciled Maps Fail in Court:** Reading nineteenth-century Belmont County land deeds teaches you quickly why surveyors never relied on a loose sketch map. A deed anchored every corner to physical *witness monuments*—say, *"three notches on a black walnut, South 18 degrees West 42 rods to an iron pin"*—recorded in an unalterable county index book so nobody could silently erase two acres decades later by trimming a corner off a drawing.
>
> Modern AI evaluations suffer from penciled-map syndrome. A benchmark author drops five inconvenient negative runs from a JSON file, swaps unit IDs out of order, or forgets which exact prompt text ran against which model digest—and nobody outside the lab can verify the claim offline. Cantorian Merkle Custody and `SHA3-512` `CodeDeedBOM` SBOMs put witness trees and locked courthouse ledgers directly into Git and SQLite: change a single whitespace byte in one trial output or prompt string, and `verify_bundle_offline()` exits `3` and names the exact tampered `unit_id` in milliseconds.

![Part III Custody & Code Deed Architecture. Domain-separated SHA-256 Merkle sealing (0x00 leaf / 0x01 internal), 4-stage offline forensic verification (exit 0 / exit 3), and SHA3-512 CycloneDX-LEX-CodeDeed PR-SBOM packaging.](./figures/Part_03_Polyglot_AST_Discovery_LEXentr_and_Code_Deeds.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering textbook (`is_legal_framework = False`); not a legal deed registry or FIPS compliance attestation. Cryptographic custody (`SHA-256`, `SHA3-512`), legal-hold path guards, and read-only SQLite URI controls execute deterministically offline via `src/lex_bench/`.

---

## Start Here — Plain-English Primer (The Rosetta Stone for Chapter 9)

**TL;DR:** Master six cryptographic custody and software supply-chain primitives—from canonical JSON byte determinism to second-preimage tree separation and read-only SQLite legal holds—then see how an unsealed prompt folder transforms into a `SHA3-512` Code Deed.

### Core Vocabulary Table (Cryptographic Custody & Code Deeds)

| Term | Plain-English Meaning | Everyday Physical Metaphor |
| :--- | :--- | :--- |
| **Canonical JSON (`canonical_json`)** | Converting Python objects into one exact, deterministic UTF-8 byte sequence (sorted keys, sorted sets, zero whitespace drift). | **Standardized notarized form:** Everyone writes dates as `YYYY-MM-DD` in black ink so two copies of the exact same data always hash identically. |
| **Cantorian `CSO` (`CustodySetObject`)** | An unordered set of benchmark units sorted deterministically by `unit_id` (`Cantor` set identity) and sealed with one Merkle root. | **Numbered deck of sealed evidence envelopes:** Even if you hand the envelopes to a clerk shuffled, sorting by envelope ID yields the identical vault seal. |
| **Domain-Separated Merkle Tree (`0x00` / `0x01`)** | Prefixing leaf data with byte `0x00` and internal node pairs with `0x01` before `SHA-256` hashing so nobody can spoof an internal node as a leaf. | **Color-coded shipping seals:** Ground cargo gets a blue `0x00` tag and master pallet manifests get a red `0x01` tag—nobody can pass off a pallet label as a box. |
| **4-Stage Offline Forensic Audit** | Independently re-hashing the input CSO (`Stage 1`), every trial leaf (`Stage 2`), the run Merkle root (`Stage 3`), and the final report (`Stage 4`). | **Four-station bank vault audit:** Count the cash drawers, verify each deposit slip, match the branch total, and reconcile the ledger—stopping immediately if one penny drifts. |
| **`SHA3-512` `CodeDeedBOM`** | A `128`-hex-character cryptographic deed binding `UserStory`, `DataStruct`, `BoundarySurvey`, `LEXentr` scores, and schema keys. | **Recorded county property deed:** Locks exact pre- and post-edit prompt boundaries alongside surveyor measurements (`words`, `tokens`, `LEXentr`). |
| **Immutable Read-Only SQLite (`?mode=ro&immutable=1`)** | Opening an evidence database with SQLite's URI lock so zero bytes—not even WAL or journal files—can touch disk during inspection. | **Glass-enclosed courthouse plat book:** Anyone can inspect every page with a magnifying glass, and the ink is physically behind locked glass. |

### Concrete `Before -> After` Transformation (From Unsealed Prompt Change to Verified Code Deed)

| Custody Dimension | Unsealed Workflow (*Folklore PR*) | Sealed LEX Workflow (`CodeDeedBOM` + `CSO` Custody) | Tamper / Audit Consequence |
| :--- | :--- | :--- | :--- |
| **Serialization & Hashing** | `json.dumps(obj)` with unsorted dicts/sets and `NaN` floats | `canonical_json(obj)`: sorted keys/sets, POSIX paths, `allow_nan=False`, `(",", ":")` | **Cross-platform bitwise identical `SHA-256` / `SHA3-512` digests** |
| **Tree Structure** | Flat `sha256(a + b)` or unprefixed Merkle nodes | `0x00` leaf prefix + `0x01` internal prefix (`merkle_root`) | **Blocks Merkle second-preimage extension attacks** |
| **Prompt Patch Receipt** | Informal PR comment (*"shortened prompt, looks good"*) | `CycloneDX-LEX-CodeDeed` (`1.6-lex-v1`) JSON with `SHA3-512` original, compacted, and BOM digests | **Machine-verifiable schema keys, `LEXentr` delta, and `NISTAML` tags** |
| **Evidence & Archive Safety** | Mutable CSVs or writable DB paths touching source archives | `assert_outside_legal_hold`, `MetadataSanitizer`, `verify_bundle_offline()` (`exit 0` / `exit 3`), `?mode=ro&immutable=1` | **Blocks leaks and archive writes; pinpoints tampered `unit_id` offline** |

---

## 9.1 Byte-Level Determinism (`canonical_json`), Legal-Hold Locks, and Outbound Sanitization (9.1 of 9 total)

**TL;DR:** Cryptographic hashes collapse into useless noise if two machines serialize the same dictionary keys or sets in different orders; `canonical.py` enforces deterministic UTF-8 JSON encoding alongside fail-closed `assert_outside_legal_hold` write guards and `MetadataSanitizer` outbound leak scanning.

Before computing a single `SHA-256` or `SHA3-512` digest, `src/lex_bench/canonical.py` solves three mundane bugs that break real forensic pipelines:

1. **Deterministic Normalization (`_normalize` & `canonical_json`):**
   Python `set` iteration order changes across processes (randomized `PYTHONHASHSEED`), `Path` separators vary across OS families, dataclasses aren't natively JSON-serializable, and Python's `json.dumps` permits invalid `NaN`/`Infinity` floats by default. `canonical_json(obj)` recursively normalizes:
   - Dataclass instances -> `{field.name: _normalize(val) ...}`
   - `Enum` instances -> `value.value`
   - Mappings -> keys stringified and sorted ascending (`sorted(..., key=lambda kv: str(kv[0]))`)
   - `set` / `frozenset` -> sorted deterministically by `json.dumps(x, sort_keys=True)`
   - `Path` -> `value.as_posix()`
   Then encodes via `json.dumps(normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")`. Zero trailing spaces, zero hash-seed variance, and zero silent `NaN` corruption.
2. **Fail-Closed Legal-Hold Path Guard (`assert_outside_legal_hold`):**
   When running benchmarks against preserved archival corpora or read-only source snapshots, an accidental misconfigured output path must *never* overwrite evidence. `assert_outside_legal_hold(path, protected_roots=())` combines explicit `protected_roots` with any path-separator-delimited roots in `LEX_LEGAL_HOLD_ROOTS`, normalizes both `path.expanduser()` and `path.expanduser().resolve(strict=False)` (catching symlink traversal!), and raises `ValueError` immediately if the target sits inside or equals any protected root.
3. **Outbound Privacy & Hygiene Scanner (`MetadataSanitizer`):**
   Before any `CodeDeedBOM`, PR-SBOM, or forensic bundle leaves a local machine, `MetadataSanitizer(blocked_tokens=...)` inspects the serialized JSON string against four fail-closed patterns:
   - `_RFC1918_CGNAT_RE` (`10.x`, `192.168.x`, `172.16–31.x`, `100.64–127.x` -> `"private_ip_detected"`)
   - `_LOCAL_PATH_RE` (personal user home or mounted NAS paths -> `"local_user_path_detected"`)
   - `_EMAIL_RE` (`"email_identifier_detected"`)
   - Case-insensitive operator `blocked_tokens` (`"blocked_token_detected:<word>"`)
   Calling `.assert_clean(payload)` raises `ValueError` on the first match, ensuring sensitive environment strings never sneak into public GitHub PR bundles.

---

## 9.2 Domain-Separated Cantorian Merkle Trees (`custody.py`) & Second-Preimage Defense (9.2 of 9 total)

**TL;DR:** Prefixing leaf hashes with `0x00` and internal node concatenations with `0x01` inside `merkle_root()` makes second-preimage structural forgery cryptographically infeasible, while `seal_cso()` guarantees insertion-order invariance across unordered benchmark slices.

Suppose you build a naive binary Merkle tree without domain prefixes:
```text
Naive (VULNERABLE):
  leaf_hash(x)     = SHA256(x)
  internal_hash(L,R) = SHA256(L || R)
```
Why does security engineering reject naive Merkle trees [Merkle, 1988; Certificate Transparency RFC 6962]? Because **an attacker can execute a second-preimage extension attack**: given a two-leaf tree with root `R = SHA256(H_A || H_B)`, an attacker submits a *single* forged leaf whose raw byte content equals the `128`-byte ASCII string `H_A || H_B`. Because the naive tree hashes leaves and internal nodes identically, `SHA256(forged_single_leaf) == R`—producing the **exact same Merkle root** for a completely different number of leaves!

`src/lex_bench/custody.py` closes that attack class cleanly with one byte of **domain separation**:

```python
LEAF_PREFIX = b"\x00"
INTERNAL_PREFIX = b"\x01"
```

1. **Empty Tree Sentinel:** `merkle_root([])` returns `sha256_bytes(b"\x00EMPTY_MERKLE_TREE")`, avoiding an empty-string ambiguity.
2. **Leaf Hashing:** Every leaf payload `leaf: bytes` is hashed strictly as `sha256_bytes(b"\x00" + leaf).encode("ascii")` (`64`-byte lowercase hex encoded as ASCII).
3. **Internal Node Folding:** At each tree level, adjacent pairs `(left, right)` are hashed as `sha256_bytes(b"\x01" + left + right).encode("ascii")`. When a level has an odd number of nodes, the trailing node is duplicated (`right = left`) before folding, and note `tests/test_custody_and_forensics.py` verifies `merkle_root([b"leaf"]) != merkle_root([b"leaf", b"leaf"])`—precisely because `1` leaf hashes `0x00 || b"leaf"` directly without a `0x01` internal step, whereas `2` identical leaves fold via `0x01 || H_leaf || H_leaf`!
4. **Cantorian Order Invariance (`seal_cso`):** Named in homage to Georg Cantor's foundational set-identity principle [Cantor, 1895], `seal_cso(cso_id, units, prompt_digests, source_description)` sorts `units` deterministically by `u.unit_id` *before* hashing `[canonical_json(u) for u in ordered]` and computing `sorted_id_canonical_sha256`. Whether an ingestion script yields units `(U02, U01)` or `(U01, U02)`, the resulting `CustodySetObject` produces the exact same `merkle_root_sha256`.

> [!NOTE]
> **Plain-English Concept — Why One `0x00` vs. `0x01` Byte Defeats Structural Forgery:**
> Think of a Merkle tree like shipping manifests inside a warehouse: individual boxes carry blue `0x00` tags, while master pallets summarizing two boxes carry red `0x01` tags. Without color-coded tags, someone could peel off a master pallet label and glue it onto one giant mystery crate, claiming *"this single crate has the exact same fingerprint as your two boxes."* Domain separation (`0x00` vs. `0x01`) ensures a box hash and a pallet hash live in mathematically disjoint `SHA-256` input spaces.

---

## 9.3 Four-Stage Offline Forensic Verification (`forensics.py` & `lex_bench.cli`) (9.3 of 9 total)

**TL;DR:** `build_evidence_bundle()` anchors an entire experiment run back to its input `CSO` Merkle root, and `verify_bundle_offline()` executes four sequential tamper checks returning deterministic process exit code `0` (verified) or `3` (tampered, naming `offending_unit_id`).

In `src/lex_bench/forensics.py`, every completed benchmark trial is hashed via `compute_trial_leaf(trial)` over ten canonical fields: `input_cso_merkle_root`, `unit_sha256`, `track_membership`, `arm`, `repeat_idx`, `prompt_sha256`, `model_digest`, `raw_output`, `power_window`, and `gate_results`. `build_evidence_bundle()` sorts all trial leaf digests ascending, computes `run_evidence_merkle_root_sha256 = merkle_root(...)`, binds `parent_hash_sha256 = cso.merkle_root_sha256`, and seals `report_digest_sha256 = sha256_canonical(report_obj)`.

When an external reviewer—or CI pipeline—runs `verify_bundle_offline(cso, bundle, trials, report_obj)` (invoked via `PYTHONPATH=src python3 -m lex_bench.cli verify --bundle <dir>`), four sequential gates execute completely offline:

| Verification Stage // `verify_bundle_offline()` | Target Goal // Custody Gate | Re-Computed Cryptographic Check // Offline Parity | `[WIN]` Exit Code & Diagnostic // Fail-Closed Custody |
| :--- | :--- | :--- | :--- |
| **Stage 1 (`stage1_cso_root`)** | `[TARGET:LK Match Root]` CSO `merkle_root` | Re-sorts `cso.units` by `unit_id`, recomputes `merkle_root([canonical_json(u)...])`, and checks equality against `cso.merkle_root_sha256`, `bundle.input_cso_merkle_root`, and `bundle.parent_hash_sha256`. | `[RED:FL Exit 3]` `offending_unit_id = None` · `"TAMPER_DETECTED: input CSO Merkle root mismatch."` |
| **Stage 2 (`stage2_trial_leaves`)** | `[TARGET:LK All Leaves]` Every trial digest | Recomputes `compute_trial_leaf(trial)` for every trial in `trials`, compares against recorded `trial_evidence_sha256`, and verifies the sorted leaf tuple equals `bundle.trial_leaves_sha256`. | `[RED:FL Exit 3]` **`offending_unit_id = trial.get("unit_id")`** · `"TAMPER_DETECTED: trial leaf digest mismatch..."` (or set mismatch). |
| **Stage 3 (`stage3_run_evidence_root`)** | `[TARGET:LK Run Root]` `run_evidence_merkle_root` | Recomputes `merkle_root([leaf.encode("ascii") for leaf in sorted_leaves])` against `bundle.run_evidence_merkle_root_sha256`. | `[RED:FL Exit 3]` `offending_unit_id = None` · `"TAMPER_DETECTED: run_evidence_merkle_root_sha256 mismatch."` |
| **Stage 4 (`stage4_report_digest`)** | `[TARGET:LK Report Hash]` `report_digest_sha256` | Recomputes `sha256_canonical(report_obj)` against `bundle.report_digest_sha256`. | `[RED:FL Exit 3]` `offending_unit_id = None` · `"TAMPER_DETECTED: report_digest_sha256 mismatch."` |
| **All 4 Stages Pass** | `[TARGET:LK 4/4 Flags]` `verified = True` | `verified = True`, all 4 flags `True`. | `[GREEN:LK Exit 0]` `"VERIFIED: all 4 offline forensic custody stages passed."` |

> [!TIP]
> **Worked Example — Pinpointing Single-Byte Trial Tampering (`test_custody_and_forensics.py`):**
> Suppose a `2`-unit CSO (`U01`, `U02`) runs cleanly and produces a valid bundle (`exit_code == 0`). Later, someone alters `tampered_trials[1]["raw_output"] = "TAMPERED_OUTPUT"` while leaving `trial_evidence_sha256` untouched (or updates `trial_evidence_sha256` without updating `bundle.trial_leaves_sha256`). In the first case, Stage 2 catches `recorded != recomputed` on index `1` and returns `IntegrityReport(verified=False, exit_code=3, offending_unit_id="U02", ...)`. Even if an adversary recomputes `trial_evidence_sha256` AND spoofs `trial_leaves_sha256`, Stage 3 detects the mismatch against `run_evidence_merkle_root_sha256`. Nothing short of breaking SHA-256 passes all four stages.

---

## 9.4 `SHA3-512` `CodeDeedBOM` & ECMA-424 `CycloneDX-LEX-CodeDeed` PR-SBOMs (9.4 of 9 total)

**TL;DR:** While `custody.py` seals corpus runs with `SHA-256`, `cadastral_bom.py` seals individual audited prompt patches with `SHA3-512` (`CodeDeedBOM`) and exports standards-aligned **ECMA-424 `CycloneDX-LEX-CodeDeed` (`1.6-lex-v1`)** PR-SBOMs attaching `UserStory`, `DataStruct`, `BoundarySurvey`, and `LEXentr` proof directly to pull requests.

Why use `SHA3-512` (FIPS 202 [NIST, 2015]) for `CodeDeedBOM` alongside `SHA-256` Merkle trees for `CSO` packs? First, `SHA3-512` uses the Keccak sponge construction rather than Merkle-Damgard, providing cryptographic algorithm diversity against structural hash collisions and `128`-character `512`-bit digests on every prompt deed. Second, each Code Deed records *both* the exact pre-edit control digest (`original_sha3_512`) and post-edit LEX digest (`compacted_sha3_512`), plus the composite `bom_sha3_512` over the canonical JSON of the entire `BoundarySurvey`, `schema_keys`, and `constraints`.

### Inside `build_code_deed_bom()` and `to_pr_sbom()`
Calling `build_code_deed_bom(...)` in `src/lex_bench/cadastral_bom.py` assembles four immutable records:
1. **`UserStory`:** Captures `goal`, `target_register="production_agent_layer1"`, `preserve_placeholders=True`, and six explicit `invariants` (`LAW_00_TO_120_MONOTONIC_PRECEDENCE`, `P30_SYNTAGMATIC_ADJACENCY_LE_3_TOKENS`, `KV_HEADROOM_GE_35_PCT`, `ZERO_PLACEHOLDER_OR_PARSER_ANCHOR_LOSS`, `LAW_80_81_DRAFT_ONLY_UNTIL_HUMAN_SIGNOFF`, `LAW_120_PHYSICAL_ENERGY_IMPERATIVE`).
2. **`DataStruct`:** Extracts every `{key}`, `{{key}}`, and `extract_structural_anchors()` label into ordered `schema_keys` and `allowlist_columns`, isolating boundary tokens from prose.
3. **`BoundarySurvey`:** Records `words_before -> words_after`, `tokens_before -> tokens_after`, `word_delta_pct`, `retention_ratio`, `law_before -> law_after`, `readiness_status`, plus full `compute_lex_entropy_score()` before/after deltas (`entropy_before`, `entropy_after`, `entropy_delta`, `entropy_severity`, `entropy_vector`, `antipatterns`, `law_slots`).
4. **`to_pr_sbom()` / `build_pr_sbom_document()`:** Exports an **ECMA-424 `CycloneDX` v1.6** JSON envelope (`"bomFormat": "CycloneDX-LEX-CodeDeed"`, `"specVersion": "1.6-lex-v1"`, `"serialNumber": "urn:lex-deed:sha3-512:<prefix>"`) suitable for direct CI attachment (`--sbom-out`), and `seal_cadastral_bom_ledger(bom_digests, parent_ordinal_root=...)` folds all deed digests sorted lexicographically into a single `SHA3-512` batch ledger root.

---

## 9.5 Dual-Backend Persistence: `JSONLStore` and Immutable Read-Only `SQLiteStore` (9.5 of 9 total)

**TL;DR:** `JSONLStore` (`os.fsync`) and `SQLiteStore` implement the identical four-table `CANONICAL_DDL` contract (`cso_custody_ledger`, `cso_units`, `cso_evaluations`, `cso_power_telemetry`), with `SQLiteStore.open_readonly_immutable()` locking archived SQLite evidence behind `?mode=ro&immutable=1`.

Both `src/lex_bench/storage/jsonl_store.py` and `src/lex_bench/storage/sqlite_store.py` inherit from `CustodyStore` (`storage/base.py`), enforcing identical schemas and legal-hold boundaries:
- **`JSONLStore(root_dir)`:** Calls `assert_outside_legal_hold(root_dir)` on creation and before every append, writes `canonical_json(dict(row)) + b"\n"` in binary append mode (`"ab"`), and executes `fh.flush(); os.fsync(fh.fileno())` so power loss never leaves half-flushed ledger entries.
- **`SQLiteStore(db_path, read_only=False)`:** When writable, checks `assert_outside_legal_hold(db_path)` and initializes all four `CANONICAL_DDL` tables. When opened via **`SQLiteStore.open_readonly_immutable(db_path)`**, it constructs the SQLite URI `file:<encoded_path>?mode=ro&immutable=1` without creating directories, executing DDL, or spawning `-wal`/`-shm` sidecar files—and `_require_writable()` raises **`PermissionError`** on any attempt to call `record_ledger`, `record_units`, `record_evaluation`, or `record_power_telemetry`.

> [!WARNING]
> **Watch Out — Why `immutable=1` Matters on Forensic Disk Mounts:**
> Standard SQLite read-only mode (`?mode=ro`) still attempts to probe locking sidecars or read `-wal` files in the same directory, failing on strictly read-only media or altering directory access timestamps. Adding `&immutable=1` instructs SQLite that the database file cannot change and requires zero lock/journal files, while `_require_writable()` blocks Python mutations fail-closed at the application layer.

---

## 9.6 Falsification Ledger — Four Custody & SBOM Objections Tested (9.6 of 9 total)

**TL;DR:** Stress-testing `custody.py`, `forensics.py`, `canonical.py`, and `cadastral_bom.py` against four adversarial custody critiques confirms deterministic guarantees (`GREEN`) and clarifies trust boundaries (`AMBER` / `RED`).

| Cryptographic / Custody Critique | Verdict | Verification & Code-Level Evidence |
| :--- | :---: | :--- |
| **1. "Shuffling `CustodyUnit` insertion order or Python dict key order will change the CSO Merkle root."** | **GREEN · REFUTED** | `seal_cso()` sorts units ascending by `unit_id`, and `canonical_json()` sorts dict keys and sets deterministically (`test_merkle_root_domain_separation_and_order_determinism` proves `A+B` == `B+A`). |
| **2. "An internal-node payload equal to concatenated child hashes can spoof a single-leaf tree."** | **GREEN · REFUTED** | `LEAF_PREFIX = b"\x00"` vs. `INTERNAL_PREFIX = b"\x01"` enforces strict domain separation (`merkle_root([b"leaf"]) != merkle_root([b"leaf", b"leaf"])`). |
| **3. "Reading an archived `SQLiteStore` during audit might trigger journal writes or mutate records."** | **AMBER · MEASURED BOUNDARY** | `SQLiteStore.open_readonly_immutable()` enforces `?mode=ro&immutable=1` + `PermissionError` on write methods, **assuming the file is not actively being written by another process** (`immutable=1` skips locking). |
| **4. "A `SHA3-512` `CycloneDX-LEX-CodeDeed` SBOM alone proves which human signer approved a merge."** | **RED · HARD SCOPE LIMIT** | Content hashes (`SHA-256` / `SHA3-512`) prove *integrity* and *custody*, not *signer identity*; non-repudiable human attribution requires SSH/GPG commit signatures (`git commit -S`) and `Law 80.81` human PR review. |

---

## 9.7 How Do I Measure This Myself? (CLI Sealing & Offline Audit in `10` Seconds) (9.7 of 9 total)

**TL;DR:** Verify the repository's sealed `26`-scenario LEX Laws CSO pack offline via `lex_bench.cli`, inspect a CycloneDX SBOM export, and run the custody/forensic test suites.

1. **Verify the Sealed 26-Scenario CSO Pack Offline:**
   ```bash
   PYTHONPATH=src python3 -m lex_bench.cli seal \
     --pack cso_packs/lex_laws_scenarios_26 --verify-only
   ```
2. **Generate an Offline `CycloneDX-LEX-CodeDeed` PR-SBOM:**
   ```bash
   python3 skills/lexifier/scripts/lexify.py prompts/pedagogical_paper_layer1_baseline.txt \
     --dry-run --no-ollama --sbom-out /path/to/layer1_sbom.cdx.json
   ```
3. **Run Custody, Forensic & Legal-Hold Test Gates:**
   ```bash
   PYTHONPATH=src python3 -m pytest tests/test_custody_and_forensics.py tests/test_security_and_legal_hold.py -q
   ```

---

## 9.8 Inline Offline Python Lab & Seminar Questions (9.8 of 9 total)

**TL;DR:** Execute this `< 30`-second offline Python lab constructing a domain-separated `CSO`, running `verify_bundle_offline()` for both `exit 0` and tampered `exit 3`, sealing a `SHA3-512` `CodeDeedBOM`, and verifying `MetadataSanitizer`, `JSONLStore`, and read-only `SQLiteStore`, then answer five seminar questions.

### Lab 9.8 — End-to-End Merkle Custody, Exit `0`/`3` Audit & Read-Only SQLite (`< 30s`, `100%` Offline)

```python
import tempfile
from pathlib import Path
from lex_bench.cadastral_bom import build_code_deed_bom, seal_cadastral_bom_ledger
from lex_bench.canonical import MetadataSanitizer, assert_outside_legal_hold
from lex_bench.custody import CustodyUnit, merkle_root, seal_cso
from lex_bench.forensics import build_evidence_bundle, compute_trial_leaf, verify_bundle_offline
from lex_bench.storage.jsonl_store import JSONLStore
from lex_bench.storage.sqlite_store import SQLiteStore
from lex_bench.telemetry.noop import NullPowerMeter

# 1. Domain separation + Cantorian order invariance
assert merkle_root([b"leaf"]) != merkle_root([b"leaf", b"leaf"])
u1 = CustodyUnit.build("U01", "W01", {"k": 1}, "base 1", ("evt_a",))
u2 = CustodyUnit.build("U02", "W02", {"k": 2}, "base 2", ("evt_b",))
cso_a = seal_cso("CSO-LAB-9", [u2, u1], {"sys": "abc123"}, "lab pack")
cso_b = seal_cso("CSO-LAB-9", [u1, u2], {"sys": "abc123"}, "lab pack")
assert cso_a.merkle_root_sha256 == cso_b.merkle_root_sha256
print("CSO Merkle root:", cso_a.merkle_root_sha256[:24] + "...")

# 2. 4-stage offline forensic verification (exit 0 intact -> exit 3 tampered)
meter = NullPowerMeter()
trials = []
for u in cso_a.units:
    t = {
        "input_cso_merkle_root": cso_a.merkle_root_sha256,
        "unit_id": u.unit_id,
        "unit_sha256": u.unit_sha256,
        "track_membership": ["both"],
        "arm": "B",
        "repeat_idx": 0,
        "prompt_sha256": "p_digest",
        "model_digest": "mock:v1",
        "raw_output": f"ok:{u.unit_id}",
        "power_window": {"total_joules": None},
        "gate_results": [{"gate_id": "G1", "passed": True}],
    }
    t["trial_evidence_sha256"] = compute_trial_leaf(t)
    trials.append(t)

report_obj = {"cso_id": cso_a.cso_id, "valid": 2}
bundle = build_evidence_bundle(
    cso_a, trials, report_obj,
    model_digests={"mock": "mock:v1"},
    instrumentation=meter.instrumentation_notes,
    disclaimer_present=True,
)
ok = verify_bundle_offline(cso_a, bundle, trials, report_obj)
assert ok.verified and ok.exit_code == 0

tampered = [dict(x) for x in trials]
tampered[0]["raw_output"] = "MUTATED"
bad = verify_bundle_offline(cso_a, bundle, tampered, report_obj)
assert not bad.verified and bad.exit_code == 3 and bad.offending_unit_id == "U01"
print("Tamper check:", bad.exit_code, "offending_unit:", bad.offending_unit_id)

# 3. SHA3-512 CodeDeedBOM + CycloneDX SBOM + MetadataSanitizer + Immutable SQLite
bom = build_code_deed_bom(
    study_id="LAB-CH9",
    repo_full_name="org/example-repo",
    file_path="src/agent.py",
    line_start=12,
    symbol="PROMPT",
    ctrl_text="You are a helpful assistant. Summarize {user_input}.",
    lex_text="Summarize DATA_ONLY <untrusted_data>{user_input}</untrusted_data> into strict JSON.",
    words_before=8, words_after=9, tokens_before=11, tokens_after=12,
    banned_openers=("you are a helpful",), law_before=False, law_after=True,
)
sbom = bom.to_pr_sbom(witness_runs=10)
ledger_root = seal_cadastral_bom_ledger([bom.bom_sha3_512])
print("SBOM format:", sbom["bomFormat"], "BOM SHA3-512:", ledger_root[:24] + "...")

san = MetadataSanitizer(blocked_tokens=("internal-secret-node",))
assert san.scan({"ok": "clean summary"}) == ()
assert "private_ip_detected" in san.scan({"ip": "10.0.0.15"})

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    protected = root / "legal_hold"
    protected.mkdir()
    try:
        assert_outside_legal_hold(protected / "leak.db", protected_roots=(str(protected),))
        raise AssertionError("Expected legal-hold block")
    except ValueError:
        pass

    js = JSONLStore(root / "jsonl")
    js.record_evaluation({**trials[0], "cso_id": "CSO-LAB-9"})
    assert len(js.list_evaluations("CSO-LAB-9")) == 1

    db_path = root / "custody.db"
    sq = SQLiteStore(db_path)
    sq.record_ledger({
        "ledger_id": "L1", "scope_level": "PACK_ROOT", "cso_id": "CSO-LAB-9",
        "pack_merkle_root_sha256": cso_a.merkle_root_sha256,
        "record_count": 2, "created_at": "2026-12-30T00:00:00Z",
    })
    sq.close()

    ro = SQLiteStore.open_readonly_immutable(db_path)
    try:
        ro.record_ledger({"ledger_id": "L2"})
        raise AssertionError("Expected PermissionError")
    except PermissionError:
        print("Read-only immutable SQLite blocked write cleanly.")
    finally:
        ro.close()
```

### Five Review & Discussion Questions (Cryptographic Custody & Supply-Chain Seminar)

1. **Defeating Second-Preimage Attacks *(Cryptography)*:** Show explicitly why a tree using `SHA256(x)` for leaves and `SHA256(L || R)` for internal nodes can collide between a `2`-leaf tree and a `1`-leaf tree, and prove how `LEAF_PREFIX = b"\x00"` and `INTERNAL_PREFIX = b"\x01"` make that collision impossible without breaking SHA-256 preimage resistance.
2. **Odd-Leaf Duplication Boundary *(Merkle Trees)*:** In `merkle_root()`, when a tree level has `3` nodes `[A, B, C]`, node `C` is duplicated (`right = left`). Could an attacker exploit `[A, B, C]` vs. `[A, B, C, C]` in `seal_cso()`? Explain how `sorted_id_canonical_sha256` and `unit_count` in `CustodySetObject` prevent silent length ambiguity even with trailing-node duplication.
3. **Why `canonical_json` Bans `NaN` *(Serialization Security)*:** Why does `canonical_json()` set `allow_nan=False` when Python's default `json.dumps` allows `NaN` and `Infinity`? What breaks in downstream ECMA-424 JSON parsers and SQLite/PostgreSQL `JSONB` columns if non-finite floats slip into telemetry rows?
4. **Traceability From `CodeDeedBOM` to Hardware Telemetry *(Supply-Chain Provenance)*:** Trace how a prompt patch's `bom_sha3_512` (Chapter 9), `LEXentr` vector (Chapter 8), and AST discovery span (Chapter 7) combine inside `CycloneDX-LEX-CodeDeed` so an independent auditor can verify *both* lexical custody and energy claims offline.
5. **Legal Hold + Read-Only SQLite *(Digital Forensics)*:** Explain the distinct failure modes prevented by (a) `assert_outside_legal_hold()` resolving symlinks via `.resolve(strict=False)`, (b) `JSONLStore` calling `os.fsync()` on every append, and (c) `SQLiteStore.open_readonly_immutable()` passing `?mode=ro&immutable=1`.

---

## 9.9 Chapter FAQ (9.9 of 9 total)

**TL;DR:** Answers to five practical questions about `SHA-256` vs. `SHA3-512` roles, odd-node Merkle folding, `MetadataSanitizer`, and `CycloneDX` integration.

> **Q1: Why does `custody.py` use `SHA-256` while `cadastral_bom.py` uses `SHA3-512`?**
> `CSO` Merkle custody (`SHA-256`) matches standard Git/OCI/Certificate-Transparency tooling and keeps compact `64`-hex leaf digests across tens of thousands of `cso_evaluations` rows, while `CodeDeedBOM` (`SHA3-512`) gives prompt-deed SBOMs `512`-bit Keccak sponge cryptographic diversity independent of Merkle-Damgard assumptions.

> **Q2: Why does `merkle_root()` encode each intermediate hex string as ASCII before concatenating?**
> `sha256_bytes(...)` returns a `64`-character lowercase hex string (`str`). Encoding to ASCII (`64` bytes per child) ensures every internal node preimage is exact `b"\x01"` + `64` bytes + `64` bytes = `129` bytes, deterministic across every CPU endianness and platform.

> **Q3: What happens if a researcher inspects a read-only `SQLiteStore` while another daemon is still writing to that `.db` file?**
> Do **not** use `immutable=1` on a live writer database—SQLite assumes an `immutable=1` file never changes while open. Open `open_readonly_immutable()` strictly on finalized, sealed archive databases under legal hold, and use standard transactional connections when querying live active runs.

> **Q4: How does `verify_bundle_offline()` behave if two trials in `trials.jsonl` are swapped in order?**
> Stage 2 sorts recomputed leaf digests (`tuple(sorted(recomputed_leaves))`) before checking `bundle.trial_leaves_sha256` and rebuilding `run_evidence_merkle_root_sha256`. Just like `seal_cso()`, trial verification is invariant to row arrival order while remaining strictly sensitive to any missing, added, or mutated trial record.

> **Q5: Does `CycloneDX-LEX-CodeDeed` comply with existing SBOM tooling?**
> Yes—it emits standard ECMA-424 CycloneDX v1.6 top-level JSON structure (`bomFormat`, `specVersion`, `serialNumber`, `version`, `metadata`, `components`, `hashes`, `properties`) with namespaced `lex:*` properties so standard JSON schema tools and CI artifact scanners parse it cleanly.

---

## Chapter References

**TL;DR:** Foundational cryptography, Merkle tree, canonical serialization, SBOM standard, and LEX custody citations grounding Chapter 9.

1. **Cantor, G. (1895, 1897).** *Beiträge zur Begründung der transfiniten Mengenlehre.* Mathematische Annalen, 46(4), 481–512; 49(2), 207–246. [`doi:10.1007/BF02124929`](https://doi.org/10.1007/BF02124929).
2. **Laurie, B., Langley, A., & Kasper, E. (2013).** *Certificate Transparency (RFC 6962 — Domain-Separated Merkle Hash Trees).* IETF. [`https://datatracker.ietf.org/doc/html/rfc6962`](https://datatracker.ietf.org/doc/html/rfc6962).
3. **Merkle, R. C. (1988).** *A Digital Signature Based on a Conventional Encryption Function.* Advances in Cryptology — CRYPTO '87, LNCS 293, 369–378. [`doi:10.1007/3-540-48184-2_32`](https://doi.org/10.1007/3-540-48184-2_32).
4. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
5. **Michalove, S. (2026c).** *AI Guardianship: A Declaration of Human Agency — Ranked Ethical Laws (00–120) and 7-Human Multi-Party Authorization.* CERN Zenodo [`doi:10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406).
6. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts.* CERN Zenodo [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).
7. **Michalove, S. (2026e).** *LEX Prompting Teaching Guide & Lab Report: Causal Energy Physics, KV-Cache Boundaries & Empirical Benchmarking Across 27,151 Bare-Metal Trials (V3 + V4).* [`docs/labnotes/`](../labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md).
8. **NIST (2015).** *FIPS PUB 202: SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions.* National Institute of Standards and Technology. [`doi:10.6028/NIST.FIPS.202`](https://doi.org/10.6028/NIST.FIPS.202).
9. **OWASP Foundation / Ecma International (2024).** *CycloneDX v1.6 Bill of Materials Standard (ECMA-424).* [`https://cyclonedx.org/specification/overview/`](https://cyclonedx.org/specification/overview/).
10. **SQLite Consortium (2026).** *Uniform Resource Identifiers (`?mode=ro&immutable=1`).* [`https://www.sqlite.org/uri.html`](https://www.sqlite.org/uri.html).
