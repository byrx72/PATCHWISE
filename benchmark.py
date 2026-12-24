"""Time comparison only. Use synthetic cases and print measured results as CSV."""
from statistics import median
from time import perf_counter_ns
from math import ceil

from gate import compare, normalize
from engine.policy import load_policy


def run():
    policy = load_policy()
    print("unique_findings,rounds,median_ms,p95_ms")
    for size in (100, 500, 2000):
        items = [dict(package="demo", version="1", severity="HIGH",
                      advisory=f"DEMO-{i:04d}", ecosystem="npm", target="package-lock.json")
                 for i in range(size)]
        old = normalize(dict(scope="bench", findings=items[:size // 2]))
        new = normalize(dict(scope="bench", findings=items))
        assert len(compare(old, new, policy)["blockers"]) == size // 2
        times = []
        for _ in range(30):
            start = perf_counter_ns()
            compare(old, new, policy)
            times.append((perf_counter_ns() - start) / 1_000_000)
        p95 = sorted(times)[ceil(0.95 * len(times)) - 1]
        print(f"{size},{len(times)},{median(times):.4f},{p95:.4f}")


if __name__ == "__main__":
    run()
