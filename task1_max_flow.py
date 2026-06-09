import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from collections import defaultdict, deque


class EdmondsKarp:
    def __init__(self):
        # residual graph
        self.graph = defaultdict(lambda: defaultdict(int))

    def add_edge(self, u, v, capacity):
        self.graph[u][v] += capacity

    def bfs(self, source, sink, parent):
        visited = {source}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v, cap in self.graph[u].items():
                if v not in visited and cap > 0:
                    visited.add(v)
                    parent[v] = u
                    if v == sink:
                        return True
                    queue.append(v)
        return False

    def max_flow(self, source, sink):
        parent = {}
        total = 0
        while self.bfs(source, sink, parent):
            # find bottleneck
            path_flow = float("inf")
            v = sink
            while v != source:
                u = parent[v]
                path_flow = min(path_flow, self.graph[u][v])
                v = parent[v]
            # update residual capacities
            v = sink
            while v != source:
                u = parent[v]
                self.graph[u][v] -= path_flow
                self.graph[v][u] += path_flow
                v = parent[v]
            total += path_flow
            parent = {}
        return total


EDGES = [
    ("Термінал 1", "Склад 1",  25),
    ("Термінал 1", "Склад 2",  20),
    ("Термінал 1", "Склад 3",  15),
    ("Термінал 2", "Склад 3",  15),
    ("Термінал 2", "Склад 4",  30),
    ("Термінал 2", "Склад 2",  10),
    ("Склад 1",    "Магазин 1",  15),
    ("Склад 1",    "Магазин 2",  10),
    ("Склад 1",    "Магазин 3",  20),
    ("Склад 2",    "Магазин 4",  15),
    ("Склад 2",    "Магазин 5",  10),
    ("Склад 2",    "Магазин 6",  25),
    ("Склад 3",    "Магазин 7",  20),
    ("Склад 3",    "Магазин 8",  15),
    ("Склад 3",    "Магазин 9",  10),
    ("Склад 4",    "Магазин 10", 20),
    ("Склад 4",    "Магазин 11", 10),
    ("Склад 4",    "Магазин 12", 15),
    ("Склад 4",    "Магазин 13",  5),
    ("Склад 4",    "Магазин 14", 10),
]

TERMINALS  = ["Термінал 1", "Термінал 2"]
WAREHOUSES = ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]
STORES     = [f"Магазин {i}" for i in range(1, 15)]


def build_and_run():
    """Run Edmonds-Karp on the full network and return total flow + edge flows."""
    original_cap = {}
    ek = EdmondsKarp()
    for u, v, cap in EDGES:
        ek.add_edge(u, v, cap)
        original_cap[(u, v)] = original_cap.get((u, v), 0) + cap

    # Super-source → both terminals (unlimited)
    for t in TERMINALS:
        ek.add_edge("Джерело", t, 10**9)
        original_cap[("Джерело", t)] = 10**9

    # All stores → super-sink (unlimited)
    for s in STORES:
        ek.add_edge(s, "Стік", 10**9)
        original_cap[(s, "Стік")] = 10**9

    total = ek.max_flow("Джерело", "Стік")

    # Actual flow on each original edge = capacity - residual
    actual = {}
    for (u, v), cap in original_cap.items():
        actual[(u, v)] = cap - ek.graph[u][v]

    return total, actual


def attribute_terminal_store_flows(actual):
    """
    Attribute flow to each (terminal, store) pair.

    Each store feeds through exactly one warehouse.
    For warehouses fed by a single terminal the attribution is exact.
    For Склад 2 / Склад 3 (fed by both terminals) the attribution is
    proportional to the flow each terminal sent into that warehouse.
    """
    t_s_flow = {t: {s: 0.0 for s in STORES} for t in TERMINALS}

    for w in WAREHOUSES:
        # How much each terminal sent into this warehouse
        tw_flows = {t: actual.get((t, w), 0) for t in TERMINALS}
        total_in = sum(tw_flows.values())
        if total_in == 0:
            continue

        for s in STORES:
            ws = actual.get((w, s), 0)
            if ws == 0:
                continue
            for t in TERMINALS:
                if tw_flows[t] > 0:
                    t_s_flow[t][s] += ws * (tw_flows[t] / total_in)

    # Round to integers
    return {t: {s: round(v) for s, v in s_dict.items()}
            for t, s_dict in t_s_flow.items()}


def print_report(total, actual, t_s_flow):
    print("=" * 65)
    print("  АНАЛІЗ ЛОГІСТИЧНОЇ МЕРЕЖІ — АЛГОРИТМ ЕДМОНДСА-КАРПА")
    print("=" * 65)
    print(f"\nЗагальний максимальний потік мережі: {total} одиниць\n")

    # Flows per warehouse segment
    print("--- Потоки по ребрах мережі ---")
    for u, v, cap in EDGES:
        f = actual.get((u, v), 0)
        print(f"  {u} → {v}: {f}/{cap}")

    print()
    print("-" * 65)
    print(f"{'Термінал':<16} {'Магазин':<16} {'Фактичний потік':>17}")
    print("-" * 65)

    terminal_totals = {}
    for t in TERMINALS:
        t_total = 0
        for s in STORES:
            f = t_s_flow[t][s]
            if f > 0:
                print(f"{t:<16} {s:<16} {f:>17}")
                t_total += f
        terminal_totals[t] = t_total
        print(f"{'':16} {'Разом: ' + t:<16} {t_total:>17}")
        print("-" * 65)

    print(f"\n{'Загальний потік':<33} {sum(terminal_totals.values()):>17}")

    # Analysis
    print("\n" + "=" * 65)
    print("  ВІДПОВІДІ НА ПИТАННЯ АНАЛІЗУ")
    print("=" * 65)

    print("\n1. Термінали та їхній внесок у загальний потік:")
    for t, tot in terminal_totals.items():
        pct = 100 * tot / total if total else 0
        print(f"   {t}: {tot} одиниць ({pct:.1f}%)")
    max_t = max(terminal_totals, key=terminal_totals.get)
    print(f"   → Найбільший потік забезпечує {max_t}.")

    print("\n2. Ребра з найменшою пропускною здатністю (вузькі місця):")
    bottlenecks = sorted([(u, v, c) for u, v, c in EDGES if c <= 10],
                         key=lambda x: x[2])
    for u, v, c in bottlenecks:
        f = actual.get((u, v), 0)
        print(f"   {u} → {v}: пропускна здатність {c}, фактичний потік {f}")
    print("   → Ці ребра обмежують загальний потік мережі.")

    print("\n3. Магазини з найменшим потоком:")
    store_totals = {s: sum(t_s_flow[t][s] for t in TERMINALS) for s in STORES}
    for s, f in sorted(store_totals.items(), key=lambda x: x[1])[:5]:
        print(f"   {s}: {f} одиниць")
    print("   → Збільшення пропускної здатності ребер до цих магазинів")
    print("     або додавання нових маршрутів підвищить їхнє постачання.")

    print("\n4. Вузькі місця та рекомендації:")
    print("   - Склад 4 → Магазин 13 (5 од.) — найвужче місце мережі.")
    print("   - Термінал 2 → Склад 2 (10 од.) обмежує Склад 2 з боку Т2.")
    print("   - Збільшення Термінал 2 → Склад 2 до 20 і Склад 4 → Магазин 13")
    print("     до 15 дозволило б підняти загальний потік без перебудови мережі.")
    print("=" * 65)


def main():
    total, actual = build_and_run()
    t_s_flow = attribute_terminal_store_flows(actual)
    print_report(total, actual, t_s_flow)


if __name__ == "__main__":
    main()
