cd "$(dirname "$0")"
for s in ltc_cost_check ltc_rerun ltc_mort_sens early_giving; do
  python -X utf8 -I $s.py > run_${s}_fixltcF.txt 2>&1
  echo "$s done $(date +%H:%M)" >> run_fixltcF_progress.txt
done
echo ALLDONE >> run_fixltcF_progress.txt
