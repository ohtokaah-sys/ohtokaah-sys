> Translation of the full README. Chinese source: README.md (authoritative).

# Capability snapshot

**What it is**: an always-on AI working system — it reads materials, produces finished work, remembers across months, and runs jobs on a schedule.

**Where it comes from**: one person, on their own machine, in a daily-use system shared with 6 family members, running these gates and context-engineering practices for more than a year; these repositories are the part that can be made public. There were no company resources and no external adoption; individual peer-review comments, with their origins, are recorded in [docs/AUDIT.md](docs/AUDIT.md) — so there is no endorsement on offer here, only criteria: every capability points back to something it actually did, every command is on the page, and if your run does not match, I am the one who is wrong.

## How to run it in 5 minutes (from a fresh clone to a result)

You do not need to read the two documents below first: three commands across two public repositories (two in qing-plugins, one in hermes-capability-forest), each going from a fresh clone to a result, all within 5 minutes.

All three commands were run one by one from empty directories on this machine on **2026-12-15** (Linux + bash + python3, system packages only); the full output then, and the re-run records of today, are in [docs/AUDIT.md](docs/AUDIT.md).

> qing-plugins pinned baseline: **`87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`** (short `87ee246`, 2027-01-02 iteration-18 final code baseline (A9), pushed to remote main; 322 commits over `6774267`; `rev-list --count` total 329; 516 tracked files; commit identities: 244 ohtokaah-sys + 83 ohtok + 2 qing@local (the first two use GitHub noreply commit emails, `qing@local` is a local evidence identity declared in policy `allowed_emails`; no longer claim all-noreply); final main HEAD per actual ls-remote readback: this round read back `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5` (329 commits, same anchor as pin; if a docs-only D3 commit lands later it becomes 323/330, double-anchor); to re-run: `git clone https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && git checkout 87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`). selftest 53 modules + aggregate = runner total 54; clean-env runner two rounds 54/49/0/5 (unverified_name_key 5 items, fixture_missing 0 items); counts: t12_5 124/124, t16b1 35/35, t12fix4_anchor 34/34, r17b3 16/16, t7c2 15/15, t13b1 46/46, t13b3 27/27, quality 210/0, manifest 33/10 OK, ci_checks 15/15 (needs a full 40-hex anchor), privacy TOTAL 0 / SCANNED 516 / tracked 516 / skipped 0 verdict unverified, portability scanned 380 / literals 12 / hits 0, attack_surface 25/25 envs 44, trustroot RC0; third-party matrix (C6 scripted, `make third-party-matrix`, default) total 54 pass 16 fail 0 unverified 38 (5 name-key + 33 fixture-missing) RC0; machine-readable release-facts (`release-facts.json`, `tools/release_facts.py`) tracked 516 / selftest 53 / runner 54 / manifest 33 / snapshot `1e1fef01` / debt 0. CI: run 53169104020 (headSha 87ee246, **6/6 completed success**: portable 3.10/3.11/3.12, secrets, full, evidence), gate-shadow 53169104036 completed success; branch protection 6 required checks / strict / enforce admins / reviews=1. Iteration-18 residual cleanup: gitleaks narrowed to two exact regex allowlists (`t12-5-synthetic-fixture-key` and `NEVER_PRESENT_ALIAS_16S3`, full-history no leaks RC0); TEST_BASELINE re-run (`make baseline` RC0, `gen_baseline --check` RC0); CI artifact bytes read back (gitleaks SARIF only; no gate artifact); `.gitleaks.toml` + `release-facts.json` added to `CONTROL_EXTRA` (fixed `t4dfix3` mixed-class 5 fail). Residual: platform F01/F04/F06/F10; enforce not enabled / shadow-only; 33 fixture-missing; ci_boundary 124 not in the 54 runner; history contains `/home/<user>/<workspace>/...` and `/tmp/r15b11b/acme_tp` (no rewrite); P2-2 missing marker recorded as unverified; upstream PR #173487 OPEN.

### 1. Mechanical gate self-check · qing-plugins

6 gate self-checks; the `SUMMARY` block is printed at the end.

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && bash quickstart/check.sh
```

Expected output (includes): `SUMMARY pass=6 fail=0 total=6`, RC=0.

### 2. Whole-repository CI summary · qing-plugins

One command prints the results of **all current** checks (count as printed by the command); stdout is a single JSON block (structured, directly machine-readable).

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && python3 tools/ci_entry.py --json
```

Expected tail: `"summary": {"fail": 0, "skip": 0}, "rc": 0, "partial": false}`, RC=0.

### 3. Run one real example · hermes-capability-forest

`examples/cm01` is a runnable fixture for "gate enforcement rules": 10 accept/reject pairs plus 1 fail-closed probe (point the decision at a nonexistent rules-table path for a read-only command — it must block, never fail open).

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/hermes-capability-forest && cd hermes-capability-forest && bash examples/cm01/run.sh
```

Expected final line: `SUMMARY cm01 pass=11 fail=0 of 11`, RC=0.

## What do you want to see

| What do you want to see | One-line answer | Where to look |
|---|---|---|
| What this actually is | Mechanical gates at the gateway hook layer plus context-engineering practice, running on a real personal system | this page, up top (what it is / where it comes from) |
| Can it plug into my stack | It binds to the Hermes hook protocol; switching frameworks means rewriting the integration layer — the cost and the decoupling route are written in the qing-plugins README | that "Binding and migration" section |
| Taking it over / troubleshooting | One command; on a bug, clone `qing-plugins` first; dependency relations in a one-line diagram | command blocks on this page / the dependency diagram |
| Is this method worth borrowing | Borrow the approach to enforcement rules / evidence / fail-closed, not these specific rules | the methodology page in `hermes-qing` |

## Repository dependencies

```
qing-plugins (gate implementations · main repository)
  ├─ hermes-progressive-disclosure (context layer, standalone)
  ├─ hermes-capability-forest (evidence layer, cites qing's enforcement rules)
  ├─ hermes-qing (methodology + cross-repository snapshot, depends on qing's main)
  ├─ hermes-memory-architecture / knowledge-base / ppt-master-kit (mutually independent)
  └─ ohtokaah-sys (this page: capability snapshot)
```

## What it cannot do

> **Public boundaries** (stated up front what you are not being given): no source code or implementation details; no credentials / customer information / internal system names; no reproducible experiment environment; **not reproducible**: the absolute numbers (basis in the "How far it goes" section below), specific deliverables and customer scenarios.

**Known limitations** (written here first, not in an appendix corner): multi-account isolation is an application-layer matter; a messaging channel requires the other party to have made contact first; some Android models have no system-level push; keeping a long task alive does not prove it is making progress.

**Who should not use this**: anyone who wants a chat assistant that works right after installation — this repository holds only a capability snapshot, not a runnable product; anyone building a multi-tenant or team-level agent platform — the gates and memory here are single-machine, single-person in form, with no tenant isolation; anyone who needs a compliance audit report or classified-protection / cryptography-assessment material — this repository gives no compliance conclusions and contains no audit evidence chain; anyone expecting the numbers to match their own environment — that set of figures comes from one specific machine and is not reproducible elsewhere.

## Who should use this

People who want a personal assistant that runs long-term and remembers context and rules across months; people already using an agent but stuck in "the rules keep getting longer, and the longer they get the less they are followed", who want to borrow the compaction and gate practices; people who have to explain to someone else "what this thing can do and where its boundaries are" and want a ready-made comparison table.

> Below: how far it goes (numbers and basis), self-owned public repositories, and the desensitization scope. Verification details — how to re-run the commands, how repository status is judged, how to read the evidence — are in [docs/AUDIT.md](docs/AUDIT.md).

## How far it goes

The two documents below answer only three things — **what it can do, to what degree, and where the boundaries are**; they do not describe implementation or process.

| Version | Document | Scale |
|---|---|---|
| Chinese (full) | [小青能力快照_20261028.md](小青能力快照_20261028.md) | 13 capability categories (chapters 5–17) · 272 entries (including 8 non-capability records) · 14 classes of known limitations |
| English (full) | [CAPABILITY-SNAPSHOT-EN-FULL.md](CAPABILITY-SNAPSHOT-EN-FULL.md) | 13 capability areas · about 272 entries · boundaries stated per row |

> The filename keeps the first-edition date `2026-10-28` (stable external links); both documents carry **the 4th edition, 2026-12-20**.

**Monthly usage (2026-10-28 basis; not reproducible after desensitization)**: in a single month, **8.65 billion (86.5 亿) tokens of input**, of which cache hits were **97.54%**.

**There are two completely different accounts here, which cannot be added together** (basis changes are recorded in `docs/CHANGELOG.md`):

1. **Cost savings from caching** (not one token fewer was sent — only the hit portion is billed at the cache price):
   `8650 × 97.54% ≈ 8437` (million tokens) → `8437 × $0.147 = $1,240` (off-peak) / `8437 × $0.294 = $2,481` (peak).
2. **Token volume saved by context compaction** (a different basis — a "volume", not a "price difference"): about **46 million (4,600 万) tokens per month**, which is **0.53%** of monthly total input;
   if those tokens had been billed at the miss price → `46 × $0.15–$0.30 = $6.9–$13.8/month`; if they would have been cache hits → `46 × $0.003–$0.006 = $0.14–$0.28/month`.
   **Which of the two applies depends on the situation; the public edition draws no conclusion.**

Unit prices (DeepSeek Flash official price list <https://api-docs.deepseek.com/quick_start/pricing>, price checked 2026-12-16): input miss $0.15/1M (off-peak) – $0.30/1M (peak),
input hit $0.003 (off-peak) – $0.006 (peak), peak = off-peak × 2. **The unit prices are replaceable and the arithmetic does not change**: swap the prices in the two expressions above and recompute.

A note on basis: these two sets of figures are the only absolute numbers in the whole repository, taken from the books of one specific production machine; the public edition does not include the raw books, and **they cannot be reproduced in this environment**.
**Do not read item 1 as "8437 million tokens were saved"** — those tokens were sent as usual; what was saved is the unit price.

## Self-owned public repositories

The following 10 repositories are this account's **full set of self-owned public repositories** (read live 2027-01-02); there is also 1 upstream fork ([hermes-agent-1](https://github.com/ohtokaah-sys/hermes-agent-1), used for pull requests to the upstream), not counted among the self-owned repositories. The status basis (active / archived / early implementation) and the re-run command are in [docs/AUDIT.md](docs/AUDIT.md).

| Repository | Contents | Where to start | Status |
|---|---|---|---|
| [hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure) | Context-engineering case study: how 239KB became 34KB, with figures and code excerpts | ← recommended entry point | active |
| [qing-plugins](https://github.com/ohtokaah-sys/qing-plugins) | Gateway-layer mechanical gate plugin set (9 packages: 3 interception, 2 retired, 4 advisory/reminder/observability; tests and CI included) | you want to see code | active |
| [gate-platform-selftest](https://github.com/ohtokaah-sys/gate-platform-selftest) | Self-test repository for gate-platform semantics (iteration 11 MU-17: PR-shaped probes) | you want to see the self-test fixture | active |
| [hermes-qing](https://github.com/ohtokaah-sys/hermes-qing) | Why it is designed this way: three propositions + 32 customization points | you want to see the judgement | active |
| [hermes-capability-forest](https://github.com/ohtokaah-sys/hermes-capability-forest) | Evidence layer of the capability map: each capability with enforcement rules / failure modes / portability / evidence (count as read live from that repo's `capabilities/CM-*.md`) | you want to see the boundaries | active |
| [ppt-master-kit](https://github.com/ohtokaah-sys/ppt-master-kit) | PPT design-DNA toolchain: extract / map / compare / redo | you want to see the toolchain | active |
| [knowledge-base](https://github.com/ohtokaah-sys/knowledge-base) | Methodology articles (release privacy audit, gate design, etc.) | you want to see the method | active |
| [ohtokaah-sys](https://github.com/ohtokaah-sys/ohtokaah-sys) | This repository: two capability snapshots | you want the whole picture | active |
| [dsh-plugins](https://github.com/ohtokaah-sys/dsh-plugins) | Session orchestration and memory-tiering plugins | early implementation | early implementation |
| [hermes-memory-architecture](https://github.com/ohtokaah-sys/hermes-memory-architecture) | Memory architecture notes: progressive-disclosure summary injection + constraint gating | you want to see memory | archived |

How this table was produced, how the status column is judged, and the `gh` re-run command are all in [docs/AUDIT.md](docs/AUDIT.md).

## Desensitization scope

> **Desensitization note**: this repository is the desensitized public edition of a personal AI working system's capability snapshot — it writes only "what was done and to what degree", not implementation details; it contains no credentials, no third-party personal information, no customer or internal system names.
> Public edition notice: this repository is a desensitized capability snapshot, not the system itself. No credentials, no third-party personal data, no customer scenarios.

**Account display name**: this account's GitHub display name is `yang`, which is an **account identifier** and outside this repository's desensitization scope (desensitization targets identifiable details in capability entries — family, customer, intranet, host, personal names and the like). Current and future commits use GitHub's noreply address (the literal address is intentionally not spelled out here, so a scanner does not read it as a credential surface); a small number of early or merge commits in history may contain a personal email address (history has not been rewritten).

Display-name scope: the account display name `yang` is an account identifier, not a personal name; it is outside this repository's redaction scope. Current and future commits use GitHub's noreply address (the literal address is intentionally not spelled out here, so a scanner does not read it as a credential surface); a small number of early or merge commits in history may contain a personal email address (history has not been rewritten).