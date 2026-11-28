#!/usr/bin/env python3
"""Regenerate the three figures for the on-device voice pipeline case study
(projects/voice-pipeline.html).

Every number below is copied from a file committed in the project repo
(github.com/anubhavagr/voice-ai-optimization): results/*.json for measured
quantities, docs/journey.md for the documented stage history. Nothing is
estimated or interpolated. Sources are named beside each constant.

The figures carry their own palette (they do not follow the site theme):
brick for a tier that is too slow, teal for the configuration that shipped,
amber for the Neural Engine.

Run:  python3 tools/make_voice_pipeline_figures.py
Writes: assets/img/projects/voice-pipeline/{roofline,pipeline,waterfall}.png
"""
import glob as _glob
import os

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch

for _f in _glob.glob(os.path.join(os.path.dirname(__file__), "fonts", "*.ttf")):
    font_manager.fontManager.addfont(_f)

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets", "img", "projects", "voice-pipeline")

INK, TEXT, SOFT, MUTE = "#14171a", "#14171a", "#4a525a", "#6b7480"
BG, PANEL = "#fcfbf8", "#fcfbf8"
GRID = "#e8e5de"
BRICK, BRICK_FILL, TEAL, TEAL_FILL, AMBER, AMBER_FILL = (
    "#c2452f", "#f6e2dc", "#0f7f7f", "#d8eeea", "#b9721a", "#fbe9d2")

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": PANEL,
    "savefig.facecolor": BG, "font.family": "Inter",
    "text.color": TEXT, "axes.labelcolor": SOFT,
    "xtick.color": SOFT, "ytick.color": SOFT,
    "axes.edgecolor": "#d9d5cc", "axes.linewidth": 1.0,
    "grid.color": GRID, "grid.linewidth": 0.8,
    "font.size": 11, "legend.frameon": False, "figure.dpi": 220,
})
MONO = {"family": "JetBrains Mono"}


def save(fig, name):
    os.makedirs(ROOT, exist_ok=True)
    out = os.path.join(ROOT, name)
    fig.savefig(out, dpi=220)
    plt.close(fig)
    print("wrote", out)


# ================================================================
# FIGURE 1 — roofline.png
# Why 4-bit was forced by arithmetic, before any speedup is shown.
# ================================================================
# docs/journey.md Stage 2: measured 236.5 GB/s (86.6% of 273 spec),
# 82.0 tok/s real-time bar, per-tier on-disk sizes.
BANDWIDTH = 236.5          # GB/s, measured 1 GiB streaming read
REAL_TIME = 82.0           # tok/s: 7 tokens per 85.33 ms frame
# Only tiers whose measured rate is written down in a committed file.
# A 6-bit conversion was benchmarked but its number was never committed,
# so it is deliberately absent: a reader following the link to the repo
# should find every bar on this chart.
TIERS = [
    # label, on-disk GB, measured tok/s, source of the measured bar
    ("bf16",   6.60, 30.6,  "results/tts-baseline-20261020-184806.json"),
    ("8-bit",  3.30, 59.8,  "docs/journey.md stage 4 (llama.cpp q8_0)"),
    ("4-bit",  1.86, 96.2,  "results/tts-mlx-coreml-20261026-000652.json"),
]

fig, ax = plt.subplots(figsize=(10.4, 4.6), constrained_layout=True)
ys = list(range(len(TIERS)))[::-1]
H = 0.46

# Everything left of the real-time line is the region that cannot hold a conversation.
ax.axvspan(0, REAL_TIME, color=BRICK_FILL, zorder=0, lw=0)
ax.text(REAL_TIME / 2, len(TIERS) - 0.62, "too slow to speak in real time",
        ha="center", va="center", fontsize=10.2, color=BRICK, fontweight="bold")

for y, (label, size, measured, _src) in zip(ys, TIERS):
    roofline = BANDWIDTH / size
    passes = measured >= REAL_TIME
    ax.barh(y, measured, height=H, color=TEAL if passes else BRICK, zorder=3)
    ax.plot([roofline, roofline], [y - H / 2 - 0.09, y + H / 2 + 0.09],
            color=INK, lw=1.8, zorder=4, solid_capstyle="butt")
    # Value sits inside the bar so it can never collide with the ceiling tick.
    ax.annotate(f"{measured:.1f}", (measured, y), xytext=(-9, 0), textcoords="offset points",
                va="center", ha="right", fontsize=11, color="#ffffff", fontweight="bold", zorder=5)
    # A ceiling close to the dashed real-time line is labelled above its tick,
    # so the two never overlap.
    near_line = abs(roofline - REAL_TIME) < 14
    ax.annotate(f"ceiling {roofline:.0f}", (roofline, y),
                xytext=(0, 9) if near_line else (6, 0), textcoords="offset points",
                va="bottom" if near_line else "center", ha="center" if near_line else "left",
                fontsize=8.8, color=SOFT, **MONO)

ax.axvline(REAL_TIME, color=INK, lw=1.4, ls=(0, (4, 3)), zorder=2)
ax.annotate("real-time speech, 82.0 tok/s", (REAL_TIME, -0.66), xytext=(8, 0),
            textcoords="offset points", va="bottom", ha="left", fontsize=10, color=INK, fontweight="bold")

ax.set_yticks(ys)
SIZE_LABEL = ["6.6 GB", "3.3 GB", "1.86 GB"]   # on-disk, as written in the sources above
ax.set_yticklabels([f"{t[0]}\n{sz}" for t, sz in zip(TIERS, SIZE_LABEL)], fontsize=11, color=TEXT, linespacing=1.5)
ax.set_xlim(0, 158)
ax.set_ylim(-0.42, len(TIERS) - 0.42)
ax.set_xlabel("tokens per second, measured", fontsize=10.5)
ax.spines[["top", "right"]].set_visible(False)
ax.xaxis.grid(True, zorder=1)
ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0)

save(fig, "roofline.png")


# ================================================================
# FIGURE 2 — pipeline.png
# The signal path, so the reader knows where each later fix lands.
# ================================================================
# README.md pipeline diagram.
# kind: audio | logic | gpu (MLX) | neu (CoreML on the Neural Engine)
STAGES = [
    ("Mic", "16 kHz", "audio"),
    ("Silero VAD", "32 ms chunks", "logic"),
    ("Bodhan STT", "2 s windows", "gpu"),
    ("Svara TTS", "MLX 4-bit", "gpu"),
    ("SNAC codec", "CoreML fp32", "neu"),
    ("Reply audio", "", "audio"),
]
STYLE = {
    "audio": ("#f6f4ee", INK),
    "logic": ("#ffffff", SOFT),
    "gpu":   (TEAL_FILL, TEAL),
    "neu":   (AMBER_FILL, AMBER),
}

fig, ax = plt.subplots(figsize=(10.4, 3.5))
ax.set_xlim(0, 10.4)
ax.set_ylim(0, 3.5)
ax.axis("off")

BW, BH, GAP = 1.42, 0.86, 0.26
X0, YC = 0.34, 1.62
centers = []
for i, (name, sub, kind) in enumerate(STAGES):
    x = X0 + i * (BW + GAP)
    fc, ec = STYLE[kind]
    box = FancyBboxPatch((x, YC - BH / 2), BW, BH,
                         boxstyle="round,pad=0,rounding_size=0.1", fc=fc, ec=ec, lw=1.4)
    ax.add_patch(box)
    ax.text(x + BW / 2, YC + (0.15 if sub else 0), name, ha="center", va="center",
            fontsize=11, color=TEXT, fontweight="bold")
    if sub:
        ax.text(x + BW / 2, YC - 0.2, sub, ha="center", va="center", fontsize=8.6,
                color=SOFT, **MONO)
    centers.append(x + BW / 2)
    if i < len(STAGES) - 1:
        ax.annotate("", xy=(x + BW + GAP - 0.03, YC), xytext=(x + BW + 0.03, YC),
                    arrowprops=dict(arrowstyle="-|>", color=MUTE, lw=1.2,
                                    shrinkA=0, shrinkB=0, mutation_scale=12))

# The part that is not obvious: text leaves the recogniser while speech is
# still arriving, and the synthesiser starts on it before the utterance ends.
ax.annotate("", xy=(centers[3], YC + BH / 2), xytext=(centers[2], YC + BH / 2),
            arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.4, ls=(0, (3.5, 2.5)),
                            connectionstyle="arc3,rad=-0.6", shrinkA=0, shrinkB=0,
                            mutation_scale=13))
ax.text((centers[2] + centers[3]) / 2, YC + 1.0,
        "partial transcript, while you are still speaking", ha="center", va="center",
        fontsize=9.6, color=TEAL, fontweight="bold")

ax.text(X0, 0.78, "during speech", ha="left", va="center", fontsize=8.8, color=TEAL, **MONO)
ax.text(X0, 0.46, "recognise on 2 s windows, prefill the reply prompt", ha="left", va="center",
        fontsize=9.6, color=SOFT)
ax.text(X0, 0.14, "after speech ends", ha="left", va="center", fontsize=8.8, color=BRICK, **MONO)
ax.text(X0 + 1.78, 0.14, "only the unspoken tail remains to transcribe", ha="left", va="center",
        fontsize=9.6, color=SOFT)

ax.legend(handles=[Patch(fc=TEAL_FILL, ec=TEAL, label="GPU, MLX"),
                   Patch(fc=AMBER_FILL, ec=AMBER, label="Neural Engine, CoreML")],
          loc="upper right", bbox_to_anchor=(1.0, 1.04), ncol=2, fontsize=9.4, handlelength=1.3)

save(fig, "pipeline.png")


# ================================================================
# FIGURE 3 — waterfall.png
# Voice-to-voice latency along the SHIPPED configuration sequence.
#
# This is not a simple cumulative ladder, and the chart must not pretend
# it is. The repo records two parallel recogniser branches; 1,058 ms
# belongs to the fallback branch and is deliberately absent here. Every
# bar below is the chosen recogniser, same 11.5 s Hindi utterance. What
# changed at each step is narrated in the page text beside the figure,
# so the chart carries only the value and the absolute saving.
# ================================================================
HISTORY = [
    # label, v2v ms, source
    ("First measured pipeline",        2217, "results/voice-loop-sim-20261025-230410.json"),
    ("Transcribe while they speak",     672, "results/voice-loop-sim-20261025-233349.json"),
    ("Start the reply on the partial",  499, "docs/journey.md stage 8"),
    ("Defer the tail transcription",    459, "docs/journey.md stage 9"),
    ("Prefill during speech",           291, "results/voice-loop-sim-20261027-000752.json"),
]
WORST_FINAL_RUN = 388   # ms, spread across runs of the shipped configuration (page: 291 to 388)

fig, ax = plt.subplots(figsize=(10.4, 4.5), constrained_layout=True)
ys = list(range(len(HISTORY)))[::-1]
H = 0.54

# The shipped configuration's run-to-run spread, drawn at true scale behind its bar.
ax.barh(ys[-1], WORST_FINAL_RUN - HISTORY[-1][1], left=HISTORY[-1][1], height=H,
        color=TEAL_FILL, zorder=2)
ax.annotate("388 worst run", (WORST_FINAL_RUN, ys[-1]), xytext=(0, -12), textcoords="offset points",
            va="top", ha="center", fontsize=9.4, color=TEAL, **MONO)

for i, (y, (label, ms, _src)) in enumerate(zip(ys, HISTORY)):
    final = i == len(HISTORY) - 1
    ax.barh(y, ms, height=H, color=TEAL if final else "#a3abb4", zorder=3)
    inside = ms > 900
    ax.annotate(f"{ms:,} ms", (ms, y),
                xytext=(-10 if (inside or final) else 10, 0), textcoords="offset points",
                va="center", ha="right" if (inside or final) else "left",
                fontsize=12.5 if final else 11, color="#ffffff" if inside else TEXT,
                fontweight="bold" if final else "normal", zorder=5)
    if i > 0:
        prev = HISTORY[i - 1][1]
        saved = prev - ms
        # the saving sits above the bar's top edge, so it never shares a
        # baseline with the value label on the bar's centreline
        ax.annotate(f"\u2212{saved:,} ms   {saved / prev:.0%}", (ms, y + H / 2), xytext=(0, 4),
                    textcoords="offset points", va="bottom",
                    ha="right" if inside else "left", fontsize=9.6, color=BRICK if saved > 100 else MUTE,
                    fontweight="bold" if saved > 100 else "normal", **MONO)

ax.set_title("2,217 ms \u2192 291 ms   7.6\u00d7 faster, end to end", loc="left",
             fontsize=13, color=INK, fontweight="bold", pad=14)
ax.set_yticks(ys)
ax.set_yticklabels([h[0] for h in HISTORY], fontsize=11, color=TEXT)
ax.set_xlim(0, 2700)
ax.set_xlabel("milliseconds from the end of speech to the first reply audio", fontsize=10.5)
ax.set_ylim(-0.55, len(HISTORY) - 0.05)
ax.spines[["top", "right"]].set_visible(False)
ax.xaxis.grid(True, zorder=0)
ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0)
ax.set_xticks([0, 500, 1000, 1500, 2000, 2500])
ax.set_xticklabels(["0", "500", "1,000", "1,500", "2,000", "2,500"])

save(fig, "waterfall.png")
