# DPP-4 후보 도킹 인수인계 — 스크리닝을 다시 돌리지 않고 이어가기

**다른 AI에 전달할 요청문:** “이 문서와 프로젝트 폴더를 읽고, 아래 ID 기준으로 기존 결과와 미평가 후보를 먼저 구분해 줘. 기본 범위는 본 분석용 100개다. 이미 완료된 계산은 검산만 하고, 도킹 확대 요청 시에만 지정한 후보 수만큼 별도 결과 폴더에서 실행해 줘. 성공·준비 실패·미평가를 분리해 보고해 줘.”

## 1. 어디서부터 시작하나?

이 프로젝트는 제2형 당뇨병의 경구용 사람 DPP-4 억제 후보를 찾는 수업용 가상 스크리닝이다. 아래는 계획이 아닌 **실행된 단계**다. 경로는 프로젝트 루트(기존 PC: `D:\deep_learning\기말고사`) 기준이다. 다른 PC에서는 이 문서만 보내지 말고 아래의 `experiment/scripts/`와 `experiment/results/` 해당 파일도 전달한다.

|단계|남은 수|의미|
|---|---:|---|
|ChEMBL 37 → 구조 정리|2,897,819 → 2,789,237|중복 108,567, 처리 실패 15를 분리|
|물성·구조 필터 → 골격 대표|2,038,164 → 845,689|고리, Ro5 위반 ≤1, MW 150~500, 중원자 10~40, PAINS 경고 없음. 골격별 최대 두 개를 Ro5 위반 오름차순 → QED 내림차순 → ID 오름차순으로 선정|
|예측 logS ≥ −4|279,407|용해도 통과 집합 전체에서 활성·ADMET을 각각 계산함|
|활성과 기본 ADMET 동시 통과|5,740|예측 pIC50 ≥6, hERG·AMES·DILI 각각 ≤0.5|
|경구 도킹 우선군|4,970|추가로 HIA_Hou ≥0.5, Bioavailability_Ma ≥0.5, CYP3A4_Veith ≤0.5. 나머지 770은 후순위이지 도킹 실패가 아님|
|본 분석용 선정 → 도킹 성공|100 → 93|서로 다른 골격 100개. 92개 새 계산, 1개 파일럿 재사용. 7개는 준비 실패|

## 2. 필요한 입력과 코호트 복원

- **기존 본 분석 100개**: `experiment/results/main100_ph74/selection.csv`가 확정 목록이다. `chembl_id`, `smiles`, `scaffold`, `pred_pIC50`를 읽는다. 같은 폴더의 `results.csv` 및 `*_poses.sdf`와 ID로 대조한다. **기존 파일이 있는 이 프로젝트에서 100개 도킹은 이미 끝났다.**
- **우선군 4,970개로 확장할 때만**: `experiment/results/screen/pass4a_models/joint_predictions.csv`에서 `pass_joint=True` 및 위 경구 조건 세 개를 적용한다. `experiment/results/screen/stage3_representatives.csv`의 `parent_smiles, scaffold_id`를 `chembl_id`로 1:1 결합한다. 행 순서로 결합하지 않는다. 조인 후 4,970개 고유 ID인지 확인하고 SMILES 누락·중복 키가 있으면 중단한다.
- **100개 선정 규칙**: 4,970개에서 `in_training=True` 또는 `known_measured=True`인 구조를 분리한 후, `pred_pIC50` 내림차순 → `chembl_id` 오름차순으로 정렬한다. 이 순서대로 각 골격의 첫 분자만 취해 100개를 선정했다. 실측 목록에 없다는 것이 신규성의 증명은 아니다.
- **중복 실행 방지**: `experiment/results/pilot_ph74/pilot.csv`와 `main100_ph74/results.csv`의 성공 ID 합집합을 사용한다. 파일럿 20개와 본 분석 성공 93개 중 1개 중복 → 성공한 고유 후보 112개. 준비 실패 7개까지 포함하면 119개에 시도했으며, 같은 4,970개 내 미시도는 4,851개다. 실패는 원래 사유를 유지하고 해결을 위한 별도 실행으로만 재시도한다.

## 3. 검증된 도킹 설정 — 모델·포켓 고정

수용체는 사람 DPP-4, 구조는 [2RGU](https://www.rcsb.org/structure/2RGU), 기준 리간드는 리나글립틴 `356`(auth A:901)이다. `experiment/results/pilot_ph74/receptor.pdb`는 사슬 A에서 준비한 수용체, `native.sdf`는 **도킹 입력 후보가 아니라 탐색 상자의 기준인 실험 좌표**다. 원본 및 이전 검증은 `experiment/results/redock_2rgu/`에 있다. 초기 설계안의 다른 PDB ID를 쓰지 않는다.

- `experiment/scripts/pilot_ph74.py`의 `prep`, `dock` 함수를 기준으로 한다. Open Babel 3.1.0 `CorrectForPH(7.4)`로 리간드의 대표 양성자화 상태 선택 → RDKit 2026.03.6으로 원자·입체구조 검산 → 수소 추가, seed 13으로 3D 생성, MMFF 최대 1,000회 최적화. 전체 용매나 단백질의 pH가 시뮬레이션된 것이 아니다.
- GNINA Docker `gnina/gnina:v1.3.3`, CPU 4, GPU 미사용. 기존 Windows 시스템의 GPU는 Intel Iris Xe였다. 새 환경에서 Docker 엔진·이미지 및 Python의 RDKit/Open Babel/NumPy 가용성을 먼저 확인한다.
- 기준약 검증: `experiment/results/pilot_ph74/gate.json`. pH 7.4 형식전하 +1, CNN 1위 자세의 실험 대비 중원자 RMSD 1.526 Å, 게이트 <2 Å 통과. 과거 pH 미보정 1.483 Å와 혼동하지 않는다. 설정을 바꾸면 기준약부터 검증한다. 기준약 점수는 신규 후보의 합격선이 아니다.

## 4. 재현 실행과 범위 확대는 별개다

기존 100개를 **빈 결과 경로에서 재현**하거나 동일 저장소에서 체크포인트 상태를 확인할 때 PowerShell 예시:

```powershell
Set-Location 'D:\deep_learning\기말고사'
docker version
docker image inspect gnina/gnina:v1.3.3 --format '{{.Id}}'
python -c "from rdkit import rdBase; from openbabel import openbabel as ob; import numpy; print(rdBase.rdkitVersion, ob.OBReleaseVersion())"
python experiment/scripts/main100_ph74.py
```

`main100_ph74.py`는 `pilot_ph74.py`를 가져오고 기존 `gate.json` 통과를 요구한다. 새 PC에서는 파일럿의 `gate.json`, `receptor.pdb`, `native.sdf`, `pilot.csv`와 재사용할 성공 ID의 입력·자세·로그를 함께 가져온다. 기존 스크립트는 결과 행이 있으면 실패 행도 건너뛰므로 **기록된 성공의 자세 파일이 실제 존재하는지 별도 검산**한다. 독립 재현 시 원본 출력은 보존하고 프로젝트 사본을 쓴다. 판정 기준이나 포켓 파일이 빠졌다면 임의 기본값으로 진행하지 않는다.

**4,970개 확대 실행은 위 명령의 기능이 아니다.** 확대 요청이 있으면 기존 100개용 코드를 덮어쓰지 말고 별도 실행 목록과 폴더를 쓴다. 성공한 ID 및 동일 설정의 자세 파일은 재사용하고, 신규 후보만 위 `prep`/`dock` 규칙으로 처리한다. 물질별 입력 SDF를 생성한 뒤 컨테이너 내 `/work`에 수용체·포켓·입력 파일을 마운트한 상태에서 쓰는 GNINA 명령 형태는 다음과 같다(`ID`는 해당 ChEMBL ID로 치환).

```text
gnina -r receptor.pdb -l ID_in.sdf --autobox_ligand native.sdf --autobox_add 4 --seed 13 --cpu 4 --no_gpu --exhaustiveness 8 --num_modes 9 -o ID_poses.sdf
```

파일럿 실측 평균 22.8초/개. 전체 4,970개를 처음부터 순차 처리하면 약 31.5시간이며, 보장 시간이 아니다. 사용자가 지정한 예산을 초과하는 전수 도킹을 자동 시작하지 않는다.

## 5. 산출물과 검산

ID별 `원본 SMILES / pH 처리 SMILES / 전하 / 골격 / 예측 pIC50 / 상태 / 실패 사유 / 대표 CNNscore / 같은 자세의 affinity / 입력·자세 파일 / 실행 시간`을 남긴다. 대표 자세는 CNNscore가 가장 높은 자세. 서로 다른 자세에서 최고 점수만 따와 합치지 않는다. 성공 수 + 준비 실패 + 도킹 실패 = 시도한 수인지 확인한다. 점수와 자세가 없는 후보는 0점이 아니다. CNNscore는 자세 평가, affinity는 경험적 계산값이지 실측 약효가 아니다.

기존 결과 해석은 `experiment/results/finalist_review/summary.csv` 및 `skill/dpp4-screening-report/SKILL.md` 참조. 93개 중 사후 검토 4개, 실험 우선 후보 3개, 보류 1개. 추가 후보를 도킹한다면 이 결론을 그대로 복사하지 말고 새 비교 분모와 선정 이유를 명시한다. pH 6.4~8.4 분석은 상세 검토 단계에서만 수행했으며 기존 4개에는 추가 대표 상태가 없었다.
