import sys
sys.setrecursionlimit(10000)

def solve_one(U, masks):
    full = (1 << U) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # dedupe, drop empty and dominated subsets (subset of another)
    masks = sorted(set(masks) - {0}, key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        for k in kept:
            if m & ~k == 0:
                break
        else:
            kept.append(m)
    masks = kept
    if not masks:
        return 0
    maxcov = masks[0].bit_count()
    elem_sets = [[] for _ in range(U)]
    conflict = [0] * U
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            e = b.bit_length() - 1
            elem_sets[e].append(m)
            conflict[e] |= m
            mm ^= b
    # packing lower bound, elements with smallest conflict set first:
    # chosen elements pairwise share no subset, so each needs its own subset
    order = sorted(range(U), key=lambda e: conflict[e].bit_count())
    def packing_lb(uncovered, cap):
        best = (uncovered.bit_count() + maxcov - 1) // maxcov
        if best > cap:
            return best
        cnt = 0
        u = uncovered
        for e in order:
            if u >> e & 1:
                cnt += 1
                if cnt > cap:
                    return cnt
                u &= ~conflict[e]
                if not u:
                    break
        return cnt if cnt > best else best
    # greedy upper bound
    uncovered = full
    ub = 0
    while uncovered:
        best = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~best
        ub += 1
    lb = packing_lb(full, ub)
    if lb >= ub:
        return ub
    memo = {}
    def dfs(uncovered, left):
        if not uncovered:
            return True
        if left == 0:
            return False
        if memo.get(uncovered, -1) >= left:
            return False
        if packing_lb(uncovered, left) > left:
            memo[uncovered] = left
            return False
        # branch on the uncovered element covered by the fewest subsets
        u = uncovered
        best_e = -1
        best_n = 10 ** 9
        while u:
            b = u & -u
            e = b.bit_length() - 1
            n = len(elem_sets[e])
            if n < best_n:
                best_n = n
                best_e = e
                if n <= 2:
                    break
            u ^= b
        for m in sorted(elem_sets[best_e],
                        key=lambda m: -(m & uncovered).bit_count()):
            if dfs(uncovered & ~m, left - 1):
                return True
        if memo.get(uncovered, -1) < left:
            memo[uncovered] = left
        return False
    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        U = next(it); M = next(it)
        masks = []
        for _ in range(M):
            k = next(it)
            m = 0
            for _ in range(k):
                m |= 1 << next(it)
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
