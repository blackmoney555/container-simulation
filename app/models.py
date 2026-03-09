from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Literal


class PackType(str, Enum):
    CARTON = "carton"
    PALLET = "pallet"
    REEL = "reel"
    COIL = "coil"


@dataclass
class SKU:
    skuId: str
    name: str
    packType: PackType
    weightKg: float
    length: float | None = None
    width: float | None = None
    height: float | None = None
    outerDiameter: float | None = None
    stackable: bool = True
    compressible: bool = False
    packingFactor: float = 1.0

    @classmethod
    def from_dict(cls, payload: dict) -> "SKU":
        data = dict(payload)
        data["packType"] = PackType(data["packType"])
        return cls(**data)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["packType"] = self.packType.value
        return data


@dataclass
class Container:
    containerId: str
    name: str
    innerLength: float
    innerWidth: float
    innerHeight: float
    maxPayloadKg: float

    @classmethod
    def from_dict(cls, payload: dict) -> "Container":
        return cls(**payload)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class QuoteLine:
    skuId: str
    quantity: int


@dataclass
class CBMQuoteRequest:
    lines: list[QuoteLine]
    dimDivisor: float = 6000.0


@dataclass
class CBMLineResult:
    skuId: str
    quantity: int
    unitDimensionsMm: tuple[float, float, float]
    unitVolumeCbm: float
    totalVolumeCbm: float
    unitDimWeightKg: float
    totalActualWeightKg: float


@dataclass
class CBMQuoteResponse:
    lines: list[CBMLineResult]
    totalVolumeCbm: float
    totalActualWeightKg: float
    totalDimWeightKg: float


@dataclass
class SimulateRequestLine:
    skuId: str
    quantity: int


@dataclass
class SimulateRequest:
    containerId: str
    lines: list[SimulateRequestLine]
    sortBy: Literal["volume_desc"] = "volume_desc"


@dataclass
class Placement:
    skuId: str
    x: float
    y: float
    z: float
    length: float
    width: float
    height: float


@dataclass
class Unplaced:
    skuId: str
    reason: str


@dataclass
class SimulateResponse:
    containerId: str
    placed: list[Placement]
    unplaced: list[Unplaced]
    usedVolumeCbm: float
    fillRate: float
    usedWeightKg: float
