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
# A score is **folded**: a repeated section is printed once but played several times, while a recording is **unfolded**, with every event at a unique time point. {{< glossary Break >}} and {{< glossary Jump >}} encode this structure, and a **FlowMap** transforms coordinates between the folded and unfolded views.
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
# # Aligning the score to recordings
#
# The cells above loaded the score and recovered its flow. The other half of a time model is **alignment**: tying the symbolic score to the recordings made of it. The loaders below each ingest one alignment dataset for Var. XIV and assemble it into a single `AlignmentBundle`, whose repr reports the timelines, groups, units, and `MatchClaim`s it carries.

# %% [markdown]
# ## Setup
#
# All alignment artifacts live in this repository under `variation_14/`.

# %%
from timetoalign.alignment.claims import MatchClaim  # noqa: E402
from timetoalign.loader.alignment import (  # noqa: E402
    ListenHereLoader,
    MatchfileLoader,
    MpmLoader,
)

VAR14 = Path("../variation_14").resolve()  # noqa: E402

# %% [markdown]
# ## Note alignment, five recordings (*parangonar* / Vienna `.match`)
#
# *parangonar* aligns the score to each performance note by note and writes the correspondences as Vienna `.match` files. `MatchfileLoader` reads all five recordings in one `load()` call, producing one `AlignmentBundle` with a shared score timeline and one performance timeline per recording, linked by a `MatchClaim` per matched note and a `NOMATCH` per unmatched note.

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
# ## A modelled and an observed performance (MPM-Toolbox)
#
# An MPM-Toolbox project carries two accounts of one recording: a modelled performance overlay (`.mpm` — expressive markup plus a quarters→seconds tempo curve) and an observed audio-to-score alignment (`.mpr`). The resulting bundle spans three domains — logical (score), physical (performance seconds/samples), and graphical (the recording's spectrogram as a pixel axis).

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
# ## Audio-to-audio alignment, the whole opus (*Listen Here!*)
#
# *Listen Here!* aligns recordings **to each other** — no score — across the whole set of variations. Six mdw recordings of the complete Op. 35 are warped onto one shared reference grid, tying every recording to every other by a synchronous `MatchClaim` at each grid column: a complete pairwise topology of `C(6, 2) = 15` pairs × the grid's columns, over a million claims. They are held columnar in a `MatchClaimField`, reached through the uniform `get_field` API rather than exploded into Python objects.

# %%
listen_here_loader = ListenHereLoader.from_file(
    Path("../full/alignment_data/listen_here/alignment.json").resolve()
)
bundle_listen_here = listen_here_loader.create_bundle()
bundle_listen_here

# %%
field = listen_here_loader.get_field(MatchClaim)

{
    "recordings": len(listen_here_loader.recording_keys),
    "reference recording": listen_here_loader.reference,
    "pairwise claims (15 pairs × grid columns)": len(field),
}
