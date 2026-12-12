from os import environ, listdir, makedirs
from os.path import basename, join
from heapq import heappop, heappush
INF = 1 << 62

def main():
    in_dir = environ.get("MF_INPUT", "/input")
    out_dir = environ.get("MF_OUTPUT", "/output")
    names = listdir(in_dir)
    in_path = None
    for nm in names:
        if nm.endswith(".in"):
            in_path = join(in_dir, nm)
            break
    if in_path is None:
        in_path = join(in_dir, names[0])
    case_id = basename(in_path)
    if case_id.endswith(".in"):
        case_id = case_id[:-3]
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    n, m, q = nums[0], nums[1], nums[2]
    by_src = {}
    i = 3 + 3 * m
    for idx in range(q):
        by_src.setdefault(nums[i], {}).setdefault(nums[i + 1], []).append(idx)
        i += 2
    ans = ["-1"] * q
    if m == 0:
        for s, d in by_src.items():
            lst = d.get(s)
            if lst is not None:
                for idx in lst:
                    ans[idx] = "0"
        write_out(out_dir, case_id, ans)
        return
    adj = [[] for _ in range(n)]
    us = nums[3:3 + 3 * m:3]
    vs = nums[4:3 + 3 * m:3]
    ws = nums[5:3 + 3 * m:3]
    [adj[u].append((v, w)) for u, v, w in zip(us, vs, ws)]
    del nums, us, vs
    # Sampled max suffices: bucket Dijkstra is exact for any weights;
    # this only picks the faster queue for small-weight graphs.
    use_bucket = max(ws[::32]) <= 64
    del ws
    many_src = len(by_src) > 24
    mark = bytearray(n)
    dist = [INF] * n
    touched = []
    push, pop = heappush, heappop
    for s, tgt in by_src.items():
        lst = tgt.pop(s, None)
        if lst is not None:
            for idx in lst:
                ans[idx] = "0"
        if not tgt:
            continue
        remaining = len(tgt)
        for t in tgt:
            mark[t] = 1
        if many_src:
            touched.append(s)
        else:
            dist = [INF] * n
        dist[s] = 0
        if use_bucket:
            if many_src:
                buckets = {0: [s]}
                keys = [0]
                while keys:
                    cur = pop(keys)
                    b = buckets.pop(cur, None)
                    if b is None:
                        continue
                    while b:
                        u = b.pop()
                        if dist[u] != cur:
                            continue
                        if mark[u]:
                            mark[u] = 0
                            for idx in tgt[u]:
                                ans[idx] = str(cur)
                            remaining -= 1
                            if remaining == 0:
                                break
                        for v, w in adj[u]:
                            nd = cur + w
                            dv = dist[v]
                            if nd < dv:
                                if dv == INF:
                                    touched.append(v)
                                dist[v] = nd
                                nb = buckets.get(nd)
                                if nb is None:
                                    buckets[nd] = [v]
                                    push(keys, nd)
                                else:
                                    nb.append(v)
                    if remaining == 0:
                        break
            else:
                buckets = {0: [s]}
                keys = [0]
                while keys:
                    cur = pop(keys)
                    b = buckets.pop(cur, None)
                    if b is None:
                        continue
                    while b:
                        u = b.pop()
                        if dist[u] != cur:
                            continue
                        if mark[u]:
                            mark[u] = 0
                            for idx in tgt[u]:
                                ans[idx] = str(cur)
                            remaining -= 1
                            if remaining == 0:
                                break
                        for v, w in adj[u]:
                            nd = cur + w
                            if nd < dist[v]:
                                dist[v] = nd
                                nb = buckets.get(nd)
                                if nb is None:
                                    buckets[nd] = [v]
                                    push(keys, nd)
                                else:
                                    nb.append(v)
                    if remaining == 0:
                        break
        elif many_src:
            # Heap entries are single ints (dist << 15 | node; n <= 25000
            # < 2**15): cheaper than (dist, node) tuples.
            heap = [s]
            while heap:
                key = pop(heap)
                u = key & 32767
                du = key >> 15
                if du != dist[u]:
                    continue
                if mark[u]:
                    mark[u] = 0
                    for idx in tgt[u]:
                        ans[idx] = str(du)
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = du + w
                    dv = dist[v]
                    if nd < dv:
                        if dv == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd << 15) | v)
        else:
            heap = [s]
            while heap:
                key = pop(heap)
                u = key & 32767
                du = key >> 15
                if du != dist[u]:
                    continue
                if mark[u]:
                    mark[u] = 0
                    for idx in tgt[u]:
                        ans[idx] = str(du)
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = du + w
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 15) | v)
        if remaining:
            for t in tgt:
                mark[t] = 0
        if many_src:
            for node in touched:
                dist[node] = INF
            touched.clear()
    write_out(out_dir, case_id, ans)

def write_out(out_dir, case_id, ans):
    out = "\n".join(ans)
    try:
        with open(join(out_dir, case_id + ".out"), "w") as f:
            f.write(out + "\n")
    except FileNotFoundError:
        makedirs(out_dir, exist_ok=True)
        with open(join(out_dir, case_id + ".out"), "w") as f:
            f.write(out + "\n")

main()
