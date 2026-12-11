# Figures

The figures are **not copied** here; use them from `PLDP/figures/` (PDF) or
`paper/figures/` (PDF + PNG). Every figure is generated from result files by a
script in `paper/figures/`; `PLDP/validate_paper.py` regenerates all eleven in a
temporary mirror and confirms pixel identity (passed 2026-12-11).

| Figure file | Manuscript use | Generator | Data source (under `SIMULATORS/results/`) | Shows |
|---|---|---|---|---|
| `fig00_workflow.pdf` | Setup | `fig00_workflow.py` | `config/hfl_config.json`, partition metadata | Study workflow |
| `fig01_overview_core.pdf` | Method | `fig01_overview.py` | `hfl_config.json`, `phase5/privacy_total_vitaldb.json` | Client–edge–cloud system, privacy boundary, ledger |
| `fig2_backbone.pdf` | Method | `make_method_figures.py` (`fig_backbone`) | model built in code | Encoders + fusion head; 30.0 % of parameters noised |
| `fig02_privacy_unit.pdf` | Method | `fig02_privacy_unit.py` | `paper/figures/data/fig02_clip_bins.csv` | Record vs patient clipping; clip saturation by records per individual |
| `fig4_lira.pdf` | Method | `make_method_figures.py` (`fig_lira`) | none — **illustrative** curves (caption says so) | Why per-patient LiRA calibration is needed |
| `fig03_klaw.pdf` | Results | `fig03_klaw.py` | `phase5/k_scaling/*/k_scaling_*.csv`, `klaw_theory_check.json`, pre-registration | A(1 − 1/k) on VitalDB; eICU vs frozen forecast |
| `fig04_arms.pdf` | Results | `fig04_arms.py` | `k_scaling_*.csv` | Record and patient arms vs k |
| `fig05_init_vs_subset.pdf` | Results | `fig05_init_vs_subset.py` | `phase5/epsilon_sweep/*/epsilon_sweep.csv` | Initialization vs privatized-subset effect |
| `fig06_fusion_map.pdf` | Results | `fig06_fusion_map.py` | `phase5/ablation_*.json`, `fusbal_test_n0.4.json` | Fusion gain vs modality imbalance |
| `fig09_system_cost.pdf` | Results | `fig09_system_cost.py` | `ns3/ns3_results_*.csv`, `cloudsim/cloudsim_results_*.csv`, `phase5/uplink_measured_*.json` | Uplink, round latency, energy |
| `fig10_ablation_mia.pdf` | Results | `fig10_ablation_mia.py` | `ablation_A*_final.json`, `lira_*.csv`, `mia_difficulty_floor_vitaldb.csv` | Component ablation; membership-inference audit |

Changes on 2026-12-11 (uncommitted at the time of writing):
- `make_method_figures.py` now writes the illustrative `fig4_lira` that the
  captions describe; the measured variant is saved as `fig4_lira_measured`.
  Before this, regenerating would have silently replaced the published figure.
- `fig09_system_cost.py`: panel (c) y-axis line ended at 120 so it no longer
  runs through the legend.
