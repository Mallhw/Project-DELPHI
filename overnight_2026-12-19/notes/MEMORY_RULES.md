# Shared-machine rules (added 01:10, 19 Dec)
48 GB Mac; the LLM server needs about 24 GB, so all pilots together get about 14 GB.
- Each pilot: at most 2 worker processes and 3 GB TOTAL (language models: 5 GB).
- No large caches per worker (lru_cache on audio multiplied by workers was the problem). Read one parquet row group at a time; load only needed columns; free arrays.
- Before a heavy step run `sysctl vm.swapusage` and `memory_pressure | tail -1`; wait if free is under 20%.
- Stop only processes you started.
