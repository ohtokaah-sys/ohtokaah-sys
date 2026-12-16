> Translation of the first screen only. Chinese source: README.md (authoritative).

> Chinese original: README.md.

# Capability snapshot

One person, on their own machine, in a daily-use system serving six people at home, has been running this gate and context-engineering setup for over a year; these repositories are the part of it that can be made public. No team review, no company resources, no external adoption — so there are no endorsements here, only enforcement rules: every set of numbers comes with its command and its real output; run it yourself, and if it does not match, I am wrong.

## Run it in 5 minutes (from a fresh clone to a result)

You do not need to read the two documents below first: each of the three public repositories has one command that takes you from a fresh clone to a result, all within 5 minutes.

All three commands were run one by one from an **empty directory** on **2026-12-15** on this machine (Linux + bash + python3, system packages only); the "expected output" below is the real output at the time, not design intent.

### 1. Gate self-check · qing-plugins

Six gate self-checks; the enforcement rules live in the repository, not in the docs; the end prints `SUMMARY`.

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && bash quickstart/check.sh
```

Expected output (includes): `SUMMARY pass=6 fail=0 total=6`, RC=0. The final line is a probe self-check: `PROBE 期望比对有效（expected 改错 ⇒ RC=1，BLOCK → 不一致）`.

### 2. Whole-repo CI summary · qing-plugins

One command prints the results of **all current** checks (count as printed by the command); stdout is a single JSON block (structured, directly machine-readable).

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && python3 tools/ci_entry.py --json
```

Expected tail: `"summary": {"fail": 0, "skip": 0}, "rc": 0, "partial": false}`, RC=0; **the count is not pinned** (`tools/ci_entry.py --json` reads `total` as printed by the command — adding a check should not make this line stale).

### 3. Run the capability evidence · hermes-capability-forest

`examples/cm01` is a runnable fixture for "gate enforcement rules": ten accept/reject pairs plus one fail-closed probe (point an enforcement check at a nonexistent rules-table path for a read-only command — it must block, never fail open).

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/hermes-capability-forest && cd hermes-capability-forest && bash examples/cm01/run.sh
```

Expected final line: `SUMMARY cm01 pass=11 fail=0 of 11`, RC=0.

## What do you want to see

| What do you want to see | One-line answer | Where to look |
|---|---|---|
| What this actually is | Mechanical gates at the gateway hook layer plus context-engineering practice, running on a real personal system | "What this is" on this page |
| Can it plug into my stack | It binds to the Hermes hook protocol; switching frameworks means rewriting the integration layer — cost and decoupling route are in the qing-plugins README | that "Binding and migration" section |
| Taking over / troubleshooting | One command; on a bug, clone `qing-plugins` first; dependency relations in a one-line diagram | command blocks on this page / dependency diagram |
| Is this method worth borrowing | Borrow the enforcement-rules / evidence / fail-closed practices, not these specific rules | the methodology page in `hermes-qing` |
