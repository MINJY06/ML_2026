"""Write DATA_MANIFEST.md: size and SHA256 of large files that are NOT committed (GitHub 100 MB limit), and how to regenerate them."""
import hashlib
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
EXCLUDED = {  # path -> how it is regenerated (scripts run from the repository root)
    'experiment/inputs/chembl_37_chemreps.txt.gz': 'python experiment/scripts/download_chembl.py (official ChEMBL 37; SHA256 in skill/chembl_37_checksums.txt)',
    'chembl_37_id_smiles/chembl_37_id_smiles.txt': 'decompressed id/SMILES columns of the chemreps file above',
    'experiment/results/deduplicated/unique_parents.csv': 'python experiment/scripts/deduplicate.py',
    'experiment/results/screen/stage2_descriptors.csv': 'python experiment/scripts/filter_stage1_3.py',
    'experiment/results/screen/stage3_representatives.csv': 'python experiment/scripts/filter_stage1_3.py',
    'experiment/results/screen/stage4a_solubility.csv': 'python experiment/scripts/stage4a_solubility.py',
    'experiment/results/full/scaffolds.sqlite': 'python experiment/scripts/scaffold_pipeline.py --workers 4',
    'experiment/results/full/molecule_scaffolds.csv': 'python experiment/scripts/scaffold_pipeline.py --workers 4',
    'experiment/results/full/scaffold_groups.csv': 'python experiment/scripts/scaffold_pipeline.py --workers 4',
}
lines = ['# 저장소에 포함하지 않은 대용량 파일', '',
         'GitHub 파일 크기 제한(100 MB) 때문에 아래 파일은 커밋하지 않았다. 이 파일들이 없어도 보고서에 필요한 수치는 커밋된 요약·점수 파일에서 읽을 수 있다(`experiment/results/full4970/analysis/scored_all.csv`, `experiment/results/screen/counts.csv`, `experiment/results/screen/pass4a_models/joint_predictions.csv` 등). 아래 파일이 필요한 단계는 재생성 명령을 실행해야 한다. 파일이 없다고 해서 그 값을 추정하지 않는다.', '',
         '| 파일 | 크기(MB) | SHA256 | 재생성 |', '|---|---:|---|---|']
for rel, how in EXCLUDED.items():
    p = ROOT / rel
    if p.exists():
        h = hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda: f.read(1 << 24), b''): h.update(chunk)
        lines.append(f'| `{rel}` | {p.stat().st_size / 1e6:.0f} | `{h.hexdigest()}` | {how} |')
    else:
        lines.append(f'| `{rel}` | 파일 없음 | - | {how} |')
lines += ['', '## 후보별 도킹 파일', '',
          '`experiment/results/full4970/`의 후보별 `*_in.sdf`, `*_poses.sdf`, `*.log`(약 14,000개)는 커밋하지 않았다. 최종 5개와 예비 1개의 자세 파일은 커밋했다. 나머지는 `experiment/scripts/dock_full4970.py`로 재생성한다(Docker와 GPU 필요, 약 7시간). 점수는 `results.csv`에 있다. 이전 단계의 첫 100개 도킹 폴더(`main100_ph74/`)는 폐기해서 저장소에 없다. 그 성공 결과는 이미 `results.csv`에 합쳐져 있고, 처음부터 다시 돌리면 해당 후보는 새로 도킹된다.', '',
          '## 검증', '', '```', 'python experiment/scripts/verify_report_numbers.py', '```', '보고서 숫자의 근거 파일 일치를 검사한다.']
(ROOT / 'DATA_MANIFEST.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('DATA_MANIFEST.md written')
