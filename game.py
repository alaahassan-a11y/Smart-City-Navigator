from typing import Dict, List, Optional, Tuple
from city_data import LOCATIONS, build_graph
from algorithms import compute_path_cost, ucs
from alpha_beta import evaluate_state, get_open_neighbors, minimax_alpha_beta

DEFAULT_EXITS: List[str] = ["المنتزه", "أبيس", "قلعة قايتباي"]


class PoliceVsThiefGame:
    """إدارة مطاردة الشرطة واللص: حركة واحدة لكل دور بالتبادل وشروط فوز واضحة."""

    def __init__(
        self,
        thief_pos: str = "محطة مصر",
        police_pos: str = "سيدي جابر",
        exits: Optional[List[str]] = None,
        is_thief_turn: bool = True,
    ) -> None:
        if thief_pos not in LOCATIONS or police_pos not in LOCATIONS:
            raise ValueError("موقع اللص أو الشرطة غير موجود في خريطة المدينة.")

        self.thief_pos: str = thief_pos
        self.police_pos: str = police_pos
        self.exits: List[str] = list(exits) if exits is not None else list(DEFAULT_EXITS)
        self.is_thief_turn: bool = is_thief_turn
        self.turn_count: int = 0
        self.winner: Optional[str] = None
        self.history: List[str] = []
        self._check_win_condition()

    def _check_win_condition(self) -> Optional[str]:
        """فحص شرط الفوز فوراً بعد أي حركة."""
        if self.police_pos == self.thief_pos:
            self.winner = "POLICE_WIN"
        elif self.thief_pos in self.exits:
            self.winner = "THIEF_WIN"
        else:
            self.winner = None
        return self.winner

    def reset(
        self,
        thief_pos: str = "محطة مصر",
        police_pos: str = "سيدي جابر",
        is_thief_turn: bool = True,
    ) -> None:
        """إعادة ضبط اللعبة وحالة الفوز."""
        if thief_pos in LOCATIONS:
            self.thief_pos = thief_pos
        if police_pos in LOCATIONS:
            self.police_pos = police_pos
        self.is_thief_turn = is_thief_turn
        self.turn_count = 0
        self.winner = None
        self.history.clear()
        self._check_win_condition()

    def is_game_over(self) -> Optional[str]:
        """إرجاع 'POLICE_WIN' أو 'THIEF_WIN' إذا انتهت اللعبة، وإلا None."""
        return self._check_win_condition()

    def get_legal_adjacent_moves(
        self,
        graph: Dict[str, List[Tuple[str, float, bool]]],
        for_thief: Optional[bool] = None,
    ) -> List[str]:
        """إرجاع العقد المجاورة المفتوحة فقط (حركة واحدة في الدور)."""
        turn = self.is_thief_turn if for_thief is None else for_thief
        current_node = self.thief_pos if turn else self.police_pos
        open_nbrs = get_open_neighbors(graph, current_node)
        return open_nbrs if open_nbrs else [current_node]

    def apply_single_turn_move(
        self,
        next_node: str,
        graph: Dict[str, List[Tuple[str, float, bool]]],
    ) -> bool:
        """
        تحريك اللاعب صاحب الدور الحالي عقدة واحدة فقط وتبديل الدور للطرف الآخر،
        مع التحقق الفوري من شروط الفوز.
        """
        if self.is_game_over() is not None:
            return False

        legal_moves = self.get_legal_adjacent_moves(graph)
        if next_node not in legal_moves:
            return False

        self.turn_count += 1
        if self.is_thief_turn:
            prev = self.thief_pos
            self.thief_pos = next_node
            step_km = compute_path_cost(graph, [prev, next_node])
            self.history.append(f"Turn {self.turn_count} [Thief]: {prev} -> {next_node} ({step_km} km)")
        else:
            prev = self.police_pos
            self.police_pos = next_node
            step_km = compute_path_cost(graph, [prev, next_node])
            self.history.append(f"Turn {self.turn_count} [Police]: {prev} -> {next_node} ({step_km} km)")

        # فحص الفوز فور انتهاء الحركة الحالية
        if self._check_win_condition() is None:
            self.is_thief_turn = not self.is_thief_turn

        return True

    def shortest_road_distance_km(
        self,
        graph: Dict[str, List[Tuple[str, float, bool]]],
        src: str,
        dst: str,
    ) -> float:
        """حساب أقصر مسافة طرق فعلية بالكيلومتر بين نقطتين عبر UCS."""
        if src == dst:
            return 0.0
        res = ucs(graph, src, dst)
        return res["cost"] if res["path"] else float("inf")

    def step_minimax_turn(self, depth: int = 3) -> Dict:
        """
        حساب أفضل حركة للطرف صاحب الدور الحالي باستخدام Minimax + Alpha-Beta
        وتنفيذ حركة واحدة فقط وتبديل الدور.
        """
        graph = build_graph(include_closed=False)
        current_status = self.is_game_over()
        current_eval = evaluate_state(self.thief_pos, self.police_pos, self.exits, graph)
        road_gap = self.shortest_road_distance_km(graph, self.police_pos, self.thief_pos)

        if current_status is not None:
            return {
                "moved": False,
                "status": current_status,
                "actor": None,
                "chosen_move": None,
                "score": current_eval,
                "current_eval": current_eval,
                "evaluated": 0,
                "pruned": 0,
                "road_gap_km": road_gap,
                "next_turn": None,
            }

        actor = "Thief" if self.is_thief_turn else "Police"
        safe_depth = max(1, min(6, int(depth)))
        stats = {"evaluated": 0, "pruned": 0}

        score, best_move = minimax_alpha_beta(
            graph=graph,
            thief_pos=self.thief_pos,
            police_pos=self.police_pos,
            exits=self.exits,
            depth=safe_depth,
            alpha=float("-inf"),
            beta=float("inf"),
            is_thief_turn=self.is_thief_turn,
            stats=stats,
        )

        legal = self.get_legal_adjacent_moves(graph)
        chosen = best_move if best_move in legal else legal[0]
        self.apply_single_turn_move(chosen, graph)

        end_status = self.is_game_over() or "IN_PROGRESS"
        next_turn = None if end_status != "IN_PROGRESS" else ("Thief" if self.is_thief_turn else "Police")

        return {
            "moved": True,
            "status": end_status,
            "actor": actor,
            "chosen_move": chosen,
            "score": score,
            "current_eval": evaluate_state(self.thief_pos, self.police_pos, self.exits, graph),
            "evaluated": stats["evaluated"],
            "pruned": stats["pruned"],
            "road_gap_km": self.shortest_road_distance_km(graph, self.police_pos, self.thief_pos),
            "next_turn": next_turn,
        }


def run_chase_test(depth: int = 3, max_turns: int = 16) -> None:
    """اختبار التحقق من Minimax، Alpha-Beta Pruned، تبادل الأدوار، وشروط الفوز."""
    game = PoliceVsThiefGame(thief_pos="محطة مصر", police_pos="سيدي جابر", is_thief_turn=True)
    print(f"Start -> Thief: {game.thief_pos} | Police: {game.police_pos} | Depth: {depth}")

    for _ in range(max_turns):
        info = game.step_minimax_turn(depth=depth)
        print(
            f"Actor: {info['actor']} -> Move: {info['chosen_move']} | "
            f"Score: {info['score']} | Eval: {info['current_eval']} | "
            f"Evaluated: {info['evaluated']} | Pruned: {info['pruned']} | "
            f"Gap: {info['road_gap_km']} km | Status: {info['status']} | Next: {info['next_turn']}"
        )
        if info["status"] != "IN_PROGRESS":
            break


if __name__ == "__main__":
    run_chase_test(depth=3, max_turns=16) 