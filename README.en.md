> Translation of the full README. Chinese source: README.md (authoritative).

# Capability snapshot

One person, on their own machine, in a daily-use system used by 6 people at home, has been running this gate and context-engineering setup for over a year; these repositories are the part of it that can be made public. No team review, no company resources, no external adoption — so there are no endorsements on offer here, only enforcement rules: every set of numbers comes with its command and its real output; run it yourself, and if it does not match, I am wrong.

## How to run it in 5 minutes (from a fresh clone to a result)

You do not need to read the two documents below first: each of the three public repositories has one command that goes from a fresh clone to a result, all within 5 minutes.

All three commands were actually run one by one from an **empty directory** on **2026-12-15** on this machine (Linux + bash + python3, system packages only); the "expected output" below is the real output from that run, not design intent.

### 1. Mechanical gate self-check · qing-plugins

6 gate self-checks; the enforcement rules live in the repository, not in the docs; the last section prints `SUMMARY`.

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && bash quickstart/check.sh
```

Expected output (includes): `SUMMARY pass=6 fail=0 total=6`, RC=0. The final line is the probe's own self-check: `PROBE 期望比对有效（expected 改错 ⇒ RC=1，BLOCK → 不一致）`.

### 2. Whole-repository CI summary · qing-plugins

One command prints the results of **all current** checks (count as printed by the command); stdout is a single JSON block (structured, directly machine-readable).

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && python3 tools/ci_entry.py --json
```

Expected tail: `"summary": {"fail": 0, "skip": 0}, "rc": 0, "partial": false}`, RC=0; **the count is not pinned** (`tools/ci_entry.py --json` reads `total` as printed by the command — adding a check should not make this line stale).

### 3. Run the capability evidence · hermes-capability-forest

`examples/cm01` is a runnable fixture for "gate enforcement rules": 10 accept/reject pairs plus 1 fail-closed probe (point the decision at a nonexistent rules-table path for a read-only command — it must block, never fail open).

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/hermes-capability-forest && cd hermes-capability-forest && bash examples/cm01/run.sh
```

Expected final line: `SUMMARY cm01 pass=11 fail=0 of 11`, RC=0.

## What do you want to see

| What do you want to see | One-line answer | Where to look |
|---|---|---|
| What this actually is | Mechanical gates at the gateway hook layer plus context-engineering practice, running on a real personal system | "What this is" on this page |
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

> **Desensitization note**: this repository is the desensitized public edition of a personal AI working system's capability snapshot — it writes only "what was done and to what degree", not implementation details; it contains no credentials, no third-party personal information, no customer or internal system names.
> Public edition notice: this repository is a desensitized capability snapshot, not the system itself. No credentials, no third-party personal data, no customer scenarios.

## What this is

An always-on AI working system: it reads materials, produces finished deliverables, keeps notes across months, and does its own work on schedule.

**What problem it solves**: it answers "what this thing can do now, what it cannot do, and where the boundaries are" — without reading the implementation and without trusting self-assessment; every capability points back to something it has actually done.

**How to read the evidence**: every capability carries "what counts as success / what makes it fail" and states how strong the evidence is; the parts it cannot do are written out as limitations, not tucked into an appendix.

## What it can do

The two documents below answer only three things — **what it can do, to what degree, and where the boundaries are**; they do not describe implementation or process.

| Version | Document | Scale |
|---|---|---|
| Chinese (full) | [小青能力快照_20261028.md](小青能力快照_20261028.md) | 17 capability categories · about 270 entries · 14 classes of known limitations |
| English (full) | [CAPABILITY-SNAPSHOT-EN-FULL.md](CAPABILITY-SNAPSHOT-EN-FULL.md) | 17 areas · about 270 entries · boundaries stated per row |

**To what degree (2026-10-28 basis; not reproducible after desensitization)**: in a single month, **8.65 billion (86.5 亿) tokens of input**, of which cache hits were **97.54%**.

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

## What it cannot do

> **Public boundaries** (stated up front what you are not being given): no source code or implementation details; no credentials / customer information / internal system names; no reproducible experiment environment; **not reproducible**: the absolute numbers (per the basis in the previous section), specific deliverables and customer scenarios.

**Known limitations** (written here first, not in an appendix corner): multi-account isolation is an application-layer matter; a messaging channel requires the other party to have made contact first; some Android models have no system-level push; keeping a long task alive does not prove it is making progress.

**Who should not use this**: anyone who wants a chat assistant that works right after installation — this repository holds only a capability snapshot, not a runnable product; anyone building a multi-tenant or team-level agent platform — the gates and memory here are single-machine, single-person in form, with no tenant isolation; anyone who needs a compliance audit report or classified-protection / cryptography-assessment material — this repository gives no compliance conclusions and contains no audit evidence chain; anyone expecting the numbers to match their own environment — that set of figures comes from one specific machine and is not reproducible elsewhere.

## Who should use this

People who want a personal assistant that runs long-term and remembers context and rules across months; people already using an agent but stuck in "the rules keep getting longer, and the longer they get the less they are followed", who want to borrow the compaction and gate practices; people who have to explain to someone else "what this thing can do and where its boundaries are" and want a ready-made comparison table.

## Where the evidence is

The following 9 repositories are this account's **full set of public repositories** right now (`gh repo list ohtokaah-sys --visibility public`, read live, 2026-12-15). There are only three status values, fixed here: **active** = still has commits in 2026-12 and its README does not declare retirement; **archived** = GitHub `archived=true` (kept read-only); **early implementation** = described as early in this repository's earlier table, not updated since. What cannot be determined is not guessed — this table has 9 rows and no "unmarked" entries.

| Repository | Contents | Where to start | Status |
|---|---|---|---|
| [hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure) | Context-engineering case study: how 239KB became 34KB, with figures and code excerpts | ← recommended entry point | active |
| [qing-plugins](https://github.com/ohtokaah-sys/qing-plugins) | Gateway-layer mechanical gate plugin set (9 packages: 3 interception, 2 retired, 4 advisory/reminder/observability; tests and CI included) | you want to see code | active |
| [hermes-qing](https://github.com/ohtokaah-sys/hermes-qing) | Why it is designed this way: three propositions + 32 customization points | you want to see the judgement | active |
| [hermes-capability-forest](https://github.com/ohtokaah-sys/hermes-capability-forest) | Evidence layer of the capability map: 46 capabilities, each with enforcement rules / failure modes / portability / evidence | you want to see the boundaries | active |
| [ppt-master-kit](https://github.com/ohtokaah-sys/ppt-master-kit) | PPT design-DNA toolchain: extract / map / compare / redo | you want to see the toolchain | active |
| [knowledge-base](https://github.com/ohtokaah-sys/knowledge-base) | Methodology articles (release privacy audit, gate design, etc.) | you want to see the method | active |
| [ohtokaah-sys](https://github.com/ohtokaah-sys/ohtokaah-sys) | This repository: two capability snapshots | you want the whole picture | active |
| [dsh-plugins](https://github.com/ohtokaah-sys/dsh-plugins) | Session orchestration and memory-tiering plugins | early implementation | early implementation |
| [hermes-memory-architecture](https://github.com/ohtokaah-sys/hermes-memory-architecture) | Memory architecture notes: progressive-disclosure summary injection + constraint gating | you want to see memory | archived |

You can re-run how the table above was produced yourself (this machine runs `gh 2.45.0`, measured 2026-12-15):

```bash
gh repo list ohtokaah-sys --visibility public --limit 100 | wc -l
# → 9
```

Real output (repository-name column only; order matches what gh returned):

```
ohtokaah-sys/qing-plugins
ohtokaah-sys/hermes-capability-forest
ohtokaah-sys/hermes-qing
ohtokaah-sys/ohtokaah-sys
ohtokaah-sys/ppt-master-kit
ohtokaah-sys/hermes-progressive-disclosure
ohtokaah-sys/knowledge-base
ohtokaah-sys/dsh-plugins
ohtokaah-sys/hermes-memory-architecture
```

**Version prerequisite**: `--visibility` has been supported since **gh 2.28** (before 2.28 the parameter did not exist; the old tutorials' bare boolean flag `public` form is deprecated and prints a deprecation warning); copying the old tutorials will get you a warning or a failure — `--visibility public` is the form to use.

The 9 earlier single-plugin repositories have been merged into `qing-plugins` (under `packages/`); the original repositories are all kept **private + archived** (including `hermes-plugin-system_prompt_stability` — not deleted, only archived, and unreachable for anonymous access), and are no longer maintained externally.

## Desensitization scope

**Account display name**: this account's GitHub display name is `yang`, which is an **account identifier** and outside this repository's desensitization scope (desensitization targets identifiable details in capability entries — family, customer, intranet, host, personal names and the like). All commits are now authored as `ohtok@users.noreply.github.com`; no real email address appears.

Display-name scope: the account display name `yang` is an account identifier, not a personal name; it is outside this repository's redaction scope. All commits are authored with `ohtok@users.noreply.github.com`; no real email address appears.
