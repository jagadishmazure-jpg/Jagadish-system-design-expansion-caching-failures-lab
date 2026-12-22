from cache_lab import *
def make():
    now=[0.0]; c=Cache(3,clock=lambda:now[0]); return now,c,Service(c,{"k":1})
def test_cache_aside_hit_avoids_db():
    _,_,s=make(); assert s.read("k")==1; assert s.read("k")==1; assert s.db_reads==1
def test_write_deletes_stale_copy():
    _,_,s=make(); s.read("k"); s.write("k",2); assert s.read("k")==2
def test_negative_cache_blocks_penetration():
    _,_,s=make(); assert s.read("nope")=="NOT_FOUND"; assert s.read("nope")=="NOT_FOUND"; assert s.db_reads==1
def test_ttl_expiry():
    now,c,_=make(); c.put("x",9,ttl=10); now[0]=11; assert c.get("x") is None
def test_lru_eviction():
    c=Cache(2); c.put("a",1); c.put("b",2); c.get("a"); c.put("c",3)
    assert list(c.store.keys())==["a","c"]
def test_stampede_model():
    assert stampede_demo(100)["db_reads_with_single_flight"]==1
def test_hot_key_copies_distinct():
    assert len(set(hot_key_copies("k",4)))==4
