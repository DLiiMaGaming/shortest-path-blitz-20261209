import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def main():
    in_dir = os.environ.get("MF_INPUT", "/input")
    out_dir = os.environ.get("MF_OUTPUT", "/output")
    names = os.listdir(in_dir)
    in_path = None
    for nm in names:
        if nm.endswith(".in"):
            in_path = os.path.join(in_dir, nm)
            break
    if in_path is None:
        in_path = os.path.join(in_dir, names[0])
    case_id = os.path.basename(in_path)
    if case_id.endswith(".in"):
        case_id = case_id[:-3]

    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        adj[u].append((v, w))

    # Group queries by source; within a source, by target (dedupes repeats).
    by_src = {}
    for idx in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [idx]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [idx]
            else:
                lst.append(idx)

    ans = ["-1"] * q

    # No edges at all: only s == t answers 0.
    if m == 0:
        for s, d in by_src.items():
            lst = d.get(s)
            if lst is not None:
                for idx in lst:
                    ans[idx] = "0"
        out = "\n".join(ans)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
            f.write(out + "\n")
        return

    dist = [INF] * n
    touched = []
    mark = bytearray(n)

    for s, tgt in by_src.items():
        # s == t is always 0.
        lst = tgt.pop(s, None)
        if lst is not None:
            for idx in lst:
                ans[idx] = "0"
        if not tgt:
            continue

        remaining = len(tgt)
        for t in tgt:
            mark[t] = 1
        dist[s] = 0
        touched.append(s)
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap:
            du, u = pop(heap)
            if du != dist[u]:
                continue
            if mark[u]:
                mark[u] = 0
                for idx in tgt[u]:
                    ans[idx] = str(du)
                remaining -= 1
                if remaining == 0:
                    break
            au = adj[u]
            for v, w in au:
                nd = du + w
                dv = dist[v]
                if nd < dv:
                    if dv == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        if remaining:
            for t in tgt:
                mark[t] = 0
        for node in touched:
            dist[node] = INF
        touched.clear()

    out = "\n".join(ans)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write(out + "\n")


main()
