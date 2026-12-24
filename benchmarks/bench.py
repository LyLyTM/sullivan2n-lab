"""Benchmark census exact: 10 bang. Chay: python3 -m benchmarks.bench"""

from fractions import Fraction

from sullivan2nlab.core import (
    census_digraph_variants,
    census_oriented,
    census_tournament,
    census_tworel,
    census_tworel_equal,
    census_tworel_weighted,
    complete_bipartite_orientation,
    cyclic_regular_tournament,
    directed_cycle,
    random_oriented_stats,
    random_tworel_weighted,
    sullivan_slacks,
    transitive_tournament,
)


def pct(part, total):
    return f"{100.0 * part / total:.2f}%"


def main():
    print("== Bang 1: census do thi co huong n=1..5 (Sullivan) ==")
    for n in range(1, 6):
        r = census_oriented(n)
        eq = r["max_slack"].get(0, 0)
        print(f"n={n} tong={r['total']} max_slack={sorted(r['max_slack'].items())} "
              f"dang_thuc_only={eq} ({pct(eq, r['total'])}) "
              f"chung_nhan={sorted(r['witnesses'].items())} "
              f"slack_TB={Fraction(r['slack_sum'], r['total'] * n)}")

    print("\n== Bang 2: heuristic chon dinh, census n=5 ==")
    r = census_oriented(5)
    for k, v in sorted(r["heuristic"].items()):
        print(f"{k}: {v}/{r['total']} ({pct(v, r['total'])})")

    print("\n== Bang 3: max slack theo so canh, census n=5 ==")
    for e in sorted(r["by_edges"]):
        print(f"canh={e} {sorted(r['by_edges'][e].items())}")

    print("\n== Bang 4: census tournament n=3..7 ==")
    for n in range(3, 8):
        r = census_tournament(n)
        print(f"n={n} tong={r['total']} max_slack={sorted(r['max_slack'].items())} "
              f"chung_nhan={sorted(r['witnesses'].items())} "
              f"minin_any={r['heuristic']['minin_any']}/{r['total']} "
              f"minin_all={r['heuristic']['minin_all']}/{r['total']}")

    print("\n== Bang 5: ho cau truc (slack tung dinh) ==")
    for n in (5, 7, 9, 11):
        for name, (out, inn) in [
            ("transitive", transitive_tournament(n)),
            ("cycle", directed_cycle(n)),
            ("cyclic-regular", cyclic_regular_tournament(n)),
        ]:
            print(f"{name} n={n}: {sullivan_slacks(out, inn)}")
    for a, b in ((2, 3), (3, 3), (4, 4)):
        out, inn = complete_bipartite_orientation(a, b)
        print(f"K_{a},{b} A->B: {sullivan_slacks(out, inn)}")

    print("\n== Bang 6: digraph cho phep canh hai chieu, census n=2..5 ==")
    for n in range(2, 6):
        r = census_digraph_variants(n)
        print(f"n={n} tong={r['total']} " +
              " ".join(f"{k}={v} ({pct(v, r['total'])})"
                       for k, v in sorted(r["counts"].items())))

    print("\n== Bang 7: mau ngau nhien do thi co huong (seed co dinh) ==")
    for n in (8, 12, 20, 40):
        for p in (0.2, 0.5, 0.9):
            r = random_oriented_stats(n, p, 2000, seed=20261224)
            c = r["counts"]
            print(f"n={n} p={p}: sullivan={c['sullivan']}/2000 "
                  f"minin_any={c['minin_any']} minin_all={c['minin_all']} "
                  f"maxout_any={c['maxout_any']} "
                  f"ti_le_chung_nhan_TB={float(r['mean_witness_fraction']):.4f}")

    print("\n== Bang 8: census hai quan he phan xa n=1..4 (co dieu kien cam) ==")
    for n in range(1, 5):
        r = census_tworel(n, condition=True)
        eq = r["max_slack"].get(0, 0)
        print(f"n={n} tong={r['total']} max_slack={sorted(r['max_slack'].items())} "
              f"dang_thuc_only={eq} ({pct(eq, r['total'])}) "
              f"chung_nhan={sorted(r['witnesses'].items())} "
              f"slack_TB={Fraction(r['slack_sum'], r['total'] * n)}")

    print("\n== Bang 9: bo dieu kien cam / A=B / gia tri slack ==")
    for n in range(2, 4):
        r = census_tworel(n, condition=False)
        viol = sum(v for k, v in r["max_slack"].items() if k < 0)
        print(f"khong_dieu_kien n={n} tong={r['total']} vi_pham={viol} "
              f"max_slack={sorted(r['max_slack'].items())}")
    for n in (4, 5):
        r = census_tworel_equal(n)
        print(f"A=B n={n} tong={r['total']} max_slack={sorted(r['max_slack'].items())} "
              f"chung_nhan={sorted(r['witnesses'].items())}")
    r = census_tworel(4, condition=True)
    print(f"gia_tri_slack n=4: {sorted(r['slack_values'].items())}")
    for e in sorted(r["by_edges"]):
        print(f"  canh_ngoai_cheo={e} {sorted(r['by_edges'][e].items())}")

    print("\n== Bang 10: trong so ==")
    r = census_tworel_weighted(3, [Fraction(k) for k in range(4)])
    print(f"census n=3 w in {{0,1,2,3}}^3: tong={r['total']} "
          f"vi_pham={r['violations']} max_slack=0: {r['equality']} "
          f"min_max_slack={r['min_max_slack']}")
    r = census_tworel_weighted(3, [Fraction(k) for k in (-1, 0, 1)])
    print(f"census n=3 w in {{-1,0,1}}^3: tong={r['total']} "
          f"vi_pham={r['violations']} max_slack=0: {r['equality']} "
          f"min_max_slack={r['min_max_slack']}")
    for n in (4, 5, 6, 8):
        r = random_tworel_weighted(n, 20000, seed=7)
        print(f"mau w nguyen [-3,3] n={n}: vi_pham={r['violations']}/20000 "
              f"min_max_slack={r['min_max_slack']}")


if __name__ == "__main__":
    main()
