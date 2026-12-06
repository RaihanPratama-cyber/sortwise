"""SortWise: explainable waste sorting, contamination guard, collection planning.

Stdlib only. Rules are transparent so a campus or neighbourhood operator can
audit every decision instead of trusting a black box.
"""
from dataclasses import dataclass, field
import json, math

STREAMS = ("recycle", "compost", "reuse", "hazardous", "landfill")

# material -> (stream, base confidence, note)
MATERIAL_RULES = {
    "pet bottle": ("recycle", 0.97, "PET #1, rinse and cap off"),
    "hdpe jug": ("recycle", 0.96, "HDPE #2"),
    "aluminium can": ("recycle", 0.98, "metal, high scrap value"),
    "glass jar": ("recycle", 0.94, "glass, remove lid"),
    "cardboard": ("recycle", 0.95, "dry corrugated board"),
    "newspaper": ("recycle", 0.93, "dry paper"),
    "food scraps": ("compost", 0.96, "organic, no plastic film"),
    "coffee grounds": ("compost", 0.97, "organic"),
    "yard leaves": ("compost", 0.95, "organic"),
    "old clothes": ("reuse", 0.90, "donate if wearable"),
    "working phone": ("reuse", 0.88, "refurbish before e-waste"),
    "battery": ("hazardous", 0.99, "never landfill, fire risk"),
    "paint can": ("hazardous", 0.95, "chemical residue"),
    "fluorescent tube": ("hazardous", 0.97, "mercury vapour"),
    "styrofoam": ("landfill", 0.90, "no local recycling stream"),
    "chip bag": ("landfill", 0.92, "multi-layer film"),
    "ceramic mug": ("landfill", 0.85, "broken ceramic contaminates glass"),
}
CONTAMINANTS = {"greasy", "wet", "food-soiled", "chemical", "mixed-material"}

@dataclass
class Item:
    name: str
    material: str
    weight_kg: float
    tags: tuple = ()

@dataclass
class Decision:
    item: str
    stream: str
    confidence: float
    reasons: list = field(default_factory=list)

def classify(item: Item) -> Decision:
    key = item.material.strip().lower()
    if key not in MATERIAL_RULES:
        return Decision(item.name, "landfill", 0.40,
                        [f"unknown material '{item.material}', safe default landfill, flag for review"])
    stream, conf, note = MATERIAL_RULES[key]
    reasons = [note]
    tags = {t.lower() for t in item.tags}
    if "wet" in tags and key in ("cardboard", "newspaper") and not (tags & {"greasy", "food-soiled", "chemical"}):
        return Decision(item.name, "compost", 0.80,
                        reasons + ["wet paper loses fibre value, compost instead"])
    bad = tags & CONTAMINANTS
    if bad and stream == "recycle":
        # Contamination is the number one reason recycling loads get rejected.
        if "chemical" in bad:
            return Decision(item.name, "hazardous", 0.93,
                            reasons + ["chemical contamination overrides recycling"])
        return Decision(item.name, "landfill", 0.88,
                        reasons + [f"contaminated ({', '.join(sorted(bad))}), would spoil the recycling load"])
    if bad and stream == "compost" and "mixed-material" in bad:
        return Decision(item.name, "landfill", 0.86,
                        reasons + ["mixed material cannot compost cleanly"])
    if "wet" in tags and key in ("cardboard", "newspaper"):
        return Decision(item.name, "compost", 0.80,
                        reasons + ["wet paper loses fibre value, compost instead"])
    return Decision(item.name, stream, conf, reasons)

def audit(items):
    decisions = [classify(i) for i in items]
    by_stream = {s: 0.0 for s in STREAMS}
    for item, d in zip(items, decisions):
        by_stream[d.stream] += item.weight_kg
    total = sum(by_stream.values()) or 1.0
    diverted = total - by_stream["landfill"]
    return {
        "decisions": decisions,
        "kg_by_stream": {k: round(v, 2) for k, v in by_stream.items()},
        "total_kg": round(total, 2),
        "diversion_rate": round(diverted / total, 4),
        "review": [d.item for d in decisions if d.confidence < 0.6],
    }

@dataclass
class Bin:
    name: str
    stream: str
    capacity_kg: float
    fill_kg: float
    daily_kg: float
    x: float
    y: float

    @property
    def days_until_full(self):
        if self.daily_kg <= 0:
            return math.inf
        return max(0.0, (self.capacity_kg - self.fill_kg) / self.daily_kg)

def collection_plan(bins, horizon_days=2.0):
    """Pick bins that overflow within horizon, order by nearest neighbour."""
    due = [b for b in bins if b.days_until_full <= horizon_days]
    route, remaining, cx, cy, dist = [], list(due), 0.0, 0.0, 0.0
    while remaining:
        nxt = min(remaining, key=lambda b: math.hypot(b.x - cx, b.y - cy))
        dist += math.hypot(nxt.x - cx, nxt.y - cy)
        cx, cy = nxt.x, nxt.y
        route.append({"bin": nxt.name, "stream": nxt.stream,
                      "days_until_full": round(nxt.days_until_full, 2),
                      "collect_kg": round(nxt.fill_kg, 1)})
        remaining.remove(nxt)
    return {"route": route, "distance_km": round(dist, 2),
            "skipped": [b.name for b in bins if b not in due]}

def load_items(path):
    with open(path, encoding="utf-8") as f:
        return [Item(d["name"], d["material"], d["weight_kg"], tuple(d.get("tags", [])))
                for d in json.load(f)]

def load_bins(path):
    with open(path, encoding="utf-8") as f:
        return [Bin(**d) for d in json.load(f)]

if __name__ == "__main__":
    import sys
    items = load_items(sys.argv[1] if len(sys.argv) > 1 else "data/campus_items.json")
    result = audit(items)
    for d in result["decisions"]:
        print(f"{d.item:28s} -> {d.stream:9s} ({d.confidence:.0%}) {'; '.join(d.reasons)}")
    print(json.dumps({k: v for k, v in result.items() if k != "decisions"}, indent=2))
    bins = load_bins("data/bins.json")
    print(json.dumps(collection_plan(bins), indent=2))
