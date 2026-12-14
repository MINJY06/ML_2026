# 저장소에 포함하지 않은 대용량 파일

GitHub 파일 크기 제한(100 MB) 때문에 아래 파일은 커밋하지 않았다. 이 파일들이 없어도 보고서에 필요한 수치는 커밋된 요약·점수 파일에서 읽을 수 있다(`experiment/results/full4970/analysis/scored_all.csv`, `experiment/results/screen/counts.csv`, `experiment/results/screen/pass4a_models/joint_predictions.csv` 등). 아래 파일이 필요한 단계는 재생성 명령을 실행해야 한다. 파일이 없다고 해서 그 값을 추정하지 않는다.

| 파일 | 크기(MB) | SHA256 | 재생성 |
|---|---:|---|---|
| `experiment/inputs/chembl_37_chemreps.txt.gz` | 293 | `ea6181ce8dc7af41974e35b92e1febb0c9dcbe2c62f7ccc4a5d983ac19f696e7` | python experiment/scripts/download_chembl.py (official ChEMBL 37; SHA256 in skill/chembl_37_checksums.txt) |
| `chembl_37_id_smiles/chembl_37_id_smiles.txt` | 213 | `dac8af44afb68c7fa7e84c055a6ffd485004850866023d31e81c26ef259420a7` | decompressed id/SMILES columns of the chemreps file above |
| `experiment/results/deduplicated/unique_parents.csv` | 388 | `14cc4d9e5b4ad2491c1c4d647b47b7963372b7329c85d939aaed3365e46acfb0` | python experiment/scripts/deduplicate.py |
| `experiment/results/screen/stage2_descriptors.csv` | 343 | `fa1e886a85b3eb56b21da177d999ae69218ee53b72f5765311f912c71ef8f105` | python experiment/scripts/filter_stage1_3.py |
| `experiment/results/screen/stage3_representatives.csv` | 146 | `38503f4782395c439706a6cde279a2196dc25c4da16c7f7c4f46cc65db2a8219` | python experiment/scripts/filter_stage1_3.py |
| `experiment/results/screen/stage4a_solubility.csv` | 87 | `ad0e92d4d9d320098318594f5f228ae584677b41cca3548972d31a367df7888b` | python experiment/scripts/stage4a_solubility.py |
| `experiment/results/full/scaffolds.sqlite` | 1230 | `c92b80f3a8825a46511772c00ff1e1a0de557fba773a3badf36a9cbf4a086506` | python experiment/scripts/scaffold_pipeline.py --workers 4 |
| `experiment/results/full/molecule_scaffolds.csv` | 707 | `b35c23572a9667d801091329def654abd675ffb63807db4237b1c10520562bc6` | python experiment/scripts/scaffold_pipeline.py --workers 4 |
| `experiment/results/full/scaffold_groups.csv` | 111 | `bd5345c636a87b7cbad929fc280849157a153b6542b17ab43e25cf8b03fda114` | python experiment/scripts/scaffold_pipeline.py --workers 4 |

## 후보별 도킹 파일

`experiment/results/full4970/`의 후보별 `*_in.sdf`, `*_poses.sdf`, `*.log`(약 14,000개)는 커밋하지 않았다. 최종 5개와 예비 1개의 자세 파일은 커밋했다. 나머지는 `experiment/scripts/dock_full4970.py`로 재생성한다(Docker와 GPU 필요, 약 7시간). 점수는 `results.csv`에 있다. 이전 단계의 첫 100개 도킹 폴더(`main100_ph74/`)는 폐기해서 저장소에 없다. 그 성공 결과는 이미 `results.csv`에 합쳐져 있고, 처음부터 다시 돌리면 해당 후보는 새로 도킹된다.

## 검증

```
python experiment/scripts/verify_report_numbers.py
```
보고서 숫자의 근거 파일 일치를 검사한다.
