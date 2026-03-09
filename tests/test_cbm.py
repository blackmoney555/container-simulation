from app.models import PackType, SKU
from app.services.cbm import dimensional_weight_kg, sku_dimensions_mm, volume_cbm


def test_reel_dimensions_and_cbm_with_compression():
    sku = SKU(
        skuId="R1",
        name="reel",
        packType=PackType.REEL,
        outerDiameter=1000,
        width=500,
        weightKg=50,
        compressible=True,
        packingFactor=0.512,
    )
    dims = sku_dimensions_mm(sku, apply_compression=True)
    # cube root(0.512) = 0.8
    assert dims == (800.0, 800.0, 400.0)
    assert volume_cbm(dims) == 0.256


def test_dimensional_weight_mm_input():
    dims_mm = (1000, 1000, 1000)
    # 1m^3 = 1,000,000 cm3; with divisor 6000 => 166.666...
    dim_weight = dimensional_weight_kg(dims_mm, 6000)
    assert round(dim_weight, 3) == 166.667
