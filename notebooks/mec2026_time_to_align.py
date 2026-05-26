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
# # Several communities, one variation
#
# Everything above loaded the *score* — in several editions and formats — and
# recovered its **flow** (the folded page versus the unfolded performance). Flow
# is one half of a robust model of musical time. The other half is **alignment**:
# tying that symbolic score to the recordings people actually made of it.
#
# This is where approaches diverge. Var. XIV of Op. 35 has been aligned and
# analysed by several communities, each working from its own copies of the files,
# in its own format, with its own tool. The two loaders below each ingest one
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
# All alignment artifacts live in this repository under `variation_14/`.

# %%
from timetoalign.loader.alignment import MatchfileLoader, MpmLoader  # noqa: E402

VAR14 = Path("../variation_14").resolve()  # noqa: E402

# %% [markdown]
# ## A — note alignment, five recordings (*parangonar* / Vienna `.match`)
#
# *parangonar* aligns the score to each performance **note by note** and writes
# the correspondences as Vienna `.match` files. Five recordings spanning six
# decades, each tied to the one shared score by a synchronous `MatchClaim` per
# matched note and a `NOMATCH` per unmatched note. `MatchfileLoader` reads all
# five `.match` files in a single `load()` call and assembles them into one
# `AlignmentBundle` with a shared score timeline and one performance timeline
# per recording.

# %%
match_files = sorted((VAR14 / "alignment_data" / "majority_match").glob("*.match"))
bundle_match = MatchfileLoader().load(*match_files).create_alignment_bundle()
bundle_match

# %%
claims = bundle_match.cross_group_claims

{
    "total claims": len(claims),
    "synchronous (matched)": sum(1 for c in claims if c.is_synchronous),
    "NOMATCH (score-only or performance-only)": sum(
        1 for c in claims if not c.is_synchronous
    ),
}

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
mpr = (
    VAR14
    / "performance_data"
    / "mpm_toolbox"
    / "Beethoven_op35_1971Curzon_Var14only.mpr"
)
bundle_mpm = MpmLoader.from_file(mpr).create_bundle()
bundle_mpm

# %%
claims = bundle_mpm.cross_group_claims

{
    "total claims": len(claims),
    "synchronous (matched)": sum(1 for c in claims if c.is_synchronous),
    "NOMATCH (score-only or performance-only)": sum(
        1 for c in claims if not c.is_synchronous
    ),
}

# %% [markdown]
# ---
#
# Two corpora, two formats, two tools, two notions of *what to align* and
# *what to measure* — and two `AlignmentBundle`s with the **same** shape:
# grouped timelines, units linked by `ConversionMap`s, performances tied to the
# score by `MatchClaim`s. Because they share that shape, a single score position
# resolves across any of them with one call (`bundle.get_matchstamp_at(...)`), and
# nothing in the workshop forces the approaches to stand awkwardly side by side.
# The third approach — audio-to-audio alignment of the mdw recordings, spanning
# the *whole* opus rather than one variation — joins them next.
