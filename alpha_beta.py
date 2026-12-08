from typing import Dict, List, Optional, Tuple
from city_data import euclidean_pixel_distance
from algorithms import straight_line_heuristic_km


def get_open_neighbors(graph: Dict[str, List[Tuple[str, float, bool]]], node: str) -> List[str]:
    """إرجاع العقد المجاورة المتاحة عبر طرق مفتوحة فقط (حركة واحدة لعقدة مجاورة)."""
    return [neighbor for neighbor, _, is_open in graph.get(node, []) if is_open]


def evaluate_state(
    thief_pos: str,
    police_pos: str,
    exits: List[str],
    graph: Dict[str, List[Tuple[str, float, bool]]],
) -> float:
    """
    دالة التقييم لحالة المطاردة من منظور اللص (Maximizer):
    - إذا أمسكت الشرطة باللص: -1000.0
    - إذا وصل اللص لأحد المخارج: +1000.0
    - غير ذلك: نوازن بين بُعد اللص عن الشرطة، وقربه من أقرب مخرج، وعدد المخارج المفتوحة.
    """
    if thief_pos == police_pos:
        return -1000.0
    if thief_pos in exits:
        return 1000.0

    dist_police_to_thief = euclidean_pixel_distance(police_pos, thief_pos)
    min_exit_heuristic = (
        min(straight_line_heuristic_km(thief_pos, ex) for ex in exits)
        if exits
        else 0.0
    )
    escape_options = len(get_open_neighbors(graph, thief_pos))

    score = dist_police_to_thief - (25.0 * min_exit_heuristic) + (12.0 * escape_options)
    return round(score, 2)


def _ordered_moves(
    moves: List[str],
    is_thief_turn: bool,
    thief_pos: str,
    police_pos: str,
    exits: List[str],
) -> List[str]:
    """
    ترتيب الحركات لزيادة كفاءة Alpha-Beta Pruning:
    - اللص (Max): يجرّب أولاً الحركات الأبعد عن الشرطة والأقرب للمخارج.
    - الشرطة (Min): تجرّب أولاً الحركات الأقرب لموقع اللص.
    """
    if is_thief_turn:
        def thief_priority(m: str) -> float:
            d_pol = euclidean_pixel_distance(police_pos, m)
            d_exit = min(euclidean_pixel_distance(m, ex) for ex in exits) if exits else 0.0
            return -(d_pol - 0.6 * d_exit)
        return sorted(moves, key=thief_priority)
    else:
        def police_priority(m: str) -> float:
            return euclidean_pixel_distance(m, thief_pos)
        return sorted(moves, key=police_priority)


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
    خوارزمية Minimax مع Alpha-Beta Pruning:
    - تحسب فعلياً أفضل عقدة مجاورة تالية (`best_move`) للطرف صاحب الدور الحالي.
    - تسجل عدد الحالات المقيّمة (`evaluated`) وعدد الفروع المقطوعة (`pruned`).
    """
    if stats is None:
        stats = {"evaluated": 0, "pruned": 0}
    stats["evaluated"] += 1

    # حالات نهائية أو بلوغ أقصى عمق
    if thief_pos == police_pos or thief_pos in exits or depth <= 0:
        return evaluate_state(thief_pos, police_pos, exits, graph), None

    open_moves = get_open_neighbors(graph, thief_pos if is_thief_turn else police_pos)
    # لا يُسمح بالثبات إلا إذا لم يكن هناك أي طريق مفتوح مجاور
    legal_moves = open_moves if open_moves else [thief_pos if is_thief_turn else police_pos]
    ordered = _ordered_moves(legal_moves, is_thief_turn, thief_pos, police_pos, exits)

    if is_thief_turn:
        max_eval = float("-inf")
        best_move: Optional[str] = ordered[0]

        for idx, move in enumerate(ordered):
            val, _ = minimax_alpha_beta(
                graph=graph,
                thief_pos=move,
                police_pos=police_pos,
                exits=exits,
                depth=depth - 1,
                alpha=alpha,
                beta=beta,
                is_thief_turn=False,
                stats=stats,
            )
            if val > max_eval:
                max_eval = val
                best_move = move

            alpha = max(alpha, val)
            if beta <= alpha:
                remaining = len(ordered) - (idx + 1)
                if remaining > 0:
                    stats["pruned"] += remaining
                break

        return round(max_eval, 2), best_move

    else:
        min_eval = float("inf")
        best_move = ordered[0]

        for idx, move in enumerate(ordered):
            val, _ = minimax_alpha_beta(
                graph=graph,
                thief_pos=thief_pos,
                police_pos=move,
                exits=exits,
                depth=depth - 1,
                alpha=alpha,
                beta=beta,
                is_thief_turn=True,
                stats=stats,
            )
            if val < min_eval:
                min_eval = val
                best_move = move

            beta = min(beta, val)
            if beta <= alpha:
                remaining = len(ordered) - (idx + 1)
                if remaining > 0:
                    stats["pruned"] += remaining
                break

        return round(min_eval, 2), best_move