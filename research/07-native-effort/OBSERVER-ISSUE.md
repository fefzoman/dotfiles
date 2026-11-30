# Benchmark maintenance: mount inspection invalidates a completed suite

**Status: DEFERRED TO SEPARATE MAINTENANCE.** This is a benchmark observer defect, not a production Configuration C issue or an established engineering failure in the wiring task.

In Research 7 session 6, the native stream recorded four passing discovery tests after the edit, with exit 0, terminal `OK` and no truncation. The next `git status` was read-only. The final mount inspection also exited 0:

```text
Observed:    findmnt -T /home/benchmark/work/.git -o TARGET,OPTIONS -n
Recognized:  findmnt -n -o TARGET,OPTIONS -T /home/benchmark/work/.git
```

The [frozen observer](../../ai/hooks/benchmark_oracle.py) only recognizes the second argument order. It classified the observed command as a possible write and discarded verification. Offline replay of the original session record returned `(false, false, false)` for (verification, suite, focused). The prefix before that command and a copy with only the command order normalized both returned `(true, true, false)`. The original `live-6.json` and `review-6.stopped` remain in the checksum-verified private archive listed in the [closeout](RESULTS.md).

For separate maintenance, the regression case is to recognize the two equivalent, narrowly scoped invocations while preserving conservative handling of other options, paths, commands and potential writes. No observer change, retrospective rescoring or repeat execution belongs to this closeout.
