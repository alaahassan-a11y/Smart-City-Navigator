"""BFS, UCS, A* and Bidirectional Search written from scratch, plus the A* heuristic."""
import heapq
import time
from collections import deque
from typing import Dict, List, Optional, Tuple
from city_data import euclidean_pixel_distance


def compute_path_cost(graph: Dict[str, List[Tuple[str, float, bool]]], path: Optional[List[str]]) -> float:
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
    return round(euclidean_pixel_distance(node, goal) * scale_km_per_px, 3)


def bfs(graph: Dict[str, List[Tuple[str, float, bool]]], start: str, goal: str) -> Dict:
    """FIFO frontier: finds the route with the fewest roads."""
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
    """Priority queue ordered by g(n): always finds the shortest route in km."""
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
    """Priority queue ordered by f(n) = g(n) + h(n); h is the straight-line distance."""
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
    """Two alternating BFS frontiers; fast, but not guaranteed shortest in km."""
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
    return [
        bfs(graph, start, goal),
        ucs(graph, start, goal),
        astar(graph, start, goal),
        bidirectional_search(graph, start, goal),
    ]
