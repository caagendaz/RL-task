#!/usr/bin/env python3
"""Grade one submission. Usage: grade.py <answers.json> <folder holding key.json and spec.json>
key.json maps id -> published value. spec.json maps id -> {"type": "rel"|"abs", "tol": number}:
  rel  passes when |answer - key| <= tol * |key|
  abs  passes when |answer - key| <= tol
Prints one JSON object. `status` is one of:
  scored           a score in [0, 1] was computed (a missing or unreadable submission scores 0)
  generator_error  the key or spec is unusable; no score
  evaluator_error  the grader itself failed; no score"""
import sys, json, math, os

def check_task(key, spec):
    if not key or set(key) != set(spec):
        return "key and spec ids differ or are empty"
    for i, s in spec.items():
        v = key[i]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            return f"key value for {i} is not a finite number"
        t = s.get("tol")
        if s.get("type") not in ("rel", "abs") or isinstance(t, bool) or not isinstance(t, (int, float)) or not (t > 0):
            return f"spec for {i} is malformed"
        if s["type"] == "rel" and v == 0:
            return f"relative tolerance on a zero key value for {i}"
    return None

def item_ok(x, v, s):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        return False
    lim = s["tol"] * abs(v) if s["type"] == "rel" else s["tol"]
    return abs(x - v) <= lim * (1 + 1e-9)

def main(ans_path, task_dir):
    try:
        key = json.load(open(os.path.join(task_dir, "key.json"))); spec = json.load(open(os.path.join(task_dir, "spec.json")))
    except Exception as e:
        return dict(status="generator_error", detail=f"cannot read key or spec: {e}")
    err = check_task(key, spec)
    if err:
        return dict(status="generator_error", detail=err)
    try:
        ans = json.load(open(ans_path))
        if not isinstance(ans, dict): raise ValueError("answers.json is not an object")
        sub = "read"
    except Exception as e:
        ans, sub = {}, f"no usable submission: {type(e).__name__}"
    items = {i: (item_ok(ans[i], key[i], spec[i]) if i in ans else False) for i in sorted(key)}
    return dict(status="scored", score=sum(items.values()) / len(items), passed=sum(items.values()), total=len(items), submission=sub,
                answered=sum(i in ans for i in key), wrong=sorted(i for i, ok in items.items() if not ok))

if __name__ == "__main__":
    try:
        out = main(sys.argv[1], sys.argv[2])
    except Exception as e:  # never turn a grader fault into a score
        out = dict(status="evaluator_error", detail=f"{type(e).__name__}: {e}")
    print(json.dumps(out))
