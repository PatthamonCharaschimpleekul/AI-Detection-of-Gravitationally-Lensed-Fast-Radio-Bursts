"""Recall at 1% FPR (lensed vs repeat + impostor) by pair minimum S/N on the frozen val set (validation sources).
Baselines from the team's Stage 1 scores (outputs/scores_val.npz, rerun on this machine); model 6 = this machine's three
seeds, scored here. Usage: python make_snr_curve.py -> fig_snr.pdf, snr_curve.txt
       python make_snr_curve.py --from-txt   -> fig_snr.pdf redrawn from snr_curve.txt (no GPU, no checkpoints)
       python make_snr_curve.py --test       -> fig_snr.pdf from the Stage 5 test set (stage5_fixed_split.txt, 20 test-split
                                                sources), with model 6 on the validation set (snr_curve.txt) dashed for reference"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TB = ROOT / "03_models_benchmark" / "track_B_pairs"
BINS = [(10, 15), (15, 25), (25, 50), (50, np.inf)]
BLUE, INK, INK2, GRID = "#2a78d6", "#0b0b0b", "#52514e", "#e4e3df"
# Type 42 (TrueType) fonts and the paper's serif face: IEEE PDF checks reject Type 3 fonts
plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "serif",
                     "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"], "mathtext.fontset": "stix"})
NAMES = ["Cross-corr. (16)", "Physics fit (16)", "Feature GBM"]


def from_txt():
    curves = {}
    for line in (HERE / "snr_curve.txt").read_text().splitlines()[2:]:
        name, vals = line[:18].strip(), line[18:].split()
        curves[name] = [float(v) for v in vals]
    assert len(curves) == 6 and all(len(v) == len(BINS) for v in curves.values()), curves
    plot(curves)


def from_test():
    """Per-S/N recall on the frozen test set, read from the Stage 5 fixed-split report (one run at benchmark-v1)."""
    rep = (TB / "02_benchmark" / "outputs" / "stage5_fixed_split.txt").read_text()
    blk = rep.split("\ntest: ")[1].split("\nstress:")[0]
    names = {"b1_blk16": "Cross-corr. (16)", "b2_blk16": "Physics fit (16)", "b3_gbm": "Feature GBM",
             "m6_s0": "Model 6 s0", "m6_s1": "Model 6 s1", "m6_s2": "Model 6 s2"}
    curves = {}
    for line in blk.split("per-S/N recall")[1].splitlines()[1:]:
        f = line.split()
        if f and f[0] in names:
            curves[names[f[0]]] = [float(v) for v in f[1:5]]
    assert len(curves) == 6, curves
    val = {}
    for line in (HERE / "snr_curve.txt").read_text().splitlines()[2:]:
        val[line[:18].strip()] = [float(v) for v in line[18:].split()]
    plot(curves, np.mean([val[f"Model 6 s{s}"] for s in range(3)], 0))


def main():
    import torch
    sys.path[:0] = [str(TB / "01_training"), str(TB / "02_benchmark"), str(ROOT / "02_injection_labelling" / "01_injection")]
    from inject import load_set
    from metrics import recall_at_fpr
    from models import MODELS
    from train import scores
    d = np.load(TB / "02_benchmark" / "outputs" / "scores_val.npz")
    A, Bx, _, _, Y = load_set("val")
    assert (Y == d["y"]).all(), "pair order differs from the Stage 1 scores"
    smin = d["snr"].min(1) if d["snr"].ndim == 2 else d["snr"]
    keep = Y != 2
    S = {"Cross-corr. (16)": d["b1_blk16"], "Physics fit (16)": d["b2_blk16"], "Feature GBM": d["b3_gbm"]}
    At, Bt = torch.from_numpy(A).half(), torch.from_numpy(Bx).half()
    m6 = []
    for s in range(3):
        net = MODELS[6]().to("cuda")
        net.load_state_dict(torch.load(TB / "01_training" / "outputs" / f"m6_s{s}" / "best.pt", map_location="cuda"))
        m6.append(scores(net, At, Bt, "cuda"))
    lines, curves = [], {}
    for name, v in list(S.items()) + [(f"Model 6 s{s}", m6[s]) for s in range(3)]:
        r = []
        for lo, hi in BINS:
            sel = keep & (smin >= lo) & (smin < hi)
            pos = Y[sel] == 0
            r.append(recall_at_fpr(v[sel][pos], v[sel][~pos]))
        curves[name] = r
        if name.startswith("Cross"):
            lines.append("pairs per bin (pos/neg): " + "  ".join(
                f"{int(((Y == 0) & keep & (smin >= lo) & (smin < hi)).sum())}/{int(((Y != 0) & keep & (smin >= lo) & (smin < hi)).sum())}"
                for lo, hi in BINS))
        lines.append(f"{name:18s} " + "  ".join(f"{x:.3f}" for x in r))
    txt = "bins " + " ".join(f"[{lo},{hi})" for lo, hi in BINS) + "\n" + "\n".join(lines)
    print(txt)
    (HERE / "snr_curve.txt").write_text(txt + "\n")
    plot(curves)


def plot(curves, val_m6=None):
    x = np.arange(len(BINS))
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    greys = ["#b9b8b3", "#85847f", INK]
    for name, c in zip(NAMES, greys):
        ax.plot(x, curves[name], "-o", color=c, lw=1.6, ms=4, mec="white", mew=0.8, label=name.replace(" (16)", ""))  # "(16)": 16-channel blocks, stated in the text
    m = np.array([curves[f"Model 6 s{s}"] for s in range(3)])
    ax.fill_between(x, m.min(0), m.max(0), color=BLUE, alpha=0.18, lw=0)
    ax.plot(x, m.mean(0), "-o", color=BLUE, lw=2, ms=4.5, mec="white", mew=0.8, label="Model 6 (3 seeds)")
    if val_m6 is not None:
        ax.plot(x, val_m6, "--", color=BLUE, lw=1.1, alpha=0.75, label="Model 6, validation")
    ax.set_xticks(x, ["10 to 15", "15 to 25", "25 to 50", "≥50"])
    ax.set_xlabel("Pair minimum S/N")
    ax.set_ylabel("Recall at 1% FPR")
    ax.set_ylim(0, 1)
    for k in ("top", "right"):
        ax.spines[k].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK2, labelsize=8.5)
    ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), columnspacing=1.0)
    fig.tight_layout()
    fig.savefig(HERE / "fig_snr.pdf", bbox_inches="tight", pad_inches=0.02)


if __name__ == "__main__":
    from_test() if "--test" in sys.argv else from_txt() if "--from-txt" in sys.argv else main()
