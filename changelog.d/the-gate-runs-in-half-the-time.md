PATCH

**The repository's own checks finish in about half the time, and a test that hangs says which it is.** Nothing changes
for a project; this is the keel's CI. The suite now runs in six shards a platform instead of four, balanced on timings
re-read from a recent run (`scripts/test-durations.py`; half the test modules had never been timed). The captain
parity check runs as its own job alongside the shards, instead of after one of them. And each shard's tests run under
`scripts/watchdog.py`, which stops a stuck shard at 20 minutes and names the test it was stuck in. Before, the job hit
its 30-minute limit and was cancelled with no log at all. One last job, `all checks passed`, waits for all the
others, so the branch rules can require that one name however many shards there are.

**Catch-up:** nothing; it is the keel's own CI.
