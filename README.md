# hose-cbm-loader

호스/나선호스 제품을 대상으로 **CBM 계산**과 **3D 적재 시뮬레이션(MVP)**을 제공하는 FastAPI 프로젝트입니다.

## 핵심 특징
- 단위: 치수(mm), 무게(kg), 부피(CBM, m^3)
- PackType:
  - carton/pallet: 직육면체 치수로 계산 및 적재
  - reel/coil: `outerDiameter × outerDiameter × width`를 bounding box로 적재
- compressible SKU:
  - `packingFactor(0~1)`를 `factor^(1/3)`로 치수에 반영하여 압축/변형을 근사
- 3D maximal spaces(guillotine split) 기반 휴리스틱 적재

## 빠른 시작

### 1) 설치
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) 서버 실행
```bash
uvicorn app.main:app --reload
```

### 3) 테스트
```bash
pytest -q
```

## API
- `GET /health`
- `GET /v1/master/skus`
- `GET /v1/master/skus/{skuId}`
- `PUT /v1/master/skus/{skuId}`
- `DELETE /v1/master/skus/{skuId}`
- `GET /v1/master/containers`
- `GET /v1/master/containers/{containerId}`
- `PUT /v1/master/containers/{containerId}`
- `DELETE /v1/master/containers/{containerId}`
- `POST /v1/cbm/quote`
- `POST /v1/pack/simulate`
