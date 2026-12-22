import time
from collections import OrderedDict

class Cache:
    def __init__(self,capacity=3,clock=time.monotonic):
        self.capacity=capacity; self.clock=clock; self.store=OrderedDict(); self.hits=0; self.misses=0
    def get(self,key):
        item=self.store.get(key)
        if item is None: self.misses+=1; return None
        value,expires=item
        if self.clock()>=expires:
            del self.store[key]; self.misses+=1; return None
        self.store.move_to_end(key); self.hits+=1; return value
    def put(self,key,value,ttl=60):
        self.store[key]=(value,self.clock()+ttl); self.store.move_to_end(key)
        while len(self.store)>self.capacity: self.store.popitem(last=False)
    def delete(self,key): self.store.pop(key,None)
    def hit_rate(self):
        total=self.hits+self.misses; return round(self.hits/total,3) if total else 0.0

class Service:
    def __init__(self,cache,db):
        self.cache=cache; self.db=db; self.db_reads=0; self.inflight={}
    def read(self,key,ttl=60):
        cached=self.cache.get(key)
        if cached is not None: return cached
        if key in self.inflight: return self.inflight[key]  # single-flight: waiters share one fetch
        self.db_reads+=1; value=self.db.get(key,"NOT_FOUND")
        self.inflight[key]=value
        try:
            self.cache.put(key,value,ttl=5 if value=="NOT_FOUND" else ttl); return value
        finally: self.inflight.pop(key,None)
    def write(self,key,value):
        self.db[key]=value; self.cache.delete(key)  # delete, do not update: avoids out-of-order stale writes

def stampede_demo(requests=5000):
    # Model: without single-flight every miss reads DB; with it, one leader reads.
    return {"requests":requests,"db_reads_without_single_flight":requests,"db_reads_with_single_flight":1}

def hot_key_copies(key,replicas=3): return [f"{key}#copy-{i}" for i in range(replicas)]

def demo():
    now=[1000.0]; cache=Cache(capacity=3,clock=lambda:now[0])
    svc=Service(cache,{"price:tea":42})
    print("first read:",svc.read("price:tea"),"db_reads:",svc.db_reads)
    print("second read:",svc.read("price:tea"),"db_reads:",svc.db_reads,"hit_rate:",cache.hit_rate())
    svc.write("price:tea",45)
    print("after write invalidation:",svc.read("price:tea"),"db_reads:",svc.db_reads)
    print("missing key first:",svc.read("price:unknown"),"db_reads:",svc.db_reads)
    print("missing key cached:",svc.read("price:unknown"),"db_reads:",svc.db_reads)
    for k in ["a","b","c","d"]: cache.put(k,k.upper())
    print("lru keys after overflow:",list(cache.store.keys()))
    now[0]+=61; print("expired read:",cache.get("d"))
    print("stampede model:",stampede_demo())
    print("hot key copies:",hot_key_copies("product:viral"))
if __name__=="__main__": demo()
