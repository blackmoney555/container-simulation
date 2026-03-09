from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException

from app.models import (
    CBMLineResult,
    CBMQuoteRequest,
    CBMQuoteResponse,
    Container,
    Placement,
    SKU,
    SimulateRequest,
    SimulateResponse,
    Unplaced,
)
from app.services.cbm import dimensional_weight_kg, sku_dimensions_mm, volume_cbm
from app.services.master_store import JsonStore
from app.services.packer import packed_volume_cbm, simulate_pack

app = FastAPI(title="hose-cbm-loader", version="0.1.0")

DATA_DIR = Path(__file__).parent / "data"
sku_store = JsonStore(DATA_DIR / "skus.json")
container_store = JsonStore(DATA_DIR / "containers.json")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/v1/master/skus", response_model=list[SKU])
def list_skus() -> list[SKU]:
    return sku_store.list(SKU)


@app.get("/v1/master/skus/{skuId}", response_model=SKU)
def get_sku(skuId: str) -> SKU:
    sku = sku_store.get(skuId, SKU)
    if sku is None:
        raise HTTPException(status_code=404, detail="SKU not found")
    return sku


@app.put("/v1/master/skus/{skuId}", response_model=SKU)
def upsert_sku(skuId: str, sku: SKU) -> SKU:
    if sku.skuId != skuId:
        raise HTTPException(status_code=400, detail="skuId mismatch")
    return sku_store.upsert(skuId, sku)


@app.delete("/v1/master/skus/{skuId}")
def delete_sku(skuId: str) -> dict[str, bool]:
    return {"deleted": sku_store.delete(skuId)}


@app.get("/v1/master/containers", response_model=list[Container])
def list_containers() -> list[Container]:
    return container_store.list(Container)


@app.get("/v1/master/containers/{containerId}", response_model=Container)
def get_container(containerId: str) -> Container:
    container = container_store.get(containerId, Container)
    if container is None:
        raise HTTPException(status_code=404, detail="Container not found")
    return container


@app.put("/v1/master/containers/{containerId}", response_model=Container)
def upsert_container(containerId: str, container: Container) -> Container:
    if container.containerId != containerId:
        raise HTTPException(status_code=400, detail="containerId mismatch")
    return container_store.upsert(containerId, container)


@app.delete("/v1/master/containers/{containerId}")
def delete_container(containerId: str) -> dict[str, bool]:
    return {"deleted": container_store.delete(containerId)}


@app.post("/v1/cbm/quote", response_model=CBMQuoteResponse)
def quote_cbm(req: CBMQuoteRequest) -> CBMQuoteResponse:
    line_results: list[CBMLineResult] = []
    total_volume = 0.0
    total_actual_weight = 0.0
    total_dim_weight = 0.0

    for line in req.lines:
        sku = sku_store.get(line.skuId, SKU)
        if sku is None:
            raise HTTPException(status_code=404, detail=f"SKU not found: {line.skuId}")

        dims = sku_dimensions_mm(sku, apply_compression=True)
        unit_volume = volume_cbm(dims)
        unit_dim_weight = dimensional_weight_kg(dims, req.dimDivisor)

        total_volume += unit_volume * line.quantity
        total_actual_weight += sku.weightKg * line.quantity
        total_dim_weight += unit_dim_weight * line.quantity

        line_results.append(
            CBMLineResult(
                skuId=sku.skuId,
                quantity=line.quantity,
                unitDimensionsMm=dims,
                unitVolumeCbm=unit_volume,
                totalVolumeCbm=unit_volume * line.quantity,
                unitDimWeightKg=unit_dim_weight,
                totalActualWeightKg=sku.weightKg * line.quantity,
            )
        )

    return CBMQuoteResponse(
        lines=line_results,
        totalVolumeCbm=total_volume,
        totalActualWeightKg=total_actual_weight,
        totalDimWeightKg=total_dim_weight,
    )


@app.post("/v1/pack/simulate", response_model=SimulateResponse)
def simulate(req: SimulateRequest) -> SimulateResponse:
    container = container_store.get(req.containerId, Container)
    if container is None:
        raise HTTPException(status_code=404, detail="Container not found")

    sku_qty: list[tuple[SKU, int]] = []
    for line in req.lines:
        sku = sku_store.get(line.skuId, SKU)
        if sku is None:
            raise HTTPException(status_code=404, detail=f"SKU not found: {line.skuId}")
        sku_qty.append((sku, line.quantity))

    packed, unplaced, used_weight = simulate_pack(container, sku_qty)
    used_volume = packed_volume_cbm(packed)
    container_volume = volume_cbm((container.innerLength, container.innerWidth, container.innerHeight))
    fill_rate = 0.0 if container_volume == 0 else used_volume / container_volume

    return SimulateResponse(
        containerId=container.containerId,
        placed=[
            Placement(
                skuId=p.sku_id,
                x=p.x,
                y=p.y,
                z=p.z,
                length=p.l,
                width=p.w,
                height=p.h,
            )
            for p in packed
        ],
        unplaced=[Unplaced(skuId=sku_id, reason=reason) for sku_id, reason in unplaced],
        usedVolumeCbm=used_volume,
        fillRate=fill_rate,
        usedWeightKg=used_weight,
    )
