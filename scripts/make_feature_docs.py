"""Write docs/features.md from the feature declarations in the code."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hammerlane.engineering import SPECS
from hammerlane.features import BASE_SPECS

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = [
    ("census", "`base`: the carrier", "These come from the federal registration file."),
    ("crash", "`base`: crashes in the last year", "These come from the FMCSA Crash File."),
    (
        "safety",
        "`base`: roadside inspection record",
        "These come from the FMCSA safety file. It includes the 24 months before the snapshot.",
    ),
    (
        "rates",
        "`rates`: the same data compared with the carrier size",
        "These are ratios and flags. There is no fit step.",
    ),
    (
        "history",
        "`history`: a longer crash record with weights",
        "These use only the crash records that were on file on the snapshot date.",
    ),
    (
        "peers",
        "`peers`: values compared with similar fleets",
        "The fit step uses training rows only and no labels. The fleet size groups are 0 to 1, "
        "2 to 5, 6 to 20, 21 to 100 and more than 100 vehicles.",
    ),
]


def render() -> str:
    specs = (*BASE_SPECS, *SPECS)
    lines = [
        "# Feature dictionary",
        "",
        f"This page lists the {len(specs)} features that a model can use. The script "
        "`scripts/make_feature_docs.py` makes this page. Change the declarations in the code, not "
        "this file.",
        "",
        "| Set | Contents | Features |",
        "|---|---|---:|",
        f"| `base` | the three `base` sections below | {len(BASE_SPECS)} |",
    ]
    for block in ("rates", "history", "peers"):
        count = sum(s.block == block for s in SPECS)
        lines.append(f"| `{block}` | `base` + {block} | {len(BASE_SPECS) + count} |")
    lines.append(f"| `all` | all features | {len(specs)} |")
    lines += [
        "",
        "## Terms",
        "",
        "- **Vehicle:** a truck, a tractor or a bus. FMCSA calls it a power unit.",
        "- **Out of service:** an inspector stops the driver or the vehicle.",
        "- **Safety category:** one of five groups of rules. FMCSA calls them BASICs (Behavior "
        "Analysis and Safety Improvement Categories).",
        "- **Peers:** carriers with a similar fleet size.",
    ]
    for block, title, note in SECTIONS:
        chosen = [s for s in specs if s.block == block]
        lines += ["", f"## {title} ({len(chosen)})", "", note, ""]
        lines += ["| Feature | Meaning | Calculation |", "|---|---|---|"]
        lines += [f"| `{s.name}` | {s.meaning} | {s.formula} |" for s in chosen]
    lines += [
        "",
        "## Sources of the ideas",
        "",
        "- [GAO-14-114](https://www.gao.gov/products/gao-14-114): a study of crash prediction from "
        "carrier records, by the US Government Accountability Office. In its models, violation "
        "rates increased ROC AUC from approximately 0.75 to 0.77.",
        "- [FMCSA Safety Measurement System method]"
        "(https://csa.fmcsa.dot.gov/Documents/SMSMethodology.pdf): the safety categories, and "
        "weights for the age and severity of crashes.",
        "- Bühlmann and Gisler, *A Course in Credibility Theory and its Applications* (Springer, "
        "2005): how to move a value with little data toward a peer rate.",
        "",
        "This project made the formulas. They are not official FMCSA scores.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = ROOT / "docs" / "features.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(render(), encoding="utf-8", newline="\n")
    print(f"wrote {out}")
