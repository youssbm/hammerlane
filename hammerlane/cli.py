"""Command line: ``python -m hammerlane download | benchmark | ablation``."""

from __future__ import annotations

import argparse
from pathlib import Path

from hammerlane import ablation, benchmark, included, limix_scorer
from hammerlane.engineering import FEATURE_SETS
from hammerlane.features import build_dataset
from hammerlane.models import REGISTRY


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="hammerlane", description="Test crash prediction models on public FMCSA data."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name, summary in (
        ("download", "Get and check the source files."),
        ("benchmark", "Compare the models."),
        ("ablation", "Measure the effect of each feature block."),
    ):
        command = commands.add_parser(name, help=summary, description=summary)
        command.add_argument("--snapshot", default="2020-09", help="snapshot month, as YYYY-MM")
        command.add_argument(
            "--raw-dir", type=Path, default=Path("data/raw"), help="folder for the source files"
        )
        command.add_argument(
            "--digit", type=int, default=7, help="use USDOT numbers that end in this digit (10%%)"
        )
        command.add_argument("--all", action="store_true", help="use all carriers")
        command.add_argument(
            "--from-source",
            action="store_true",
            help="do not use the included data, read the federal files",
        )
    run = commands.choices["benchmark"]
    run.add_argument("--test-snapshot", help="learn from --snapshot, test on this later snapshot")
    run.add_argument("--models", nargs="+", choices=list(REGISTRY), help="models to run")
    run.add_argument("--context-rows", type=int, default=5000, help="rows of context")
    run.add_argument("--test-rows", type=int, default=5000, help="carriers in each test")
    run.add_argument("--repeats", type=int, default=3, help="number of random seeds")
    run.add_argument(
        "--features", nargs="+", choices=list(FEATURE_SETS), help="feature sets for classic models"
    )
    run.add_argument(
        "--limix-features", nargs="+", choices=list(FEATURE_SETS), help="feature sets for LimiX"
    )
    run.add_argument("--resume", action="store_true", help="continue a stopped run")
    run.add_argument(
        "--out", type=Path, default=Path("benchmarks/results"), help="folder for the results"
    )
    ablate = commands.choices["ablation"]
    ablate.add_argument(
        "--models", nargs="+", choices=["logistic", "lightgbm", "xgboost"], help="models to run"
    )
    ablate.add_argument(
        "--out", type=Path, default=Path("benchmarks/results"), help="folder for the results"
    )
    args = parser.parse_args(argv)
    digit = None if args.all else args.digit

    # ``download`` reads and checks the original files.
    source_only = args.from_source or args.command == "download"
    folder = None if source_only else included.BENCHMARK_DIR
    train = build_dataset(args.snapshot, args.raw_dir, digit, folder)
    print(
        f"{args.snapshot}: {len(train.y)} carriers, {train.y.mean():.1%} crashed "
        f"between {train.label_start} and {train.label_end}"
    )
    if args.command == "download":
        return
    if args.command == "ablation":
        ablation.run(train, args.models or ["logistic", "lightgbm", "xgboost"], args.out)
        print(f"Saved to {args.out}")
        return

    test = None
    if args.test_snapshot:
        test = build_dataset(args.test_snapshot, args.raw_dir, digit, folder)
    models = args.models
    if not models:
        models = [m for m in REGISTRY if m != "limix" or limix_scorer.is_available()]
    results = benchmark.run(
        train,
        models,
        test=test,
        context_rows=args.context_rows,
        test_rows=args.test_rows,
        repeats=args.repeats,
        feature_sets=args.features or list(FEATURE_SETS),
        context_feature_sets=args.limix_features or ["base", "all"],
        out_dir=args.out,
        resume=args.resume,
    )
    split = (
        f"Training: {train.month}. Test: {test.month}" if test else f"Random split of {train.month}"
    )
    header = (
        f"# Results\n\n{split}. Carriers: {len(train.y)}. Crash rate: {train.y.mean():.1%}. "
        f"The values are means of {args.repeats} seeds."
    )
    benchmark.save(results, args.out, header)
    benchmark.write_comparisons(args.out, args.repeats)
    print(f"Saved to {args.out}")


if __name__ == "__main__":
    main()
