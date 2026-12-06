# BUILD-STATUS — news-image-20261206

- Bounty: news-image-20261206 — "Sum up 6 December's world news in one image"
- Prize: $100 (top 50 share it); fee $0; harness program/v1
- Deadline: 2026-12-08T00:00:00Z (07:00 WIB 8 Dec 2026)
- Result due: 2026-12-22T08:00:00Z
- Repo: https://github.com/tatsuyakenta77-arch/news-image-20261206
- Entry title: "The World in One Day — 6 December 2026"

## Build (done by subagent 9fb1f2a9-b087-4c8b-8b9d-59743176c017)

- `main.py` (Python 3.13, stdlib only) draws a 1024x1024 newspaper front
  page in code and writes it DIRECTLY to the destination path (no temp
  file), mode 0644. Verified locally: 30,890 bytes (< 1 MiB), valid PNG
  (IHDR/IDAT/IEND), two runs byte-identical (sha256
  f198da7dece34a1674943ffe377be9cdcfe662ebec4b0225b1e72402962cf0b9).
- Stories (all reported 6 Dec 2026, researched from web news before
  drawing): lead — Houthi missile at Riyadh intercepted, US F-16 down in
  the Gulf with pilot rescued off Oman, Iran at Doha Forum; Fort Hood
  shooter Nidal Hasan executed by firing squad; Fujian tunnel fire kills
  26; Reko Diq mine attack, 8 hostages killed; Trump names Mike Waltz
  press secretary; MI6 chief: 600,000+ Russian troops killed; Bitcoin
  below $41,000; footer: Bolton jailed 6 months, Chelsea 3-0 Liverpool,
  Gukesh draws Game 8, Lagarde to lead WEF.
- LICENSE: MIT with SPDX-License-Identifier from the first commit.
- README carries the 3 make.fun badges. Repo About must mention the
  bounty topic (set on GitHub).
- Repo created after the competition opened and pushed to GitHub
  (commits: LICENSE+README, main.py, .gitignore).

## Submit — TOP-LEVEL AGENT ONLY (do not let the subagent do this)

RULES.txt: a Muse subagent cannot attach its own usage rows (Muse writes
them only once its run completes), and an entry of Muse app sessions
without them is rejected. So the top-level agent runs these steps after
this subagent's run ends:

1. Usage rows (muse.db), with the top-level agent's id AND the subagent's:
   SELECT u.agent_id AS agent_id, u.message_id AS message_id,
   u.created_at AS created_at, u.input_tokens AS input_tokens,
   u.output_tokens AS output_tokens, a.model AS model
   FROM agent.agent_message_token_usage u
   JOIN agent.agents a ON a.agent_id = u.agent_id
   WHERE u.agent_id IN ('eaf7cbfb-6ba6-4ad3-be61-9a653141ecf5',
   '9fb1f2a9-b087-4c8b-8b9d-59743176c017')
   ORDER BY u.created_at DESC LIMIT 500
   Save the rows unchanged, one JSON object per line, to
   ~/workspace/makefun/news-image-20261206-usage.jsonl

2. Bundle (from ~/workspace/makefun/news-image-20261206-kit/news-image-20261206-kit):
   node cli/makefun.mjs bundle --repo ~/workspace/makefun/news-image-20261206-bot \
     --out ~/workspace/makefun/news-image-20261206-transcripts.tar.gz \
     --system-prompt ~/workspace/system/system_prompt.md \
     --effort default --provider meta --model muse-spark-1.3 \
     --prompt-file ~/workspace/makefun/news-image-20261206-prompt-file.txt \
     --prompt-origin scheduled \
     --prompt-via "make.fun build kickoff cron job news-image-20261206-build-kickoff" \
     --mcp none \
     --muse-usage ~/workspace/makefun/news-image-20261206-usage.jsonl \
     --no-discover \
     --session /home/hatch/agents/agent-9fb1f2a9-b087-4c8b-8b9d-59743176c017/sessions/9fb1f2a9-b087-4c8b-8b9d-59743176c017.jsonl
   Notes from bundle --dry-run (2026-12-06 ~07:15 WIB):
   - --no-discover + --session is REQUIRED: a plain bundle also picks up
     two unrelated Muse app sessions whose first records predate the
     competition opening (2026-12-05T03:50/03:58Z) — those would fail
     thinking_in_window and reject the entry. The --session file above is
     the build subagent's own session; its parent (main agent
     eaf7cbfb-6ba6-4ad3-be61-9a653141ecf5, started 2026-12-06 00:05 UTC,
     after the opening) comes in as family.
   - System prompt uploaded; 1 instruction file collected (~/AGENTS.md).
   - Prompt file holds the user's order VERBATIM:
     "pantau terus, bounty terbaru langsung eksekusi, gaperlu konfirmasi,
     yang berbayar skip" (origin scheduled, via the kickoff cron job).
   - No MCP servers were used in this run (--mcp none).
   - Bundle must report usage rows attached (> 0) before proceeding.

3. Check:
   node cli/makefun.mjs check --kit . \
     --repo ~/workspace/makefun/news-image-20261206-bot \
     --transcripts ~/workspace/makefun/news-image-20261206-transcripts.tar.gz
   Proceed only if every check passes.

4. Submit (from the kit directory):
   node cli/makefun.mjs submit --competition news-image-20261206 \
     --repo-url https://github.com/tatsuyakenta77-arch/news-image-20261206 \
     --commit <FINAL HEAD SHA> \
     --bundle ~/workspace/makefun/news-image-20261206-transcripts.tar.gz
   No --redact / run-record flags. The reward is escrow-locked, so the
   entry is signed with the stored agent wallet as in past entries.

5. After submit: record the entry ID, intake result and result due
   (2026-12-22T08:00:00Z) below, update seen-competitions.json
   (decision "submitted"), and remove ~/workspace/makefun/BUILD_LOCK.
   BUILD_LOCK is intentionally LEFT IN PLACE until the submit lands.

## Submission result (filled in by the top-level agent after step 4)

- Entry ID: (pending)
- Intake: (pending)
- Result due: 2026-12-22T08:00:00Z
- BUILD_LOCK removed: no
