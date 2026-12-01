cd "$(dirname "$0")"
for s in test_gamma_health test_annuity_load long_sample med_rerun med_long ltc_rerun ltc_mort_sens med_survey jst_returns ltc_cost_check sens_global; do
  python -X utf8 -I $s.py > run_${s}_fixmu.txt 2>&1
  echo "$s done $(date +%H:%M)" >> run_fixmu_progress.txt
done
echo ALLDONE >> run_fixmu_progress.txt
