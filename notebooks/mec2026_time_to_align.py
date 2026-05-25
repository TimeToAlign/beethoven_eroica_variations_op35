# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.3
#   kernelspec:
#     display_name: Python 3 (ipykernel)
#     language: python
#     name: python3
# ---

# %% [markdown]
# ToDo: This notebook has not been vetted yet and therefore not been integrated into the documentation.
#
# # How to Use Flow Control and FlowMaps
#
# A musical score is compact: a repeated section appears once on the page but is
# played two or more times in performance.  A {{< glossary Timeline >}} that models
# the printed page is **folded** — coordinates are shared across multiple playthrough
# instances.  A recording is **unfolded** — every event occupies a unique physical
# time point.
#
# {{< glossary Break >}} and {{< glossary Jump >}} are the two primitives that encode
# this structure.  A **FlowMap** is the bidirectional coordinate transformation that
# connects the folded and unfolded views.
#
# **Learning objectives:**
#
# 1. Construct {{< glossary Break >}} and {{< glossary Jump >}} objects by hand
# 2. Load a score and inspect its flow structure via `FlowController`
# 3. Compare all `FlowMode` variants and their effect on unfolded length
# 4. Use `FlowMap.unfold()` and `FlowMap.fold()` for coordinate transformation
# 5. Attach a `FlowMap` to a {{< glossary Timeline >}} and query it by id
# 6. Build a custom `FlowMap` from explicit quarter-beat section boundaries
#
# **Prerequisites:** `how01_manual_timeline_construction`, `how01_coordinate_math`

# %% [markdown]
# ## Setup

# %%
from fractions import Fraction
from pathlib import Path

import pandas as pd

from timetoalign import Coordinate, TimeUnit
from timetoalign.core.enums import ActivationCondition, FlowControlElement, FlowMode
from timetoalign.loader.score import TSVLoader
from timetoalign.timelines.flow import FlowMap, compute_qb_sections
from timetoalign.timelines.flowcontrol import Break, Jump

DATA_DIR = Path("../full/measures").resolve()
FULL_TSV = DATA_DIR / "Beethoven_op35_Forberg1922edition_full.measures.tsv"
COUNT_THROUGH_TSV = DATA_DIR / "15-variations-and-fugue-in-e-flat-major-op-35-eroica-ludwig-van-beethoven.measures.tsv"
PER_VARIATION_TSV = DATA_DIR / "15-variations-and-fugue-in-e-flat-major-op-35-eroica-variations-ludwig-van-beethoven.measures.tsv"

# %%
full_loader = TSVLoader.from_file(FULL_TSV)
full_controller = full_loader.create_flow_controller()
full_controller

# %%
count_through_loader = TSVLoader.from_file(COUNT_THROUGH_TSV)
count_through_controller = count_through_loader.create_flow_controller()
count_through_controller

# %%
per_variation_loader = TSVLoader.from_file(PER_VARIATION_TSV)
per_variation_controller = per_variation_loader.create_flow_controller()
per_variation_controller

# %% [markdown]
# ---
#
# # Three communities, one variation
#
# Everything above loaded the *score* — in several editions and formats — and
# recovered its **flow** (the folded page versus the unfolded performance). Flow
# is one half of a robust model of musical time. The other half is **alignment**:
# tying that symbolic score to the recordings people actually made of it.
#
# This is where approaches diverge. Var. XIV of Op. 35 has been aligned and
# analysed by several communities, each working from its own copies of the files,
# in its own format, with its own tool. The three loaders below each ingest one
# such community's artifacts — *for the same variation* — and arrange them as one
# `AlignmentBundle`. The point of the workshop is what they share and how
# differently they reach it (see this repository's README, axes **A** and **B**).
#
# Each demonstration is deliberately one cell: create the loader, show the
# bundle. The bundle's repr reports the timelines, groups, units, and
# `MatchClaim`s it carries — the common structure every approach lands in.

# %% [markdown]
# ## Setup
#
# The three corpora are fetched on demand and cached locally.

# %%
from timetoalign.loader.alignment import (  # noqa: E402
    MpmLoader,
    ParangonadaLoader,
    PerformancePrecisionLoader,
)
from timetoalign.testdata import ensure_data  # noqa: E402

# %% [markdown]
# ## A — note alignment, five recordings (*parangonar* / *parangonada*)
#
# *parangonar* aligns the score to a performance **note by note** and exports a
# *parangonada* CSV triple (score notes, performed notes, correspondences). Five
# recordings spanning six decades, each tied to the one shared score by a
# synchronous `MatchClaim` per matched note and a `NOMATCH` per gap. **Axis B:**
# each performance also carries its measured per-beat tempo (BPM) and dynamics
# (velocity) as events.

# %%
parangonada_root = ensure_data("parangonar")
bundle_parangonada = ParangonadaLoader.from_file(
    parangonada_root / "Beethoven_Eroica_op35-cpjku"
).create_bundle()
bundle_parangonada

# %% [markdown]
# ## A — note **and** bar **and** beat, seven recordings (CPJKU *Performance Precision*)
#
# The same alignment problem, attacked at **three granularities at once**: every
# recording is aligned to the score at note, bar, and beat level, and each
# `MatchClaim` is tagged with the granularity that produced it. Seven recordings,
# a few thousand claims. This is the approach that aligns *unique onsets* and
# *beats* as well as notes — several of axis A's rungs in a single corpus.

# %%
performance_precision_dir = ensure_data("performance_precision")
bundle_performance_precision = PerformancePrecisionLoader.from_file(
    performance_precision_dir
).create_bundle()
bundle_performance_precision

# %% [markdown]
# ## A + B — a modelled performance and an observed one (MPM-Toolbox)
#
# An MPM-Toolbox project carries two accounts of one recording: a *modelled*
# performance overlay (`.mpm` — tempo, dynamics, articulation as expressive
# markup, plus a modelled quarters→seconds tempo curve) and an *observed*
# audio-to-score alignment (`.mpr`). The bundle spans three domains —
# logical (score), physical (performance seconds/samples), and graphical (the
# recording's spectrogram as a pixel time axis). **Axis B** at its richest: not
# just measured features, but a formal performance model alongside the observation.

# %%
mpm_root = ensure_data("mpm_toolbox")
mpr = (
    mpm_root
    / "MPRproject_1971Curzon_VariationXIV"
    / "Beethoven_op35_1971Curzon_Var14only.mpr"
)
bundle_mpm = MpmLoader.from_file(mpr).create_bundle()
bundle_mpm

# %% [markdown]
# ---
#
# Three corpora, three formats, three tools, three notions of *what to align* and
# *what to measure* — and three `AlignmentBundle`s with the **same** shape:
# grouped timelines, units linked by `ConversionMap`s, performances tied to the
# score by `MatchClaim`s. Because they share that shape, a single score position
# resolves across any of them with one call (`bundle.get_matchstamp_at(...)`), and
# nothing in the workshop forces the approaches to stand awkwardly side by side.
# The fourth approach — audio-to-audio alignment of the mdw recordings, spanning
# the *whole* opus rather than one variation — joins them next.
