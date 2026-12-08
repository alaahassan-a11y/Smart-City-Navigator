import math
from typing import Dict, List, Optional, Tuple

# إحداثيات 22 معلماً في الإسكندرية للرسم التفاعلي على Canvas
LOCATIONS: Dict[str, Tuple[int, int]] = {
    "قلعة قايتباي": (110, 140),
    "بحري": (150, 185),
    "المنشية": (210, 220),
    "محطة الرمل": (260, 210),
    "محطة مصر": (235, 295),
    "الأزاريطة": (300, 225),
    "مكتبة الإسكندرية": (345, 200),
    "الشاطبي": (335, 250),
    "كامب شيزار": (380, 270),
    "الإبراهيمية": (420, 245),
    "سبورتنج": (455, 275),
    "كليوباترا": (490, 260),
    "سيدي جابر": (525, 295),
    "سموحة": (475, 365),
    "أبيس": (365, 455),
    "كفر عبده": (545, 245),
    "رشدي": (575, 215),
    "ستانلي": (605, 185),
    "جليم": (635, 165),
    "سان ستيفانو": (665, 145),
    "سيدي بشر": (700, 130),
    "المنتزه": (730, 95),
}

# قائمة الطرق: (المعلم الأول u، المعلم الثاني v، المسافة بالكيلومتر cost، الحالة status: "open" أو "closed")
ROADS: List[Dict] = [
    {"u": "قلعة قايتباي", "v": "بحري", "cost": 3.5, "status": "open"},
    {"u": "بحري", "v": "المنشية", "cost": 4.2, "status": "open"},
    {"u": "المنشية", "v": "محطة الرمل", "cost": 2.0, "status": "open"},
    {"u": "المنشية", "v": "محطة مصر", "cost": 4.5, "status": "open"},
    {"u": "محطة الرمل", "v": "الأزاريطة", "cost": 3.0, "status": "open"},
    {"u": "محطة الرمل", "v": "محطة مصر", "cost": 3.8, "status": "open"},
    {"u": "محطة مصر", "v": "الأزاريطة", "cost": 4.0, "status": "open"},
    {"u": "محطة مصر", "v": "سموحة", "cost": 9.5, "status": "open"},
    {"u": "محطة مصر", "v": "أبيس", "cost": 11.0, "status": "open"},
    {"u": "الأزاريطة", "v": "مكتبة الإسكندرية", "cost": 2.2, "status": "open"},
    {"u": "الأزاريطة", "v": "الشاطبي", "cost": 2.5, "status": "open"},
    {"u": "مكتبة الإسكندرية", "v": "الشاطبي", "cost": 2.4, "status": "open"},
    {"u": "الشاطبي", "v": "كامب شيزار", "cost": 3.2, "status": "open"},
    {"u": "كامب شيزار", "v": "الإبراهيمية", "cost": 3.1, "status": "open"},
    {"u": "كامب شيزار", "v": "سموحة", "cost": 6.4, "status": "open"},
    {"u": "الإبراهيمية", "v": "سبورتنج", "cost": 2.3, "status": "open"},
    {"u": "الإبراهيمية", "v": "سموحة", "cost": 5.2, "status": "open"},
    {"u": "سبورتنج", "v": "كليوباترا", "cost": 2.1, "status": "open"},
    {"u": "كليوباترا", "v": "سيدي جابر", "cost": 2.8, "status": "open"},
    {"u": "كليوباترا", "v": "كفر عبده", "cost": 3.4, "status": "open"},
    {"u": "سيدي جابر", "v": "سموحة", "cost": 4.5, "status": "open"},
    {"u": "سيدي جابر", "v": "كفر عبده", "cost": 3.0, "status": "open"},
    {"u": "سموحة", "v": "أبيس", "cost": 7.8, "status": "open"},
    {"u": "كفر عبده", "v": "رشدي", "cost": 2.9, "status": "open"},
    {"u": "رشدي", "v": "ستانلي", "cost": 2.2, "status": "open"},
    {"u": "ستانلي", "v": "جليم", "cost": 2.0, "status": "open"},
    {"u": "جليم", "v": "سان ستيفانو", "cost": 2.3, "status": "open"},
    {"u": "سان ستيفانو", "v": "سيدي بشر", "cost": 3.8, "status": "open"},
    {"u": "سيدي بشر", "v": "المنتزه", "cost": 4.6, "status": "open"},
    {"u": "سموحة", "v": "سان ستيفانو", "cost": 8.2, "status": "open"},
]


def get_road_label(road: Dict) -> str:
    """إرجاع وصف نصي للطريق لعرضه في قائمة الإغلاق/الفتح."""
    state_ar = "مفتوح" if road["status"] == "open" else "مغلق"
    return f"{road['u']} <-> {road['v']} ({road['cost']} km | {state_ar})"


def toggle_road_status(u: str, v: str) -> Optional[str]:
    """تبديل حالة الطريق بين open و closed في الاتجاهين."""
    for road in ROADS:
        if (road["u"] == u and road["v"] == v) or (road["u"] == v and road["v"] == u):
            road["status"] = "closed" if road["status"] == "open" else "open"
            return road["status"]
    return None


def reset_all_roads() -> None:
    """إعادة فتح جميع الطرق."""
    for road in ROADS:
        road["status"] = "open"


def build_graph(include_closed: bool = False) -> Dict[str, List[Tuple[str, float, bool]]]:
    """
    بناء شبكة الجيران لكل عقدة:
    graph[node] = [(neighbor, cost_km, is_open), ...]
    """
    graph: Dict[str, List[Tuple[str, float, bool]]] = {loc: [] for loc in LOCATIONS}
    for road in ROADS:
        u, v, cost, status = road["u"], road["v"], float(road["cost"]), road["status"]
        is_open = status == "open"
        if include_closed or is_open:
            graph[u].append((v, cost, is_open))
            graph[v].append((u, cost, is_open))
    return graph


def euclidean_pixel_distance(node_a: str, node_b: str) -> float:
    """المسافة الإقليدية بالبكسل بين إحداثيي نقطتين على الخريطة."""
    x1, y1 = LOCATIONS[node_a]
    x2, y2 = LOCATIONS[node_b]
    return math.hypot(x2 - x1, y2 - y1)

