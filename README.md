# OrderLab — Python CI/CD 실습

Ruff · pytest · GitHub Actions · GitHub Pages 로 **테스트 작성 → 자동 검증 → 정적 배포**까지 구성한 실습 저장소입니다.
한 프로젝트(OrderLab)를 다섯 단계로 확장했습니다: 계산 → 검증 → 파일 → API → 배포.

| 항목 | 주소 |
| --- | --- |
| 저장소 | https://github.com/eunnbin/orderlab-project |
| CI 실행 기록 | https://github.com/eunnbin/orderlab-project/actions |
| Pages 배포 보고서 | https://eunnbin.github.io/orderlab-project/ |
| 협업 실습 PR | https://github.com/eunnbin/orderlab-project/pull/1 |

## 프로젝트 구조

```
orderlab-project/
├── .github/workflows/ci-cd.yml   # lint + test(matrix) → deploy(Pages)
├── orderlab/
│   ├── __init__.py
│   ├── pricing.py        # Level 1-2  subtotal / final_total
│   ├── csv_report.py     # Level 3    revenue_from_csv
│   └── api.py            # Level 4    create_app() + /orders, /orders/{id}
├── tests/
│   ├── conftest.py       # sample_csv fixture
│   ├── test_pricing.py
│   ├── test_csv_report.py
│   ├── test_api.py
│   └── test_report.py    # Level 5 보고서 회귀 테스트
├── data/sample_orders.csv
├── generate_report.py    # Level 5  site/index.html 생성
├── requirements-dev.txt
└── pyproject.toml        # ruff / pytest 설정
```

## 실행 방법

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt

ruff check .                       # 정적 분석
ruff format --check .              # 포맷 검사 (수정은 로컬에서 ruff format .)
python -m pytest -q                # 테스트
python -m pytest --cov=orderlab --cov-report=term-missing   # 커버리지
python generate_report.py          # site/index.html 생성
```

결과: 테스트 37개 PASS, `orderlab` 패키지 커버리지 100%.

## 단계별 구현 내용

| Level | 기능 | 테스트 핵심 | 자동화 |
| --- | --- | --- | --- |
| 1 | `subtotal()` 가격 × 수량, 음수 거부 | 정상 · 0 · 음수 (`assert`, `raises`) | Push/PR → `ruff check`, `ruff format --check`, `pytest` |
| 2 | `final_total()` 할인 0–100 %, 할인 후 50,000원 미만 배송비 3,000원 | 49,999 / 50,000 / 50,001 경계값, -1 %·101 % 예외, `parametrize` | CI 가 경계 조건 버그(`<=`) 검출 |
| 3 | `revenue_from_csv()` CSV 매출 집계 | `tmp_path` 로 정상·빈 파일·없는 파일·숫자 오류·열 누락, `sample_csv` fixture | `--cov-report=xml` → `coverage.xml` artifact 업로드 (`if: always()`) |
| 4 | FastAPI `create_app()` + `POST /orders`, `GET /orders/{id}` (`GET /orders` 는 PR #1 에서 추가) | `TestClient` 로 201 / 200 / 404 / 422, 앱별 상태 격리 | `lint` job + `test` job (ubuntu · windows matrix) |
| 5 | `generate_report.py` 정적 보고서 | 보고서 HTML 회귀 테스트 | main Push + CI 성공 시에만 `deploy` (GitHub Pages) |

### 테스트 케이스 설계 (Level 1-2)

| ID | 입력 | 기대 동작 | 범주 |
| --- | --- | --- | --- |
| T1 | 10,000원 × 2개 | 20,000원 | 정상 |
| T2 | 0원 × 3개 | 0원 | 경계 |
| T3 | -100원 × 2개 | `ValueError` | 예외 |
| T4 | (49,999, 1, 0%) | 52,999원 (배송비 포함) | 경계 |
| T5 | (50,000, 1, 0%) | 50,000원 (무료 배송) | 경계 |
| T6 | (50,001, 1, 0%) | 50,001원 | 경계 |
| T7 | (10,000, 2, 10%) | 18,000 + 3,000 = 21,000원 | 정상 |
| T8 | (10,000, 2, 100%) | 0원 (0원은 배송비 없음) | 경계 |
| T9 | 할인 -1 % / 101 % | `ValueError("invalid discount")` | 예외 |

## CI/CD 파이프라인

`.github/workflows/ci-cd.yml`

```
PR → main            : lint + test(ubuntu, windows)               (deploy 실행 안 함)
Push → main          : lint + test(ubuntu, windows) ─PASS→ deploy (GitHub Pages)
                                                     └FAIL→ deploy 건너뜀
```

- `permissions: {contents: read}` 로 기본 권한 최소화, `deploy` job 에만 `pages: write`, `id-token: write`
- `deploy` 조건: `needs: [lint, test]` + `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`
- Settings → Pages → Build and deployment → **GitHub Actions**

## 실패 재현 · 해결 기록

모든 기록은 [Actions](https://github.com/eunnbin/orderlab-project/actions) 에서 확인할 수 있습니다.

| 단계 | 내용 | 결과 | 실행 로그 |
| --- | --- | --- | --- |
| Level 1 | 첫 CI 워크플로 | ✅ 성공 | [#0535](https://github.com/eunnbin/orderlab-project/actions/runs/48353420535) |
| Level 1 | Ruff 실패 유발: 사용하지 않는 `import os` → `ruff check` F401, `ruff format` 실패 | ❌ 실패 | [#5170](https://github.com/eunnbin/orderlab-project/actions/runs/48353515170) |
| Level 1 | pytest 실패 유발: 기댓값 20,000 → 30,000 (Expected / Actual 비교 확인) | ❌ 실패 | [#1704](https://github.com/eunnbin/orderlab-project/actions/runs/48353651704) |
| Level 1 | 기댓값 복구 | ✅ 성공 | [#9582](https://github.com/eunnbin/orderlab-project/actions/runs/48353779582) |
| Level 2 | 테스트 먼저 작성, 조건문 `amount <= 50_000` 버그 → `(50000, 1, 0)` 경계 테스트가 검출 | ❌ 실패 | [#4933](https://github.com/eunnbin/orderlab-project/actions/runs/48353874933) |
| Level 2 | 조건문을 `amount < 50_000` 으로 수정 | ✅ 성공 | [#8578](https://github.com/eunnbin/orderlab-project/actions/runs/48353968578) |
| Level 3 | CSV 집계 + coverage.xml artifact | ✅ 성공 | [#6218](https://github.com/eunnbin/orderlab-project/actions/runs/48354076218) |
| Level 4 | FastAPI + lint / test(ubuntu, windows) 3개 검사 | ✅ 성공 | [#8574](https://github.com/eunnbin/orderlab-project/actions/runs/48354208574) |
| Level 5 | CI 통과 후 Pages 첫 배포 | ✅ 성공 (deploy 실행) | [#0395](https://github.com/eunnbin/orderlab-project/actions/runs/48354390395) |
| PR #1 | 기능 추가 → PR 에서 lint + test 실행 | ✅ 성공 (deploy skipped) | [#7520](https://github.com/eunnbin/orderlab-project/actions/runs/48354787520) |
| PR #1 | PR 에서 테스트 기댓값 오류 재현 | ❌ 실패 (deploy skipped) | [#8878](https://github.com/eunnbin/orderlab-project/actions/runs/48354978878) |
| PR #1 | 기댓값 수정 | ✅ 성공 (deploy skipped) | [#9851](https://github.com/eunnbin/orderlab-project/actions/runs/48355269851) |
| main 병합 | PR #1 병합 → CI 통과 후 배포 | ✅ 성공 (deploy 실행) | [#1358](https://github.com/eunnbin/orderlab-project/actions/runs/48355501358) |
| Level 5 | main 에서 보고서 테스트를 일부러 깨뜨림 | ❌ 실패 (**deploy skipped = 배포 차단**) | [#9914](https://github.com/eunnbin/orderlab-project/actions/runs/48355839914) |
| Level 5 | 테스트 복구 → 배포 재개 | ✅ 성공 (deploy 실행) | [#8409](https://github.com/eunnbin/orderlab-project/actions/runs/48356038409) |

## 슬라이드와 다르게 적용한 점

- 배포 조건의 문자열은 작은따옴표로 작성했습니다 (`'push'`). GitHub Actions 표현식에서 큰따옴표 문자열은 문법 오류입니다.
- `upload-artifact@v7`, `upload-pages-artifact@v5`, `deploy-pages@v5` 등 현재 최신 메이저 버전을 사용했습니다.
- Level 4 matrix 에 `fail-fast: false` 를 두어 한 OS 가 실패해도 다른 OS 결과를 확인할 수 있게 했습니다.
- Level 5 의 단일 `ci-cd.yml` 에 Level 3-4 의 커버리지 artifact 와 OS matrix 를 그대로 유지했습니다.

## 셀프 리뷰 체크리스트

- [x] 정상 / 예외 / 경계값 테스트와 fixture 포함
- [x] `ruff check .` / `ruff format --check .` PASS
- [x] Push 와 PR 에서 lint + pytest 자동 실행
- [x] main Push 에서 CI 성공 후 Pages 배포
- [x] 테스트 FAIL 시 배포 미실행 확인
- [x] 로컬 PASS 와 GitHub Actions PASS 일치
