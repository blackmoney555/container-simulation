from app.models import Container, PackType, SKU
from app.services.packer import simulate_pack


def test_pack_success_basic():
    container = Container(
        containerId="C1",
        name="small",
        innerLength=1000,
        innerWidth=1000,
        innerHeight=1000,
        maxPayloadKg=1000,
    )
    sku = SKU(
        skuId="BOX",
        name="box",
        packType=PackType.CARTON,
        length=500,
        width=500,
        height=500,
        weightKg=10,
        stackable=True,
    )

    packed, unplaced, used_weight = simulate_pack(container, [(sku, 2)])
    assert len(packed) == 2
    assert len(unplaced) == 0
    assert used_weight == 20


def test_non_stackable_prevents_top_placement():
    container = Container(
        containerId="C2",
        name="stack-check",
        innerLength=1000,
        innerWidth=1000,
        innerHeight=1000,
        maxPayloadKg=1000,
    )
    non_stackable = SKU(
        skuId="NST",
        name="non-stackable box",
        packType=PackType.CARTON,
        length=1000,
        width=1000,
        height=500,
        weightKg=100,
        stackable=False,
    )
    top_box = SKU(
        skuId="TOP",
        name="top candidate",
        packType=PackType.CARTON,
        length=1000,
        width=1000,
        height=500,
        weightKg=50,
        stackable=True,
    )

    packed, unplaced, _ = simulate_pack(container, [(non_stackable, 1), (top_box, 1)])
    assert len(packed) == 1
    assert packed[0].sku_id == "NST"
    assert len(unplaced) == 1
    assert unplaced[0][0] == "TOP"
    assert unplaced[0][1] == "no_space"
