# Hemostat

AI does the legwork. You keep the final say.

Hemostat is the clamp between AI and your business. AI can prepare a vendor
payment, send a customer notice, update a record, or send a robot to do a
job. Hemostat keeps that step closed until the right person approves it,
stops the same job running twice, and leaves a receipt showing who approved
what.

Circulation shows the plan first: each step, who approves it, and what
happens if something fails. If the system crashes mid-step, it resumes
without repeating the payment, message, or task.

**Status:** early prototype. Blood is pre-alpha, connectors are fake, and
this is not safe to wire to real tools yet. See Remaining limits below.

## Technical summary

**Deterministic governed workflow kernel in Blood.** Workflow contracts
compile to a deterministic executor that checks tenant, tool, approval,
input, expiry, nonce and idempotency rules before any step effect.

## Name

Permanent functional name. A hemostat is a surgical clamp: it holds flow
closed until an authorized release. That is the product function —
governance gate, approval control, deterministic execution, idempotency
and audit — not a temporary measure.

| Name | Verdict |
|---|---|
| **Hemostat** | Picked. Permanent instrument, precise clamp/release control. Maps directly to approval gate: flow stays closed until authorized. Pronounceable, product-shaped. |
| Hemostasis | Accurate system process (stopping bleeding), but abstract/clinical; weaker product name. |
| Ligature | Permanent tie-off, good binding/idempotency metaphor, but implies final closure, not controlled release/replay. |
| Suture | Closure/repair. Sounds like stitching after damage, not pre-effect governance. |
| Fibrin | Clot scaffold/mesh, audit-chain metaphor, obscure. |
| Platelet | Small clotting agent, distributed metaphor, weak authority/gate signal. |
| Coagulant | Causes clotting, chemical/agent noun, implies irreversible thickening, poor control signal. |

## Kernel model

- Typed `Contract` / `Step` DSL and strict line manifest parser.
- Manifest requires `input=step|input-hash` for every step.
- Tenant grant record binds tenant/pack/version/contract ID/contract hash/run ID/blast cap/expiry/nonce/key ID.
- Approval record binds contract hash/tenant/pack/version/step/tool/blast/
  approval level/input hash/run ID/registry hash/expiry/nonce/approver/key ID.
  Approver rank and trusted key ID checked.
- Authenticator boundary: control-plane gateway verifies records with audited
  HMAC-SHA256 or Ed25519 outside Blood, passes only exact verified records
  in `trusted_records`. Hemostat never holds keys. `signed_record` /
  `tag_for` are deterministic test authenticator helpers only.
- Server-side tool registry floors: manifest cannot mislabel money or
  external-send tool as read/none.
- Approval preflight before effects; expiry checked; nonce replay across
  steps rejected; post-expiry completion only when effect receipt already
  logged and commit remains.
- Intent -> effect -> commit state machine per step.
- Provider idempotency interface: fake connector returns same receipt for
  same key without second effect. Real gateway adapter must send
  idempotency key to provider and persist provider receipt.
- Receipts seeded from durable effect log on resume.
- Append-only hash-chain log:
  `seq|prev-digest|kind|payload|entry-digest`.
  Edit/reorder/delete breaks chain. Resume with non-empty log requires
  externally authenticated head receipt (`expected_head`); truncation/
  rollback rejected against it. Log grammar validated as exact prefix of
  run -> approval? -> intent -> effect -> commit per step.
- Persistence format: `serialize_log` / `parse_log`; demo writes
  `hemostat-log.txt`, reloads it, resumes.
- Deterministic Mermaid + SVG graph generated from contract, input hashes
  included, escaped.
- Single native binary.

Digest is polynomial integrity hash, not cryptographic. Production contract
hash/input hash/head MAC must use audited SHA-256/HMAC/Ed25519 in the
control-plane gateway until Blood crypto/TLS is audited and language
stabilizes.

## Run proof

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood test    # 19 passed
blood check   # ok
blood lint    # 0 findings
blood build -o hemostat-bin
./hemostat-bin
```

Demo: crash after first effect, persist log, reload, resume, complete.
Provider effects stay 2 for 2 steps; chain and head receipt verify.

## What Blood unlocks

- Pre-effect checks: tenant leak, forbidden tool, approval bypass,
  input mismatch, expired grant/approval, nonce replay rejected pre-effect.
- Deterministic hash-chain log and replay digest receipt.
- Crash-after-effect resume without duplicate provider effect.
- Deterministic visuals: same contract, byte-identical diagram.
- Single native binary, agent-native verification loop.

## Control-plane boundary

Tenant entitlements, pack/contract governance, walk tests/evals, connector
gateway, credential boundary, audited crypto, audit retention, version
pin/rollback, commercial workflow packs and distribution live in the
control plane. Hemostat executes only verified, entitled, approved steps
and returns receipts.

## Adapter plan

Hemostat is one executor adapter beside Temporal, Windmill, n8n and
Frappe Automation Flow. Core contracts stay vendor-neutral.

1. Workflow contract compiles to Hemostat manifest with SHA-256 input
   hashes computed by the control plane.
2. Control-plane gateway verifies grant/approval/head records with audited
   crypto, passes exact trusted records only.
3. Control-plane gateway remains credential boundary; Hemostat sees tool
   names, idempotency keys, receipts, never provider keys.
4. Hemostat verifier pre-flight; rejection reason returns to audit.
5. Hemostat log/head receipt maps to audit hash chain.
6. Generated graph attaches to pack version; diagram diff reviewable in PRs.
7. Real connector calls stay in gateway adapters until Blood TLS/crypto
   audited and language stable.

## Remaining limits

- Blood pre-alpha 0.0.23, no backward compatibility before 1.0, unaudited
  crypto/TLS.
- Test authenticator is not security. Production trust depends entirely on
  control-plane gateway populating `trusted_records` only after audited
  MAC/signature verification, plus key rotation/revocation.
- Polynomial digest collisions possible; production hashes external SHA-256.
- Fake connector only. Real provider idempotency, receipt persistence,
  timeout/unknown-effect reconciliation are gateway adapter work.
- Caller-constructed `RunConfig` is not opaque gateway-verified type yet;
  production boundary must make verified grant/approval/head/registry/clock
  unforgeable by manifest authors.
- Global nonce/revocation store, grant budget/max-uses, key rotation are
  gateway work; nonce checked within run log only.
- Log persistence is file text demo; production needs WAL fsync before
  effect, atomic append/CAS on authenticated head, single-writer lock,
  backup/restore, retention, tenant isolation at storage layer.
- Input hash binds label only in kernel; control plane must hash canonical
  immutable input snapshot and connector must execute that snapshot.
- No tenant admin UI, real connector execution, secret handling, external trigger dedupe/auth, scheduler daemon, or overlap lease.
- Not safe to wire real tools yet. Safe next step: adapter spike behind
  existing executor interface with fake connector, then one read-only real
  connector through the gateway.


## Circulation workflow builder/runner

`workflow.blood` adds **Circulation**, the script-driven builder/runner
module. Permanent functional name: controlled flow through governed steps.

Declarative bounded DSL lines: `name`, `tenant`, `pack`, `version`,
`budget=effects|aggregate-blast`, `tool`, `forbidden`, `connector=tool|fake`,
`trigger=manual|webhook|schedule|...`, `input`, `step`, `retry`,
`parallel`, and `edge=from|to|always|success|failure`. No expressions,
dynamic tools, ambient access, or script-supplied trust records.

Compiler validates registry floors, connector fake-only boundary, trigger
policy, retry bounds, parallel dependency freedom, fan-out groups, DAG,
reachability, terminal paths, aggregate blast/effect/attempt budgets.
Compiled semantics hash into `contract_id`; changing branch, retry,
trigger, connector, parallel group or budget breaks grant binding.

Runner reuses Hemostat grant/approval/idempotency/hash-chain/head checks.
Approval preflight covers every branch. Parallel groups execute in
deterministic declaration order (simulated concurrency), parallel success
join requires every parallel predecessor, failure branch can run notify
path, retries keep one logical idempotency key, fake connector effects
dedupe on crash resume. Durable log records run, trigger, branch,
parallel start/join, approval, intent, attempt failure, effect, commit,
failed/skipped, terminal counts. Receipt reports completed/failed/skipped/
effects/retries/branches/chain/head/replay digest.

Schedules/triggers interface: manual/webhook dedupe declaration, schedule
`daily-HHMM` and `interval-seconds` due check with skip-missed policy.
Trigger never creates grant/approval. External trigger dedupe store,
authenticated webhook verification, missed-fire executor and overlap lease
remain control-plane work.

Deterministic Mermaid/SVG visuals show triggers, steps, tools, blast,
approval, retry, parallel group, input hashes, edges and workflow hash.

Demo files: `circulation-graph.svg`, `circulation-log.txt`.
Container: `Dockerfile` copies native binary into Debian slim and runs demo.

## License

Apache License 2.0. See `LICENSE` and `NOTICE`. Paid packs, hosting,
support and trademarks are separate.
