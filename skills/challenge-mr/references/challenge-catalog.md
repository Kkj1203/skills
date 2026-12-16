# Challenge catalog

Concerns that implementations commonly miss. Run a section only when its **Applies when** matches the change. Each bullet is a question to ask of the code — raise it only with `file:line` evidence.

## Contents
1. Idempotency and retries
2. Concurrency and race conditions
3. Partial failure and transactions
4. External calls (timeouts, rate limits, cost)
5. Async and messaging
6. Data and schema migrations
7. Contract compatibility
8. Security and privacy
9. Error handling and observability
10. Performance and scale
11. Resource lifecycle
12. Caching
13. Time, dates and locale
14. Config, feature flags and rollout
15. Tests
16. Docs and agent docs

## 1. Idempotency and retries
**Applies when:** webhook/event handler, queue consumer, payment or other money movement, any endpoint a client or proxy may retry, job that can re-run.
- What happens if this runs twice with the same input? Is there a dedupe key, a unique constraint, or an upsert?
- Does a retry repeat a side effect (charge, email, SMS, external write)?
- Does the client get the same response on a retry, or an error?
- Is a "check then act" sequence safe on re-run, or does it double-apply?

## 2. Concurrency and race conditions
**Applies when:** shared mutable state, read-modify-write on DB rows or counters, threads/async tasks, multiple replicas or workers, file writes.
- Can two requests interleave between the read and the write? Is there a lock, a transaction with the right isolation, or an atomic update?
- Is module-level or global state mutated per request?
- Are per-process limits (semaphores, in-memory caches, rate limiters) correct when there are several processes or replicas?
- Can an async task outlive the request or object it uses?

## 3. Partial failure and transactions
**Applies when:** several writes in one operation, a DB write plus an external call, multi-step workflows.
- If step 2 fails after step 1 succeeded, what state is left? Is there a transaction, a compensation, or an outbox?
- Is an external call made inside a DB transaction (holds locks while waiting on the network)?
- Is the failure visible to the caller, or swallowed?

## 4. External calls (timeouts, rate limits, cost)
**Applies when:** HTTP/RPC calls, third-party or paid APIs, DNS, file downloads.
- Is there a timeout on every call (connect and read)? What is the total deadline?
- Are retries bounded, with backoff? Do they retry non-idempotent requests?
- Does it handle 429 and 5xx differently from 4xx?
- What does it cost per call, and can a loop or retry multiply that cost?
- Is the response size bounded? Is the URL user-controlled (SSRF)?

## 5. Async and messaging
**Applies when:** queues, topics, event buses, background jobs, cron.
- Is delivery at-least-once? Then see section 1.
- Does order matter, and is it guaranteed?
- What happens to a message that always fails (poison message)? Is there a dead-letter path and an alert?
- Can two schedulers run the same cron job at once?

## 6. Data and schema migrations
**Applies when:** schema changes, data backfills, new required fields, index changes.
- Does the old code still work against the new schema during deploy (and the new code against the old)?
- Does adding a NOT NULL column or a default lock or rewrite a large table?
- Is there a backfill for existing rows? Is it batched and resumable?
- Can the migration be rolled back? Is data lost on rollback?

## 7. Contract compatibility
**Applies when:** public API, JSON/event schema, shared library interface, CLI flags, config keys, DB columns read by other services.
- Is this a breaking change for existing consumers? Removed or renamed field, changed type, new required input?
- Are hand-synced copies (models vs schema files, client vs server) both updated?
- Is a version bump or a deprecation path needed?

## 8. Security and privacy
**Applies when:** auth, permissions, user input, file paths, URLs, secrets, logging of user data.
- Is authorization checked on the server for this action and this object (not just authentication)?
- Is user input validated and safely used (SQL, shell, paths, templates, URLs)?
- Are secrets read from config and never logged, returned or committed?
- Is personal data logged, cached or sent to a third party?

## 9. Error handling and observability
**Applies when:** any non-trivial logic, especially new failure modes.
- Are errors swallowed (`except: pass`, empty catch, silent default)? Would an on-call engineer ever see this failure?
- Do logs carry enough context (ids, correlation id) without leaking secrets or personal data?
- Is there a metric or alert for the new failure mode?
- Does a fallback hide a real outage behind a "success"?

## 10. Performance and scale
**Applies when:** loops over DB or network calls, list endpoints, large inputs, hot paths.
- Is there an N+1 query or a call per item inside a loop?
- Are queries and list endpoints bounded and paginated?
- Is memory bounded for large inputs (streaming vs loading everything)?
- Is there an index for the new query pattern?

## 11. Resource lifecycle
**Applies when:** clients, connections, files, threads, temp files, subprocesses.
- Is every client, connection and file closed, including on error paths?
- Is a client created per call where a shared one is expected?
- Are thread pools and temp files bounded and cleaned up?

## 12. Caching
**Applies when:** new or changed caches, memoisation, CDN or HTTP cache headers.
- When is the cache invalidated? Can a user see stale or another user's data?
- What happens when many requests miss at once (stampede)?
- Is a failure cached as if it were a success?

## 13. Time, dates and locale
**Applies when:** timestamps, schedules, expiry, durations, date parsing, currency, text handling.
- Are times stored and compared in UTC? What happens across DST changes?
- Does the logic depend on the server clock or timezone?
- Are durations and expiries computed correctly at boundaries (end of month, leap day)?
- Are encoding, rounding and currency precision handled?

## 14. Config, feature flags and rollout
**Applies when:** new config keys, env vars, flags, defaults, deploy changes.
- Is the new config documented and set in every environment (including deploy manifests)?
- Is the default safe if the value is missing?
- Can the change be turned off or rolled back without a deploy?
- Is config read at import time, so a change needs a restart?

## 15. Tests
**Applies when:** any behaviour change.
- Is the failure path tested, not just the happy path (timeout, retry, duplicate, invalid input, partial failure)?
- Would the test fail if the new logic were removed or inverted?
- Do mocks hide the real behaviour being changed (e.g. the mock always succeeds)?
- Do tests touch the network, real paid APIs, shared state or wall-clock time?

## 16. Docs and agent docs
**Applies when:** new commands, config, landmines, conventions, or changed behaviour.
- Do README, CLAUDE.md or runbooks need an update (new env var, new command, new landmine)?
- Does the change contradict a documented convention or landmine in CLAUDE.md?
- Does it resolve or affect an entry in `docs/OPEN_QUESTIONS.md`?
