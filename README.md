# Caching and When Caches Go Wrong Lab

By Aventure Cloud

Offline lab: cache-aside, TTL, delete-on-write invalidation, LRU eviction, stampede single-flight, negative caching and hot-key copies.

## Run (offline, standard library only)

```bash
python3 src/demo.py
python3 eval_gate.py
~/.local/bin/uv run --with pytest python -m pytest -q
```

## Real output

Demo (`python3 src/demo.py`):

```text
first read: 42 db_reads: 1
second read: 42 db_reads: 1 hit_rate: 0.5
after write invalidation: 45 db_reads: 2
missing key first: NOT_FOUND db_reads: 3
missing key cached: NOT_FOUND db_reads: 3
lru keys after overflow: ['b', 'c', 'd']
expired read: None
stampede model: {'requests': 5000, 'db_reads_without_single_flight': 5000, 'db_reads_with_single_flight': 1}
hot key copies: ['product:viral#copy-0', 'product:viral#copy-1', 'product:viral#copy-2']
```

Evaluation gate (`python3 eval_gate.py`):

```text
rejected bypass: stale price not served after write
rejected bypass: penetration stopped by negative cache
EVAL GATE PASS: invalidation and penetration guardrails hold
```

## Honest limits

Five cache layers, cache-aside/write-through/write-behind/refresh-ahead, TTL plus delete-on-change, LRU/LFU, stampede, penetration, hot key, cache-as-dependency risk. Single-process model; distributed cache races need real infrastructure to prove. This lab is a teaching model, not a production system. No cloud resources were created and nothing was deployed.

## Licence

MIT. See LICENSE.
