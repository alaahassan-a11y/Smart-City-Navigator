import heapq
import time
from collections import deque
from typing import Dict, List, Optional, Tuple
from city_data import euclidean_pixel_distance


def compute_path_cost(graph: Dict[str, List[Tuple[str, float, bool]]], path: Optional[List[str]]) -> float:
    """حساب التكلفة الحقيقية للمسار بالكيلومتر عبر الطرق المفتوحة."""
    if not path:
        return float("inf")
    if len(path) == 1:
        return 0.0

    total_km = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        edge_cost: Optional[float] = None
        for neighbor, cost_km, is_open in graph.get(u, []):
            if neighbor == v and is_open:
                edge_cost = cost_km
                break
        if edge_cost is None:
            return float("inf")
        total_km += edge_cost

    return round(total_km, 2)


def straight_line_heuristic_km(node: str, goal: str, scale_km_per_px: float = 0.015) -> float:
    """
    دالة استرشادية لـ A* تعتمد على المسافة المستقيمة (straight-line distance)
    بين العقدة الحالية والهدف، مضبوطة لتكون <= المسافة الفعلية للطريق (Admissible).
    """
    return round(euclidean_pixel_distance(node, goal) * scale_km_per_px, 3)


def bfs(graph: Dict[str, List[Tuple[str, float, bool]]], start: str, goal: str) -> Dict:
    """بحث بالعرض أولاً (Breadth-First Search) يدوياً."""
    start_t = time.perf_counter()

    if start == goal:
        return {
            "algorithm": "BFS",
            "path": [start],
            "cost": 0.0,
            "expanded": 0,
            "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
            "optimal": "Yes (Hops)",
        }

    queue = deque([(start, [start])])
    visited = {start}
    expanded = 0

    while queue:
        current, path = queue.popleft()
        expanded += 1

        for neighbor, _, is_open in graph.get(current, []):
            if not is_open or neighbor in visited:
                continue
            new_path = path + [neighbor]
            if neighbor == goal:
                return {
                    "algorithm": "BFS",
                    "path": new_path,
                    "cost": compute_path_cost(graph, new_path),
                    "expanded": expanded,
                    "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
                    "optimal": "No (Cost) / Yes (Hops)",
                }
            visited.add(neighbor)
            queue.append((neighbor, new_path))

    return {
        "algorithm": "BFS",
        "path": None,
        "cost": float("inf"),
        "expanded": expanded,
        "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
        "optimal": "N/A",
    }


def ucs(graph: Dict[str, List[Tuple[str, float, bool]]], start: str, goal: str) -> Dict:
    """بحث بأقل تكلفة (Uniform Cost Search) يدوياً باستخدام Min-Heap."""
    start_t = time.perf_counter()

    pq: List[Tuple[float, str, List[str]]] = [(0.0, start, [start])]
    best_cost: Dict[str, float] = {}
    expanded = 0

    while pq:
        cost_so_far, current, path = heapq.heappop(pq)

        if current in best_cost and best_cost[current] <= cost_so_far:
            continue
        best_cost[current] = cost_so_far
        expanded += 1

        if current == goal:
            return {
                "algorithm": "UCS",
                "path": path,
                "cost": round(cost_so_far, 2),
                "expanded": expanded,
                "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
                "optimal": "Yes",
            }

        for neighbor, road_km, is_open in graph.get(current, []):
            if not is_open:
                continue
            new_cost = cost_so_far + road_km
            if neighbor not in best_cost or new_cost < best_cost[neighbor]:
                heapq.heappush(pq, (new_cost, neighbor, path + [neighbor]))

    return {
        "algorithm": "UCS",
        "path": None,
        "cost": float("inf"),
        "expanded": expanded,
        "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
        "optimal": "N/A",
    }


def astar(graph: Dict[str, List[Tuple[str, float, bool]]], start: str, goal: str) -> Dict:
    """بحث A* يدوياً باستخدام المسافة المستقيمة كدالة استرشادية (Heuristic)."""
    start_t = time.perf_counter()

    h_start = straight_line_heuristic_km(start, goal)
    pq: List[Tuple[float, float, str, List[str]]] = [(h_start, 0.0, start, [start])]
    best_g: Dict[str, float] = {}
    expanded = 0

    while pq:
        _, g_cost, current, path = heapq.heappop(pq)

        if current in best_g and best_g[current] <= g_cost:
            continue
        best_g[current] = g_cost
        expanded += 1

        if current == goal:
            return {
                "algorithm": "A*",
                "path": path,
                "cost": round(g_cost, 2),
                "expanded": expanded,
                "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
                "optimal": "Yes (Admissible h)",
            }

        for neighbor, road_km, is_open in graph.get(current, []):
            if not is_open:
                continue
            new_g = g_cost + road_km
            if neighbor not in best_g or new_g < best_g[neighbor]:
                f_cost = new_g + straight_line_heuristic_km(neighbor, goal)
                heapq.heappush(pq, (f_cost, new_g, neighbor, path + [neighbor]))

    return {
        "algorithm": "A*",
        "path": None,
        "cost": float("inf"),
        "expanded": expanded,
        "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
        "optimal": "N/A",
    }


def _build_bidirectional_path(
    meeting_node: str,
    parent_forward: Dict[str, Optional[str]],
    parent_backward: Dict[str, Optional[str]],
) -> List[str]:
    """دمج المسار القادم من البداية مع المسار القادم من الهدف عند نقطة الالتقاء."""
    forward_part: List[str] = []
    curr: Optional[str] = meeting_node
    while curr is not None:
        forward_part.append(curr)
        curr = parent_forward.get(curr)
    forward_part.reverse()

    backward_part: List[str] = []
    curr = parent_backward.get(meeting_node)
    while curr is not None:
        backward_part.append(curr)
        curr = parent_backward.get(curr)

    return forward_part + backward_part


def bidirectional_search(graph: Dict[str, List[Tuple[str, float, bool]]], start: str, goal: str) -> Dict:
    """بحث ثنائي الاتجاه (Bidirectional Search) يدوياً من البداية والهدف."""
    start_t = time.perf_counter()

    if start == goal:
        return {
            "algorithm": "Bidirectional",
            "path": [start],
            "cost": 0.0,
            "expanded": 0,
            "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
            "optimal": "Depends on weights",
        }

    q_forward = deque([start])
    q_backward = deque([goal])
    parent_forward: Dict[str, Optional[str]] = {start: None}
    parent_backward: Dict[str, Optional[str]] = {goal: None}
    expanded = 0

    while q_forward and q_backward:
        if q_forward:
            curr_f = q_forward.popleft()
            expanded += 1
            for neighbor, _, is_open in graph.get(curr_f, []):
                if is_open and neighbor not in parent_forward:
                    parent_forward[neighbor] = curr_f
                    q_forward.append(neighbor)
                    if neighbor in parent_backward:
                        path = _build_bidirectional_path(neighbor, parent_forward, parent_backward)
                        return {
                            "algorithm": "Bidirectional",
                            "path": path,
                            "cost": compute_path_cost(graph, path),
                            "expanded": expanded,
                            "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
                            "optimal": "Depends on weights",
                        }

        if q_backward:
            curr_b = q_backward.popleft()
            expanded += 1
            for neighbor, _, is_open in graph.get(curr_b, []):
                if is_open and neighbor not in parent_backward:
                    parent_backward[neighbor] = curr_b
                    q_backward.append(neighbor)
                    if neighbor in parent_forward:
                        path = _build_bidirectional_path(neighbor, parent_forward, parent_backward)
                        return {
                            "algorithm": "Bidirectional",
                            "path": path,
                            "cost": compute_path_cost(graph, path),
                            "expanded": expanded,
                            "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
                            "optimal": "Depends on weights",
                        }

    return {
        "algorithm": "Bidirectional",
        "path": None,
        "cost": float("inf"),
        "expanded": expanded,
        "time_ms": round((time.perf_counter() - start_t) * 1000, 3),
        "optimal": "N/A",
    }


def run_all_algorithms(graph: Dict[str, List[Tuple[str, float, bool]]], start: str, goal: str) -> List[Dict]:
    """تشغيل الخوارزميات الأربعة (BFS, UCS, A*, Bidirectional) على نفس المدخلات."""
    return [
        bfs(graph, start, goal),
        ucs(graph, start, goal),
        astar(graph, start, goal),
        bidirectional_search(graph, start, goal),
    ]


# --- الجزء المتقدم: Minimax with Alpha-Beta Pruning لمطاردة الشرطة واللص ---

def _open_neighbors(graph: Dict[str, List[Tuple[str, float, bool]]], node: str) -> List[str]:
    """إرجاع العقد المجاورة المتاحة عبر طرق مفتوحة فقط."""
    return [nbr for nbr, _, is_open in graph.get(node, []) if is_open]


def evaluate_chase_state(
    thief_pos: str,
    police_pos: str,
    exits: List[str],
    graph: Dict[str, List[Tuple[str, float, bool]]],
) -> float:
    """
    دالة التقييم لحالة المطاردة من منظور اللص (Maximizer):
    - إذا أمسكت الشرطة باللص: -1000.0
    - إذا وصل اللص لمخرج: +1000.0
    - وإلا: نوازن بين بُعد اللص عن الشرطة، وقربه من أقرب مخرج، وعدد المخارج المفتوحة.
    """
    if thief_pos == police_pos:
        return -1000.0
    if thief_pos in exits:
        return 1000.0

    dist_police_thief = euclidean_pixel_distance(police_pos, thief_pos)
    min_dist_exit = min(euclidean_pixel_distance(thief_pos, ex) for ex in exits) if exits else 0.0
    open_moves = len(_open_neighbors(graph, thief_pos))

    return round(dist_police_thief - (0.8 * min_dist_exit) + (12.0 * open_moves), 2)


def minimax_alpha_beta(
    graph: Dict[str, List[Tuple[str, float, bool]]],
    thief_pos: str,
    police_pos: str,
    exits: List[str],
    depth: int,
    alpha: float,
    beta: float,
    is_thief_turn: bool,
    stats: Optional[Dict[str, int]] = None,
) -> Tuple[float, Optional[str]]:
    """
    تنفيذ Minimax مع Alpha-Beta Pruning بعمق يحدده المستخدم (depth).
    - اللص (is_thief_turn=True): Maximizer
    - الشرطة (is_thief_turn=False): Minimizer
    """
    if stats is None:
        stats = {"evaluated": 0, "pruned": 0}
    stats["evaluated"] += 1

    if depth <= 0 or thief_pos == police_pos or thief_pos in exits:
        return evaluate_chase_state(thief_pos, police_pos, exits, graph), None

    if is_thief_turn:
        max_val = float("-inf")
        best_move: Optional[str] = None
        moves = _open_neighbors(graph, thief_pos) or [thief_pos]

        for move in moves:
            val, _ = minimax_alpha_beta(graph, move, police_pos, exits, depth - 1, alpha, beta, False, stats)
            if val > max_val:
                max_val = val
                best_move = move
            alpha = max(alpha, val)
            if beta <= alpha:
                stats["pruned"] += 1
                break
        return max_val, best_move

    else:
        min_val = float("inf")
        best_move = None
        moves = _open_neighbors(graph, police_pos) or [police_pos]

        for move in moves:
            val, _ = minimax_alpha_beta(graph, thief_pos, move, exits, depth - 1, alpha, beta, True, stats)
            if val < min_val:
                min_val = val
                best_move = move
            beta = min(beta, val)
            if beta <= alpha:
                stats["pruned"] += 1
                break
            return min_val, best_move
    