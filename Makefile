# Binding Bottlenecks — single-command rebuild (CLAUDE.md §9)
#
# This Makefile rebuilds every figure and table from inherited processed data
# plus this repo's code.
#
# ASSUMES: ../../Data/processed/ exists and is populated.
# For upstream rebuild run:  cd ../.. && python3 code/rebuild_all.py
#
# Usage:
#   make all              # full rebuild (impute → estimate → figures)
#   make impute           # imputation pipelines only (Phase 5)
#   make estimate         # LP-IV estimation only (Phase 6)
#   make quantify         # calibration + counterfactuals (Phase 6)
#   make figures          # figure/table generation from frozen results
#   make verify           # run verifier on full working tree
#   make verify-manifest  # validate data/raw/manifest.yaml shape (Session 3.9)
#   make lineage          # rebuild docs/lineage/graph.json (CLAUDE.md §13)
#   make verify-lineage   # check every paper claim resolves to a primary source
#   make clean            # delete results/exploratory/ only (preserves results/frozen/)

PYTHON := python3
SEED   := 20260501

.PHONY: all impute estimate quantify figures verify verify-manifest lineage verify-lineage clean check-parent

# ── Default target ─────────────────────────────────────────────────────────────
all: check-parent impute estimate quantify figures

# ── Prerequisite: parent data must exist ───────────────────────────────────────
check-parent:
	@test -d ../../Data/processed || \
	  (echo "ERROR: ../../Data/processed/ not found. Run: cd ../.. && python3 code/rebuild_all.py" && exit 1)

# ── Phase 5: Imputation ────────────────────────────────────────────────────────
impute: check-parent
	$(PYTHON) code/02_impute/bdti_bcti_statespace.py
	$(PYTHON) code/02_impute/jwc_ap_regression.py
	$(PYTHON) code/02_impute/daily_inflation_midas.py
	$(PYTHON) code/02_impute/validation_suite.py

# ── Phase 6: LP-IV Estimation ──────────────────────────────────────────────────
estimate: check-parent
	$(PYTHON) code/03_estimate/s1_wai_headline.py
	$(PYTHON) code/03_estimate/s2_ipi_headline.py
	$(PYTHON) code/03_estimate/s3_stoxx_headline.py
	$(PYTHON) code/03_estimate/s4_cross_section.py
	$(PYTHON) code/03_estimate/s5_cross_country.py
	$(PYTHON) code/03_estimate/run_robustness_battery.py
	$(PYTHON) code/03_estimate/run_oos_replications.py

# ── Phase 6: Quantitative model, calibration, counterfactuals ─────────────────
quantify: check-parent
	$(PYTHON) code/04_quantify/build_sigma_eff.py
	$(PYTHON) code/04_quantify/build_c_cp.py
	$(PYTHON) code/04_quantify/validate_calibration.py
	$(PYTHON) code/04_quantify/counterfactual_spr.py
	$(PYTHON) code/04_quantify/counterfactual_adcop.py

# ── Phase 7: Figures and tables ────────────────────────────────────────────────
# Reads only from results/frozen/ — never from results/exploratory/
figures:
	$(PYTHON) code/05_figures/generate_all.py

# ── Verifier ───────────────────────────────────────────────────────────────────
verify:
	@echo "Running verifier on full working tree..."
	@bash .git/hooks/pre-commit
	@echo "Note: full checks 3-8 require /verify slash command or verifier-agent invocation."

# ── Lineage (CLAUDE.md §13) ────────────────────────────────────────────────────
lineage:
	@echo "Rebuilding lineage graph..."
	$(PYTHON) code/utils/lineage.py graph

verify-lineage:
	@echo "Verifying every paper claim resolves to a primary source..."
	$(PYTHON) code/utils/lineage.py verify

# ── Manifest schema (Session 3.9 / CLAUDE.md §7) ───────────────────────────────
verify-manifest:
	@echo "Validating data/raw/manifest.yaml against canonical schema..."
	$(PYTHON) code/validators/manifest_schema.py

# ── Clean ──────────────────────────────────────────────────────────────────────
# Deletes results/exploratory/ but NEVER results/frozen/
clean:
	@echo "Removing results/exploratory/ (results/frozen/ is preserved)..."
	@find results/exploratory -mindepth 1 -not -name '.gitkeep' -delete
	@echo "Clean done."
