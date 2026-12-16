"""Collect the per-finalist evidence into experiment/results/finalist_review/summary.csv
(final 5 by the primary rule, the 2 molecules that entered the combined top 5 after the excluded-pool docking (excluded_review/), and 1 reserve)."""
import json
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1] / 'results'; A = R / 'full4970/analysis'; O = R / 'finalist_review'; O.mkdir(exist_ok=True)
X = R / 'excluded_review/analysis'  # review of the molecules added after the excluded-pool docking (same scripts, DOCK_DIR=excluded_review)
sel = json.load(open(A / 'selection_summary.json')); extra = json.load(open(X / 'selection_summary.json'))['final5']; ids = sel['final5'] + extra + sel['reserve']
sc2 = pd.read_csv(X / 'scored_all.csv'); sc = pd.concat([pd.read_csv(A / 'scored_all.csv'), sc2[sc2.chembl_id.isin(extra)]]).set_index('chembl_id')
pose = pd.concat([pd.read_csv(A / 'finalist_pose_check.csv'), pd.read_csv(X / 'finalist_pose_check.csv')]).set_index('chembl_id')
seed = pd.concat([pd.read_csv(f) for f in sorted((A / 'seed_repeat').glob('seed_summary*.csv')) + sorted((X / 'seed_repeat').glob('seed_summary*.csv'))]).drop_duplicates(['chembl_id', 'seed'])
prot = pd.concat([pd.read_csv(f) for f in sorted(A.glob('protonation_crosscheck*.csv')) + sorted(X.glob('protonation_crosscheck*.csv'))]).drop_duplicates('chembl_id').set_index('chembl_id')
grid = pd.concat([pd.read_csv(A / 'ph_grid_all.csv'), pd.read_csv(X / 'ph_grid_all.csv')]).drop_duplicates('chembl_id').set_index('chembl_id')
ROLE = {  # judgement made AFTER the rule-based selection, from the extra evidence in this table; not part of the selection rule
 'CHEMBL4990373': ('priority', '양전하 아민(DPP-4 활성 분자의 94%와 같은 유형), Glu205/206 접촉, ADMET 최대 0.20, ADMET 기준 0.30~0.50 모두 선정. 단 affinity 같은 크기 구간 중간 수준.'),
 'CHEMBL4983542': ('priority', '양전하 아민, Glu206/Tyr547/Tyr662 접촉, 중원자 18개. SMILES에 입체 중심 하나가 미지정. hERG 0.37.'),
 'CHEMBL3463330': ('additional', 'CNN 2위와 affinity 상위권으로 가장 일관된 점수. 중성이라 알려진 DPP-4 활성 분자의 전형과 다름. AMES 0.38.'),
 'CHEMBL36631': ('additional_caution', '가장 강한 affinity와 기준 리간드 접촉 겹침 최고(Jaccard 0.69). 트라이펩타이드 구조로 경구 투여 시 분해 우려, AMES·DILI 둘 다 0.43으로 경계, 중성.'),
 'CHEMBL4247833': ('hold', '중원자 13개 소분자, pIC50 8.91은 외삽 가능성. 수산기 달린 고리 케톤으로 음전하 상태를 배제하지 못함(Dimorphite-DL pH 6.4~8.4 범위에서 -1 상태 출현).'),
 'CHEMBL3953432': ('added', '제외 풀 4,937개를 도킹한 뒤 같은 규칙을 다시 적용하자 상위 5개에 들어온 후보. CNNscore 최고, 기준 리간드와 접촉 겹침 최고(Jaccard 0.71), seed 8회 모두 같은 자세. 중성 소분자(중원자 15개)이고 예측 pIC50 6.03으로 활성 기준(6) 바로 위라 활성 근거가 가장 약함.'),
 'CHEMBL5075094': ('added_caution', '제외 풀 도킹 뒤 상위 5개에 들어온 후보. 양전하 아민(알려진 DPP-4 활성의 전형), 예측 pIC50 7.32, ADMET 최대 0.33. 다만 seed를 바꾸면 자세가 흔들려(2 Å 이내 6/8, 최대 3.2 Å) 자세 신뢰도가 낮음.'),
 'CHEMBL1558522': ('reserve', '주 규칙 상위 5개에는 들지 못한 6번째(예비). 중성, 소분자, 접촉 겹침 0.62.'),
}
rows = []
for k in ids:
    r = sc.loc[k]; p = pose.loc[k]; s = seed[seed.chembl_id == k]; m = s[s.seed != 13]
    rows.append(dict(chembl_id=k, role=ROLE[k][0], reason=ROLE[k][1], smiles=r.smiles, scaffold=r.scaffold, charge_docked=int(r.charge), heavy_atoms=int(p.n_heavy),
        cnnscore=round(r.cnn, 3), affinity=round(r.aff, 2), dock_rank_cnn=int(r.dock_rank), pred_pIC50=round(r.pic50, 2), hERG=round(r.hERG, 2), AMES=round(r.AMES, 2), DILI=round(r.DILI, 2), pred_logS=round(r.logS, 2),
        contact_jaccard_vs_linagliptin=p.jaccard_ref, pose_centroid_to_ref_A=p.centroid_to_ref_A, seed_n=len(s), seed_cnn_min=round(s.cnnscore.min(), 3), seed_cnn_max=round(s.cnnscore.max(), 3),
        seed_pose_rmsd_max_A=m.rmsd_to_seed13.max(), obabel_states_pH6p4_8p4=int(grid.loc[k, 'n_states']), dimorphite_charges_range=prot.loc[k, 'dimorphite_range_charges'], dimorphite_pH7p4_equals_docked=bool(prot.loc[k, 'docked_state_equals_dimorphite_74'])))
jp = pd.read_csv(R / 'screen/pass4a_models/joint_predictions.csv', usecols=['chembl_id', 'in_training', 'known_measured']).set_index('chembl_id')
km = json.load(open(X / 'measured_check.json')) if (X / 'measured_check.json').exists() else {}  # excluded-pool molecules are not in joint_predictions.csv: flags from make_excluded_review.py
for row in rows:  # pIC50 in this table is a model prediction; these flags show whether a measured CHEMBL284 IC50 exists (ID match only)
    k = row['chembl_id']
    row['in_activity_model_training'] = bool(jp.loc[k, 'in_training']) if k in jp.index else km[k]['in_training']; row['has_measured_chembl284_ic50'] = bool(jp.loc[k, 'known_measured']) if k in jp.index else km[k]['known_measured']
pd.DataFrame(rows).to_csv(O / 'summary.csv', index=False, encoding='utf-8')
pd.concat([pd.read_csv(A / 'ph_grid_finalists.csv'), pd.read_csv(X / 'ph_grid_finalists.csv')]).query('chembl_id in @ids').to_csv(O / 'ph_grid.csv', index=False)
pose.loc[ids].reset_index().drop(columns=['smiles'], errors='ignore').to_csv(O / 'pose_check.csv', index=False)
print(pd.DataFrame(rows).drop(columns=['reason', 'smiles', 'scaffold']).to_string())
