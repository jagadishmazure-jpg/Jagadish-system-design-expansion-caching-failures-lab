import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'src'))
from cache_lab import *
now=[0.0]; c=Cache(3,clock=lambda:now[0]); s=Service(c,{"price":10})
assert s.read("price")==10
s.write("price",12)
# bypass attempt: stale cached price must not survive a write
assert s.read("price")==12, "stale value bypassed invalidation"
print("rejected bypass: stale price not served after write")
# bypass attempt: repeated missing keys must not penetrate to DB every time
before=s.db_reads
for _ in range(20): s.read("missing")
assert s.db_reads==before+1
print("rejected bypass: penetration stopped by negative cache")
print("EVAL GATE PASS: invalidation and penetration guardrails hold")
