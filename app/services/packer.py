from __future__ import annotations

from dataclasses import dataclass

from app.models import Container, SKU
from app.services.cbm import sku_dimensions_mm, volume_cbm


@dataclass
class Space:
    x: float
    y: float
    z: float
    l: float
    w: float
    h: float


@dataclass
class PackedItem:
    sku_id: str
    x: float
    y: float
    z: float
    l: float
    w: float
    h: float


@dataclass
class Candidate:
    sku: SKU
    l: float
    w: float
    h: float


def _fits(space: Space, item: Candidate) -> bool:
    return item.l <= space.l and item.w <= space.w and item.h <= space.h


def _contained(a: Space, b: Space) -> bool:
    return (
        a.x >= b.x
        and a.y >= b.y
        and a.z >= b.z
        and a.x + a.l <= b.x + b.l
        and a.y + a.w <= b.y + b.w
        and a.z + a.h <= b.z + b.h
    )


def _prune(spaces: list[Space]) -> list[Space]:
    pruned: list[Space] = []
    for i, si in enumerate(spaces):
        if si.l <= 0 or si.w <= 0 or si.h <= 0:
            continue
        is_contained = False
        for j, sj in enumerate(spaces):
            if i == j:
                continue
            if _contained(si, sj):
                is_contained = True
                break
        if not is_contained:
            pruned.append(si)
    return pruned


def simulate_pack(container: Container, sku_qty: list[tuple[SKU, int]]) -> tuple[list[PackedItem], list[tuple[str, str]], float]:
    candidates: list[Candidate] = []
    for sku, qty in sku_qty:
        l, w, h = sku_dimensions_mm(sku, apply_compression=True)
        for _ in range(qty):
            candidates.append(Candidate(sku=sku, l=l, w=w, h=h))

    candidates.sort(key=lambda c: c.l * c.w * c.h, reverse=True)

    spaces: list[Space] = [
        Space(
            x=0,
            y=0,
            z=0,
            l=container.innerLength,
            w=container.innerWidth,
            h=container.innerHeight,
        )
    ]
    packed: list[PackedItem] = []
    unplaced: list[tuple[str, str]] = []
    used_weight = 0.0

    for item in candidates:
        if used_weight + item.sku.weightKg > container.maxPayloadKg:
            unplaced.append((item.sku.skuId, "payload_exceeded"))
            continue

        place_idx = -1
        for idx, sp in enumerate(spaces):
            if _fits(sp, item):
                place_idx = idx
                break

        if place_idx < 0:
            unplaced.append((item.sku.skuId, "no_space"))
            continue

        sp = spaces.pop(place_idx)
        packed.append(
            PackedItem(
                sku_id=item.sku.skuId,
                x=sp.x,
                y=sp.y,
                z=sp.z,
                l=item.l,
                w=item.w,
                h=item.h,
            )
        )
        used_weight += item.sku.weightKg

        right = Space(sp.x + item.l, sp.y, sp.z, sp.l - item.l, sp.w, sp.h)
        front = Space(sp.x, sp.y + item.w, sp.z, item.l, sp.w - item.w, sp.h)
        spaces.extend([right, front])

        if item.sku.stackable:
            top = Space(sp.x, sp.y, sp.z + item.h, item.l, item.w, sp.h - item.h)
            spaces.append(top)

        spaces = _prune(spaces)

    return packed, unplaced, used_weight


def packed_volume_cbm(items: list[PackedItem]) -> float:
    return sum(volume_cbm((it.l, it.w, it.h)) for it in items)
