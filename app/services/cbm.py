from __future__ import annotations

from app.models import PackType, SKU


def sku_dimensions_mm(sku: SKU, apply_compression: bool = True) -> tuple[float, float, float]:
    if sku.packType in {PackType.REEL, PackType.COIL}:
        if sku.outerDiameter is None or sku.width is None:
            raise ValueError(f"SKU {sku.skuId}: reel/coil requires outerDiameter and width")
        l, w, h = sku.outerDiameter, sku.outerDiameter, sku.width
    else:
        if sku.length is None or sku.width is None or sku.height is None:
            raise ValueError(f"SKU {sku.skuId}: carton/pallet requires length/width/height")
        l, w, h = sku.length, sku.width, sku.height

    if apply_compression and sku.compressible:
        scale = sku.packingFactor ** (1.0 / 3.0)
        return (l * scale, w * scale, h * scale)
    return (l, w, h)


def volume_cbm(mm_dimensions: tuple[float, float, float]) -> float:
    l, w, h = mm_dimensions
    return (l * w * h) / 1_000_000_000.0


def dimensional_weight_kg(mm_dimensions: tuple[float, float, float], dim_divisor: float = 6000.0) -> float:
    l, w, h = mm_dimensions
    cm3 = (l * w * h) / 1000.0
    return cm3 / dim_divisor
