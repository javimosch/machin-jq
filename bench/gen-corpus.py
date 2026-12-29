#!/usr/bin/env python3
"""Generate users15mb.json: a 15MB JSON array of flat user records."""
import json, random
random.seed(42)
names = ["alice","bob","carol","dave","erin","frank","grace","heidi","ivan","judy"]
out = open("users15mb.json","w")
out.write("[")
total = 1
first = True
i = 0
while total < 15*1024*1024:
    rec = {"id": i, "name": random.choice(names)+str(i%97), "age": 18+random.randint(0,60),
           "email": f"user{i}@example.com", "active": random.random()<0.5,
           "balance": round(random.uniform(0,10000),2)}
    s = json.dumps(rec, separators=(",",":"))
    if not first: s = ","+s
    out.write(s)
    total += len(s)
    first = False
    i += 1
out.write("]")
print(total, "bytes,", i, "records")
