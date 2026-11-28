"""Compare two Unreal actor inventory JSON files without modifying either file.

Transforms use Unreal units and the explicit [roll, pitch, yaw] degree order.
This is a structural diagnostic, not a geometry/collision or runtime validator.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

IDENTITIES = ("id", "path", "name", "label")
TRANSFORMS = ("loc", "rot", "scale")
METADATA = ("class", "mesh", "folder")


def parse_snapshot(data: Any) -> tuple[str | None, list[dict[str, Any]]]:
    """Accept legacy arrays and the documented object wrapper."""
    world = None
    if isinstance(data, dict):
        world = data.get("world")
        if world is not None and (not isinstance(world, str) or not world.strip()):
            raise ValueError("world must be a non-empty string when provided")
        data = data.get("actors")
    if not isinstance(data, list) or any(not isinstance(a, dict) for a in data):
        raise ValueError("snapshot must be an actor array or object with an actors array")
    return world, data


def _identity_present(actors: list[dict], field: str) -> bool:
    return all(isinstance(a.get(field), str) and bool(a[field].strip()) for a in actors)


def _index(actors: list[dict], field: str) -> dict[str, dict]:
    if not _identity_present(actors, field):
        raise ValueError(f"identity field {field!r} is incomplete")
    result = {}
    for actor in actors:
        key = actor[field]
        if key in result:
            raise ValueError(f"duplicate {field}: {key!r}; export a unique stable actor identity")
        result[key] = actor
    return result


def _select_identity(before: list[dict], after: list[dict], requested: str) -> str:
    if requested != "auto":
        if requested not in IDENTITIES:
            raise ValueError(f"unsupported identity: {requested!r}")
        return requested
    for field in IDENTITIES:
        if _identity_present(before + after, field):
            return field
    raise ValueError("no identity field is present for all actors in both snapshots")


def _vector(actor: dict, field: str) -> tuple[float, float, float] | None:
    value = actor.get(field)
    if value is None:
        return None
    if not isinstance(value, list) or len(value) != 3 or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) for v in value
    ):
        raise ValueError(f"{field} must be a three-number list")
    result = tuple(float(v) for v in value)
    if not all(math.isfinite(v) for v in result):
        raise ValueError(f"{field} must contain finite numbers")
    return result


def _quat(rot: tuple[float, float, float]) -> tuple[float, ...]:
    """FRotator convention: yaw about Z; roll/pitch use UE's opposite sign."""
    r, p, y = (math.radians(math.remainder(v, 360.0)) / 2 for v in rot)
    sr, cr = math.sin(r), math.cos(r)
    sp, cp = math.sin(p), math.cos(p)
    sy, cy = math.sin(y), math.cos(y)
    q = (
        cr * sp * sy - sr * cp * cy,
        -cr * sp * cy - sr * cp * sy,
        cr * cp * sy - sr * sp * cy,
        cr * cp * cy + sr * sp * sy,
    )
    n = math.sqrt(sum(v * v for v in q))
    return tuple(v / n for v in q)


def angular_delta(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    dot = abs(sum(x * y for x, y in zip(_quat(a), _quat(b))))
    if dot >= 1.0 - 1e-15:
        return 0.0
    return math.degrees(2 * math.acos(min(1.0, dot)))


def compare(
    before_data: Any,
    after_data: Any,
    identity: str = "auto",
    position_tolerance: float = 0.01,
    rotation_tolerance: float = 0.01,
    scale_tolerance: float = 0.001,
) -> dict[str, Any]:
    tolerances = {
        "loc": position_tolerance, "rot": rotation_tolerance, "scale": scale_tolerance
    }
    if any(not math.isfinite(v) or v < 0 for v in tolerances.values()):
        raise ValueError("tolerances must be finite and non-negative")
    bw, before = parse_snapshot(before_data)
    aw, after = parse_snapshot(after_data)
    if bw is not None and aw is not None and bw != aw:
        raise ValueError("world identifiers differ; compare the same level")
    field = _select_identity(before, after, identity)
    a, b = _index(before, field), _index(after, field)
    shared = sorted(a.keys() & b.keys())
    added = sorted(b.keys() - a.keys())
    removed = sorted(a.keys() - b.keys())
    changed = {"moved": [], "rotated": [], "scaled": [], "metadata": []}
    incomplete = {k: [] for k in TRANSFORMS + METADATA}

    # Validate all present transform values, even for newly added or missing actors.
    for record in before + after:
        for key in TRANSFORMS:
            _vector(record, key)

    for key in shared:
        old, new = a[key], b[key]
        for prop, kind in zip(TRANSFORMS, ("moved", "rotated", "scaled")):
            v1, v2 = _vector(old, prop), _vector(new, prop)
            if v1 is None or v2 is None:
                incomplete[prop].append(key)
                continue
            delta = angular_delta(v1, v2) if prop == "rot" else math.dist(v1, v2)
            if delta > tolerances[prop] and delta > 1e-7:
                changed[kind].append({"id": key, "before": v1, "after": v2, "delta": delta})
        for prop in METADATA:
            if old.get(prop) is None or new.get(prop) is None:
                incomplete[prop].append(key)
            elif old[prop] != new[prop]:
                changed["metadata"].append({
                    "id": key, "field": prop, "before": old[prop], "after": new[prop]
                })

    return {
        "world_before": bw, "world_after": aw,
        "identity_field": field,
        "identity_warning": "label fallback; verify correspondence" if field == "label" else None,
        "tolerances": tolerances,
        "counts": {
            "before": len(before), "after": len(after), "matched": len(shared),
            "added": len(added), "removed": len(removed),
            **{k: len(v) for k, v in changed.items()},
        },
        "added": added, "removed": removed, **changed,
        "uncomparable": incomplete,
        "uncomparable_counts": {k: len(v) for k, v in incomplete.items()},
        "limitations": [
            "Only recorded fields were compared; unknown fields are not proven equal.",
            "No geometry, collision, material parameters, light properties or runtime validation.",
            "Compare result to the user-approved change plan.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--output", type=Path, help="new JSON report path; never overwrites a file")
    parser.add_argument("--identity", choices=("auto",) + IDENTITIES, default="auto")
    parser.add_argument("--position-tolerance", type=float, default=0.01)
    parser.add_argument("--rotation-tolerance", type=float, default=0.01)
    parser.add_argument("--scale-tolerance", type=float, default=0.001)
    args = parser.parse_args()
    try:
        with args.before.open(encoding="utf-8-sig") as f:
            before = json.load(f)
        with args.after.open(encoding="utf-8-sig") as f:
            after = json.load(f)
        report = compare(before, after, args.identity, args.position_tolerance,
                         args.rotation_tolerance, args.scale_tolerance)
        result = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            # Exclusive creation prevents overwriting either source or other existing reports.
            with args.output.open("x", encoding="utf-8") as f:
                f.write(result)
            print(json.dumps(report["counts"], ensure_ascii=False))
        else:
            print(result, end="")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"comparison failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
