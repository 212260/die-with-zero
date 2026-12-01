cd "$(dirname "$0")"
for s in test_gamma_health test_annuity_load long_sample med_rerun med_long ltc_rerun ltc_mort_sens med_survey jst_returns verify_summary; do
  python -X utf8 -I $s.py > run_${s}_fixalpha.txt 2>&1
  echo "$s done $(date +%H:%M)" >> run_fixalpha_progress.txt
done
MULTISEED_EXACT=1 python -X utf8 -I multiseed.py > run_multiseed_exact_fixalpha.txt 2>&1
echo "multiseed done $(date +%H:%M)" >> run_fixalpha_progress.txt
python -X utf8 -I sens_global.py > run_sens_global_fixalpha.txt 2>&1
echo "sens_global done $(date +%H:%M)" >> run_fixalpha_progress.txt
for sd in 101 102; do
  SENS_SEED=$sd python -X utf8 -I sens_global_seed.py 150 > run_sens_global_seed${sd}_fixalpha.txt 2>&1
  echo "sens seed $sd done $(date +%H:%M)" >> run_fixalpha_progress.txt
done
echo ALLDONE >> run_fixalpha_progress.txt
