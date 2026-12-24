"""Census exact cho gia thuyet lan can cap hai cua Sullivan va bat dang
thuc hai quan he phan xa.

Cam hung tu abstract cua Jionghua Chang, Yaokun Feng, Yueyue Zhao,
"A two-relation inequality and Sullivan's second neighbourhood
conjecture" (arXiv:2612.38920, nop 23/12/2026). Chi doc abstract: lab
khong tai lap chung minh cua tac gia (Hall, Rado, dang alternating
trace...). Khang dinh cua tac gia (chua tai lap o day): moi do thi co
huong (oriented graph) co dinh v voi |N++(v)| >= |N-(v)|; tong quat
hon, neu A, B la hai quan he phan xa tren tap huu han V sao cho khong
co cap phan biet i, j voi iAj va jBi, va C = AB hop BA, thi co i voi
|C(i)| + 1 >= |A(i)| + |B(i)|, ke ca voi trong so khong am tren V.

Mo hinh lab tu dinh nghia tuong minh:

- Do thi co huong: moi cap khong thu tu {i, j} co ba trang thai
  (khong canh, i->j, j->i); khong khuyen, khong canh hai chieu.
  N-(v) la tap dinh vao, N+(v) tap dinh ra, N++(v) la tap dinh o
  khoang cach dung hai: w != v, w khong thuoc N+(v), va ton tai
  u thuoc N+(v) voi u->w. Slack Sullivan cua v la
  |N++(v)| - |N-(v)|; v la "chung nhan" (witness) khi slack >= 0.
- Bien the Seymour: slack |N++(v)| - |N+(v)|.
- Bien the "twostep": |{w != v : ton tai u thuoc N+(v), u->w}| - |N-(v)|
  (dinh ra truc tiep van duoc dem neu cung toi duoc bang hai buoc).
- Bien the "within2": |N^{<=2}(v) \\ {v}| - |N-(v)|, trong do
  N^{<=2} gom ca dinh ra truc tiep lan dinh toi duoc bang hai buoc.
- Do thi co huong tong quat (digraph): moi cap co thu tu i != j co
  the co canh doc lap (cho phep canh hai chieu), de kiem tra vai tro
  cua dieu kien oriented.
- Hai quan he: A, B phan xa, bieu dien bang mat na bit hang
  A[i] = {j : iAj}. Dieu kien cam: khong co i != j voi iAj va jBi.
  C = AB hop BA theo hop thanh quan he. Slack cua i la
  |C(i)| + 1 - |A(i)| - |B(i)|. Ban co trong so cua lab (dien giai
  tuong minh, abstract khong ghi cong thuc): slack_w(i) =
  w(C(i)) + w_i - w(A(i)) - w(B(i)) voi w(S) = tong trong so tren S.

Moi so dem la so nguyen, ti le la Fraction, thu vien chuan thuan.
"""

from collections import Counter
from fractions import Fraction
import itertools
import random


# ---------------------------------------------------------------- do thi

def masks_from_edges(n, edges):
    """Tra (out, inn): danh sach mat na bit dinh ra / dinh vao."""
    out = [0] * n
    inn = [0] * n
    for i, j in edges:
        out[i] |= 1 << j
        inn[j] |= 1 << i
    return out, inn


def second_neighbourhood(out, v):
    """Mat na N++(v): khoang cach dung hai tu v."""
    second = 0
    m = out[v]
    while m:
        lsb = m & -m
        second |= out[lsb.bit_length() - 1]
        m ^= lsb
    return second & ~out[v] & ~(1 << v)


def two_step_reachable(out, v):
    """Mat na cac dinh w != v toi duoc bang dung mot duong di 2 buoc
    (w co the dong thoi la dinh ra truc tiep)."""
    second = 0
    m = out[v]
    while m:
        lsb = m & -m
        second |= out[lsb.bit_length() - 1]
        m ^= lsb
    return second & ~(1 << v)


def within_two(out, v):
    """Mat na cac dinh toi duoc tu v bang 1 hoac 2 buoc, tru v."""
    second = 0
    m = out[v]
    while m:
        lsb = m & -m
        second |= out[lsb.bit_length() - 1]
        m ^= lsb
    return (second | out[v]) & ~(1 << v)


def sullivan_slacks(out, inn):
    n = len(out)
    return [second_neighbourhood(out, v).bit_count() - inn[v].bit_count()
            for v in range(n)]


def seymour_slacks(out, inn):
    n = len(out)
    return [second_neighbourhood(out, v).bit_count() - out[v].bit_count()
            for v in range(n)]


def _pairs(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def census_oriented(n):
    """Census tron 3^(n choose 2) do thi co huong co nhan.

    Tra dict: total, max_slack (Counter), witnesses (Counter so chung
    nhan), heuristic (Counter: min-indegree any/all/first, max-outdegree
    any/all thanh cong), slack_sum (tong slack moi dinh moi do thi),
    by_edges (dict so canh -> Counter max slack).
    """
    pairs = _pairs(n)
    max_slack = Counter()
    witnesses = Counter()
    heuristic = Counter()
    by_edges = {}
    slack_sum = 0
    total = 0
    for code in range(3 ** len(pairs)):
        out = [0] * n
        inn = [0] * n
        c = code
        edges = 0
        for i, j in pairs:
            d = c % 3
            c //= 3
            if d == 1:
                out[i] |= 1 << j
                inn[j] |= 1 << i
                edges += 1
            elif d == 2:
                out[j] |= 1 << i
                inn[i] |= 1 << j
                edges += 1
        sl = sullivan_slacks(out, inn)
        mx = max(sl) if sl else 0
        max_slack[mx] += 1
        witnesses[sum(1 for s in sl if s >= 0)] += 1
        slack_sum += sum(sl)
        by_edges.setdefault(edges, Counter())[mx] += 1
        total += 1
        if n:
            indeg = [inn[v].bit_count() for v in range(n)]
            outdeg = [out[v].bit_count() for v in range(n)]
            cand = [v for v in range(n) if indeg[v] == min(indeg)]
            heuristic["minin_any"] += any(sl[v] >= 0 for v in cand)
            heuristic["minin_all"] += all(sl[v] >= 0 for v in cand)
            heuristic["minin_first"] += sl[cand[0]] >= 0
            cand2 = [v for v in range(n) if outdeg[v] == max(outdeg)]
            heuristic["maxout_any"] += any(sl[v] >= 0 for v in cand2)
            heuristic["maxout_all"] += all(sl[v] >= 0 for v in cand2)
    return {"total": total, "max_slack": max_slack, "witnesses": witnesses,
            "heuristic": heuristic, "slack_sum": slack_sum,
            "by_edges": by_edges}


def census_tournament(n):
    """Census tron 2^(n choose 2) giai dau (tournament) co nhan."""
    pairs = _pairs(n)
    max_slack = Counter()
    witnesses = Counter()
    heuristic = Counter()
    total = 0
    for code in range(2 ** len(pairs)):
        out = [0] * n
        inn = [0] * n
        c = code
        for i, j in pairs:
            if c & 1:
                out[i] |= 1 << j
                inn[j] |= 1 << i
            else:
                out[j] |= 1 << i
                inn[i] |= 1 << j
            c >>= 1
        sl = sullivan_slacks(out, inn)
        max_slack[max(sl)] += 1
        witnesses[sum(1 for s in sl if s >= 0)] += 1
        indeg = [inn[v].bit_count() for v in range(n)]
        cand = [v for v in range(n) if indeg[v] == min(indeg)]
        heuristic["minin_any"] += any(sl[v] >= 0 for v in cand)
        heuristic["minin_all"] += all(sl[v] >= 0 for v in cand)
        total += 1
    return {"total": total, "max_slack": max_slack, "witnesses": witnesses,
            "heuristic": heuristic}


def census_digraph_variants(n):
    """Census tron 2^(n(n-1)) digraph (cho phep canh hai chieu).

    Dem so digraph co chung nhan cho Sullivan / Seymour / twostep /
    within2.
    """
    cnt = Counter()
    total = 0
    for code in range(2 ** (n * (n - 1))):
        out = [0] * n
        inn = [0] * n
        c = code
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                if c & 1:
                    out[i] |= 1 << j
                    inn[j] |= 1 << i
                c >>= 1
        sl = sullivan_slacks(out, inn)
        cnt["sullivan"] += max(sl) >= 0
        cnt["seymour"] += max(seymour_slacks(out, inn)) >= 0
        cnt["twostep"] += max(two_step_reachable(out, v).bit_count()
                              - inn[v].bit_count() for v in range(n)) >= 0
        cnt["within2"] += max(within_two(out, v).bit_count()
                              - inn[v].bit_count() for v in range(n)) >= 0
        total += 1
    return {"total": total, "counts": cnt}


# ------------------------------------------------------------- ho cau truc

def transitive_tournament(n):
    return masks_from_edges(n, [(i, j) for i in range(n)
                                for j in range(i + 1, n)])


def directed_cycle(n):
    return masks_from_edges(n, [(i, (i + 1) % n) for i in range(n)])


def cyclic_regular_tournament(n):
    """n le: i thang (n-1)/2 dinh tiep theo theo vong tron."""
    k = (n - 1) // 2
    return masks_from_edges(
        n, [(i, (i + d) % n) for i in range(n) for d in range(1, k + 1)])


def complete_bipartite_orientation(a, b):
    """Moi dinh phia A (a dinh dau) chi toi moi dinh phia B."""
    return masks_from_edges(a + b, [(i, j) for i in range(a)
                                    for j in range(a, a + b)])


def random_oriented_stats(n, p, trials, seed):
    """Mau ngau nhien seed co dinh: moi cap co canh voi xac suat p,
    huong deu hai phia. Tra Counter thanh cong + ti le chung nhan TB."""
    rng = random.Random(seed)
    cnt = Counter()
    wit_frac = Fraction(0)
    for _ in range(trials):
        out = [0] * n
        inn = [0] * n
        for i in range(n):
            for j in range(i + 1, n):
                r = rng.random()
                if r < p / 2:
                    out[i] |= 1 << j
                    inn[j] |= 1 << i
                elif r < p:
                    out[j] |= 1 << i
                    inn[i] |= 1 << j
        sl = sullivan_slacks(out, inn)
        cnt["sullivan"] += max(sl) >= 0
        indeg = [inn[v].bit_count() for v in range(n)]
        cand = [v for v in range(n) if indeg[v] == min(indeg)]
        cnt["minin_any"] += any(sl[v] >= 0 for v in cand)
        cnt["minin_all"] += all(sl[v] >= 0 for v in cand)
        outdeg = [out[v].bit_count() for v in range(n)]
        cand2 = [v for v in range(n) if outdeg[v] == max(outdeg)]
        cnt["maxout_any"] += any(sl[v] >= 0 for v in cand2)
        wit_frac += Fraction(sum(1 for s in sl if s >= 0), n)
    return {"trials": trials, "counts": cnt,
            "mean_witness_fraction": wit_frac / trials}


# ------------------------------------------------------------ hai quan he

def compose(A, B):
    """C = AB hop BA, hang mat na bit."""
    n = len(A)
    C = []
    for i in range(n):
        cc = 0
        for M, N in ((A, B), (B, A)):
            m = M[i]
            while m:
                lsb = m & -m
                cc |= N[lsb.bit_length() - 1]
                m ^= lsb
        C.append(cc)
    return C


def tworel_slacks(A, B):
    C = compose(A, B)
    return [C[i].bit_count() + 1 - A[i].bit_count() - B[i].bit_count()
            for i in range(len(A))]


def _weight_sum(mask, w):
    s = Fraction(0)
    m = mask
    while m:
        lsb = m & -m
        s += w[lsb.bit_length() - 1]
        m ^= lsb
    return s


def tworel_weighted_slacks(A, B, w):
    C = compose(A, B)
    return [_weight_sum(C[i], w) + w[i] - _weight_sum(A[i], w)
            - _weight_sum(B[i], w) for i in range(len(A))]


def _pair_options(condition):
    opts = []
    for bits in range(16):
        a, b, c, d = [(bits >> k) & 1 for k in range(4)]
        # a=Aij, b=Aji, c=Bij, d=Bji; cam a&d va c&b khi condition
        if condition and ((a and d) or (c and b)):
            continue
        opts.append((a, b, c, d))
    return opts


def iter_tworel(n, condition=True):
    """Liet ke moi cap (A, B) phan xa; condition=True ap dieu kien cam."""
    pairs = _pairs(n)
    opts = _pair_options(condition)
    for combo in itertools.product(opts, repeat=len(pairs)):
        A = [1 << i for i in range(n)]
        B = [1 << i for i in range(n)]
        for (i, j), (a, b, c, d) in zip(pairs, combo):
            if a:
                A[i] |= 1 << j
            if b:
                A[j] |= 1 << i
            if c:
                B[i] |= 1 << j
            if d:
                B[j] |= 1 << i
        yield A, B


def census_tworel(n, condition=True):
    max_slack = Counter()
    witnesses = Counter()
    slack_values = Counter()
    by_edges = {}
    slack_sum = 0
    total = 0
    for A, B in iter_tworel(n, condition):
        sl = tworel_slacks(A, B)
        mx = max(sl) if sl else 0
        max_slack[mx] += 1
        witnesses[sum(1 for s in sl if s >= 0)] += 1
        slack_values.update(sl)
        slack_sum += sum(sl)
        edges = sum(A[i].bit_count() - 1 + B[i].bit_count() - 1
                    for i in range(n))
        by_edges.setdefault(edges, Counter())[mx] += 1
        total += 1
    return {"total": total, "max_slack": max_slack, "witnesses": witnesses,
            "slack_values": slack_values, "slack_sum": slack_sum,
            "by_edges": by_edges}


def census_tworel_weighted(n, weight_values):
    """Census cap quan he (co dieu kien cam) x moi vector trong so
    tren weight_values. Tra tong so, so vi pham (max slack < 0),
    so truong hop max slack = 0, va max slack nho nhat."""
    pairs_list = list(iter_tworel(n, True))
    violations = 0
    equality = 0
    min_max = None
    total = 0
    for A, B in pairs_list:
        C = compose(A, B)
        for w in itertools.product(weight_values, repeat=n):
            sl = [_weight_sum(C[i], w) + w[i] - _weight_sum(A[i], w)
                  - _weight_sum(B[i], w) for i in range(n)]
            mx = max(sl)
            total += 1
            violations += mx < 0
            equality += mx == 0
            min_max = mx if min_max is None or mx < min_max else min_max
    return {"total": total, "violations": violations,
            "equality": equality, "min_max_slack": min_max}


def census_tworel_equal(n):
    """Truong hop A = B: dieu kien cam thanh A phan xung ngoai duong
    cheo, nen census la 3^(n choose 2) nhu do thi co huong."""
    pairs = _pairs(n)
    max_slack = Counter()
    witnesses = Counter()
    total = 0
    for code in range(3 ** len(pairs)):
        A = [1 << i for i in range(n)]
        c = code
        for i, j in pairs:
            d = c % 3
            c //= 3
            if d == 1:
                A[i] |= 1 << j
            elif d == 2:
                A[j] |= 1 << i
        sl = tworel_slacks(A, A)
        max_slack[max(sl)] += 1
        witnesses[sum(1 for s in sl if s >= 0)] += 1
        total += 1
    return {"total": total, "max_slack": max_slack, "witnesses": witnesses}


def random_tworel_weighted(n, trials, seed, wlo=-3, whi=3):
    """Mau ngau nhien cap quan he hop le + trong so nguyen trong
    [wlo, whi] (cho phep am de kiem tra vai tro khong am)."""
    rng = random.Random(seed)
    pairs = _pairs(n)
    opts = _pair_options(True)
    violations = 0
    min_max = None
    for _ in range(trials):
        A = [1 << i for i in range(n)]
        B = [1 << i for i in range(n)]
        for i, j in pairs:
            a, b, c, d = rng.choice(opts)
            if a:
                A[i] |= 1 << j
            if b:
                A[j] |= 1 << i
            if c:
                B[i] |= 1 << j
            if d:
                B[j] |= 1 << i
        w = [Fraction(rng.randint(wlo, whi)) for _ in range(n)]
        mx = max(tworel_weighted_slacks(A, B, w))
        violations += mx < 0
        min_max = mx if min_max is None or mx < min_max else min_max
    return {"trials": trials, "violations": violations,
            "min_max_slack": min_max}
