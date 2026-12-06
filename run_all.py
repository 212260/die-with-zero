"""One-step rerun: run the experiment scripts one by one according to the registry, writing output to a separate folder (default rerun_out/) without overwriting the existing run_*.txt files.
For education and research only; not investment advice.

Usage (inside the project folder):
  python -X utf8 run_all.py --list                     list the registry (chapter, script, currently cited output file)
  python -X utf8 run_all.py --chapter 3.20             run only the scripts related to report Section 3.20
  python -X utf8 run_all.py --only geo_block,safety_net  run only the named scripts
  python -X utf8 run_all.py --all                      rerun everything (very long, hours; multiprocessing scripts use all CPU and memory)
  python -X utf8 run_all.py --dry-run --all            only print what would be run
  python -X utf8 run_all.py --compare                  after rerunning, compare line by line with the current output files (see below)

Comparison: --compare compares rerun_out/<file name> line by line with the "currently cited output file" in the project and prints the number of identical / different lines; simulations run with fixed seeds,
so the same code and the same package versions should give identical results; if not, first check the versions in requirements.txt and whether the code was changed.
Items that cannot be reproduced in one step are marked in the manual column of the registry: they need external raw files (tw_age_table, build_twse_csv) or constants edited by hand in the script (NS / EXACT in multiseed, SEED in sens_global_seed).
"""
import os, sys, time, subprocess, argparse

HERE = os.path.dirname(os.path.abspath(__file__))

# (script, currently cited output file, report chapter, note)  scripts whose note is "manual:..." are not run by --all
REGISTRY = [
    ("build_long_returns", "run_build_long_returns_output.txt", "2.3", ""),
    ("book_data_check", "run_book_data_check_output.txt", "3.1", ""),
    ("med_survey", "run_med_survey_fixalpha.txt", "3.1", ""),
    ("memory_dividend", "run_memory_dividend_output.txt", "3.2", ""),
    ("test_gamma_health", "run_test_gamma_health_fixalpha.txt", "3.3", "單種子；報告 3.3 的表實際取自 multiseed"),
    ("test_annuity_load", "run_test_annuity_load_fixalpha.txt", "3.4", "報告 3.4 的表實際取自 verify_summary 與 annuity_stress"),
    ("early_giving", "run_early_giving_fixltcF.txt", "3.5", ""),
    ("time_buckets", "run_time_buckets_output.txt", "3.6", ""),
    ("peak_test", "run_peak_test_output.txt", "3.6", ""),
    ("book_claims_test", "run_book_claims_output.txt", "3.6", "輸出檔依檔名推定"),
    ("labor_supply", "run_labor_output.txt", "3.6", "輸出檔依檔名推定"),
    ("med_rerun", "run_med_rerun_fixalpha.txt", "3.7", ""),
    ("med_long", "run_med_long_fixalpha.txt", "3.7", ""),
    ("ltc_cost_check", "run_ltc_cost_check_fixltcF.txt", "3.8,3.18,3.19", ""),
    ("ltc_rerun", "run_ltc_rerun_fixltcF.txt", "3.8,3.19", ""),
    ("test_ltc", "run_test_ltc_fixltcF.txt", "3.8", ""),
    ("ltc_mort_sens", "run_ltc_mort_sens_fixltcF.txt", "3.9,3.19", ""),
    ("diag_ushape", "run_diag_ushape_output.txt", "3.10", ""),
    ("diag_cmin", "run_diag_cmin_output.txt", "3.10", ""),
    ("diag_med_ushape", "run_med_ushape_output.txt", "3.10", "輸出檔依檔名推定"),
    ("convergence", "run_convergence_output.txt", "3.11", ""),
    ("long_sample", "run_long_sample_fixalpha.txt", "3.12", ""),
    ("num_validation", "run_num_validation_output.txt", "3.13", ""),
    ("num_validation_D", "run_num_validation_D_output.txt", "3.13", ""),
    ("sens_global", "run_sens_global_fixalpha.txt", "3.14", ""),
    ("sens_global_ce", "run_sens_global_ce.txt", "3.14", ""),
    ("gap_metric", "run_gap_metric_output.txt", "3.15", ""),
    ("jst_returns", "run_jst_returns_fixalpha.txt", "3.16", ""),
    ("ltc_age_check", "run_ltc_age_check_output.txt", "3.16", ""),
    ("housing_test", "run_housing_output.txt", "3.17", "輸出檔依檔名推定"),
    ("baseline_check", "run_baseline_check_output.txt", "3.19", ""),
    ("review_checks", "run_review_checks.txt", "3.19", ""),
    ("check_code_issues", "run_code_issues.txt", "3.19", ""),
    ("geo_block", "run_geo_block.txt", "3.20", ""),
    ("merton_diag", "run_merton_diag.txt", "3.20", "第五組設定會因記憶體不足失敗（見報告 3.20）"),
    ("merton_same_sample", "run_merton_same_sample.txt", "3.20", ""),
    ("annuity_stress", "run_annuity_stress.txt", "3.21", ""),
    ("safety_net", "run_safety_net.txt", "3.22", ""),
    ("plot_consumption_path", "run_consumption_path.txt", "docs", "產生 consumption_path.png（docs/ 內為複本）"),
    ("plot_lifecycle", "run_lifecycle_stages.txt", "docs", "產生 lifecycle_stages.png（docs/ 內為複本）"),
    ("plot_nominal_pension", "run_nominal_pension.txt", "docs", "產生 nominal_pension.png（docs/ 內為複本）；年金是否抗通膨的對照"),
    ("plot_tax_scenarios", "run_tax_scenarios.txt", "docs", "產生 tax_scenarios.png（docs/ 內為複本）；稅率為示意假設"),
    ("low_noise_rerun", "run_low_noise_rerun.txt", "docs", "名目年金與稅務情境的低雜訊配對重跑（nS=500、5 種子，約 10 分鐘，多行程）"),
    ("multiseed", "run_multiseed_exact_fixalpha.txt", "3.1,3.11", "manual:輸出依腳本內 NS、EXACT 常數而異，需手動切換"),
    ("sens_global_seed", "run_sens_global_seed101_fixalpha.txt", "3.14,3.19", "manual:種子在腳本內 SEED 常數，需手動改"),
    ("tw_age_table", "run_tw_age_table_output.txt", "2.2", "manual:需要外部原始檔作為參數"),
]


def select(args):
    items = REGISTRY
    if args.only:
        names = set(args.only.split(","))
        items = [r for r in items if r[0] in names]
    elif args.chapter:
        items = [r for r in items if args.chapter in r[2].split(",")]
    elif not args.all:
        return []
    return [r for r in items if args.only or not r[3].startswith("manual")]


def line_diff(a, b):
    try:
        A = open(a, encoding="utf8", errors="replace").read().splitlines()
        B = open(b, encoding="utf8", errors="replace").read().splitlines()
    except FileNotFoundError:
        return None
    same = sum(1 for x, y in zip(A, B) if x == y)
    return same, max(len(A), len(B))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--only"); ap.add_argument("--chapter"); ap.add_argument("--out", default="rerun_out")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--compare", action="store_true")
    args = ap.parse_args()
    if args.list:
        print(f"{'腳本':<20}{'章節':<14}{'現行引用的輸出檔':<46}備註")
        for s, o, c, n in REGISTRY:
            print(f"{s:<20}{c:<14}{o:<46}{n}")
        return
    todo = select(args)
    if not todo:
        print("沒有選到腳本（用 --list 看登記表，--all、--chapter 或 --only 指定）"); return
    out = os.path.join(HERE, args.out); os.makedirs(out, exist_ok=True)
    print(f"輸出資料夾：{out}；共 {len(todo)} 個腳本")
    for s, o, c, n in todo:
        script = os.path.join(HERE, s + ".py")
        dst = os.path.join(out, o)
        print(f"- {s}（報告 {c}）→ {args.out}/{o}", flush=True)
        if args.dry_run:
            continue
        t0 = time.time()
        with open(dst, "w", encoding="utf8") as f:
            rc = subprocess.run([sys.executable, "-X", "utf8", "-I", script], cwd=out, stdout=f, stderr=subprocess.STDOUT).returncode
        print(f"    結束碼 {rc}，{time.time() - t0:.0f} 秒", flush=True)
        if args.compare:
            d = line_diff(os.path.join(HERE, o), dst)
            print("    現行輸出檔不存在" if d is None else f"    與現行輸出檔逐行相同 {d[0]}／{d[1]} 行")


if __name__ == "__main__":
    main()
