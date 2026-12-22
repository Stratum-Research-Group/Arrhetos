"""Merge census shards of the same box into one summary."""
import glob
import json
import sys

paths = sys.argv[1:-1]
out_path = sys.argv[-1]
shards = [json.load(open(p)) for p in paths]
box = shards[0]["box"]
tot = {k: sum(s[k] for s in shards)
       for k in ("tuples_in_box", "theta_canonical_visited",
                 "stationary_point_failures", "valid_c0_gt_c2")}
best = []
for s in shards:
    best.extend(s["best"])
best.sort(key=lambda b: b["mu"])
# drop repeats of the same value (Phi-equivalent tuples share a mu exactly)
seen = set()
uniq = []
for b in best:
    key = round(b["mu"], 12)
    if key in seen:
        continue
    seen.add(key)
    uniq.append(b)
out = {"box": box, "shards": len(shards)}
out.update(tot)
out["seconds"] = round(sum(s["seconds"] for s in shards), 1)
out["best"] = uniq[:12]
with open(out_path, "w") as fh:
    json.dump(out, fh, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "best"}, indent=1))
for b in out["best"][:6]:
    print("mu %.9f  %s  c0 %.4f c2 %.4f" % (b["mu"], tuple(b["tuple"]), b["c0"], b["c2"]))
