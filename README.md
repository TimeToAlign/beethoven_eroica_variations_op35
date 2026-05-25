# Beethoven, *15 Variations and Fugue on an Original Theme*, Op. 35 ("*Eroica* Variations")

A workshop data set, and a small argument about our disciplines.

## Why this repository exists

While preparing this workshop, the same handful of source files for one piece
were copied from their origin to a new place, transformed, and often renamed —
again and again — because each tool, each task, each collaborator needed the
data in a *particular* shape: this score format for that aligner, those onsets
for this performance analysis, a different audio container for yet another
viewer. The result is a folder of artifacts that all describe the same music yet
sit in mutually unintelligible formats, produced by mutually unaware tools.

That is exactly what happens at scale across **MIR**, **computational
musicology**, and **digital musicology**. Different groups align and analyse the
"same" piece and report diverging results — different alignments, different
performance profiles — with **no shared way to ask whether the underlying data is
even comparable in principle**. The approaches and their outputs end up standing
oddly side by side, never quite meeting.

This repository is that situation in miniature: the literal pile of files that
accumulated around Op. 35. It is also the argument for a fix. **Time To Align!**
(`timetoalign`) supplies one robust model of musical time, into which every one
of these artifacts can be loaded and expressed as a *single information blob* for
the piece — so that what the approaches share becomes visible, and where they
diverge becomes measurable rather than merely adjacent.

The workshop turns on two questions every approach answers, differently.

## Axis A — the alignment

Every approach agrees that audio (the **physical** domain) must be connected to a
symbolic encoding (the **logical** domain). They disagree on *what unit* carries
that connection:

| Rung | Aligns… | In this repository | What it buys |
|---|---|---|---|
| 1 | **Note events** | `variation_14/` *parangonada* export; MPM-Toolbox `.mpr` | Finest grain; note-by-note correspondence, with explicit `NOMATCH` for gaps |
| 2 | **Unique onsets** | CPJKU *Performance Precision* (note level) | One anchor per distinct attack, robust to chords |
| 3 | **Beats** | CPJKU per-beat alignment; *parangonada* per-beat tempo | Metrically meaningful, sparse, tempo-friendly |
| 4 | **Audio ↔ audio** | `variation_14/mdw/` (Listen Here!) | Align recordings *to each other*; place one object on any stretch of one recording and it is instantly placed in all the others ("*Listen Here!*") |

Several corpora occupy more than one rung at once. *Performance Precision* aligns
at note **and** bar **and** beat simultaneously and tags each correspondence with
its granularity. The audio-to-audio approach (rung 4) is categorically different:
it never touches the score at all, yet by warping recordings onto a common
reference grid it makes every recording reachable from every other.

## Axis B — the performance features, and how they are formalised

Once aligned, what is actually *analysed* about the playing — and by what means?

| Source | Feature(s) | Formalism |
|---|---|---|
| *parangonada* (parangonar) | Per-beat **tempo** (BPM) and **dynamics** (velocity mean/peak), measured | Events on each performance timeline |
| CPJKU `performance_data/` | Per-measure **beats** (`.beats`) and **dynamics** (`.dyn`) | Tabular measurements per recording |
| MPM-Toolbox | **Modelled** tempo curve, dynamics, articulation (expressive markup) *plus* the **observed** alignment, *plus* a spectrogram | Formal performance model (`.mpm`) over three domains, beside the observation |
| mdw / Listen Here! | **Relative timing / tempo** across players | Implicit in the audio-to-audio warp; no symbolic features |

So the corpora differ not only in *what* they measure (timing, loudness,
articulation) but in *what kind of thing* the measurement is: a faithful
observation, a formal model, or an emergent property of a warp. **Time To Align!**
carries all of them as events and conversion maps on the same set of linked
clocks, so they can finally be read against one another.

## What is in here

```
full/                     The complete Op. 35, in several score editions and formats
  measures/ notes/ chords/   ms3-style TSV extracts
  musicXML/ MEI/ MS4/        score sources and re-exports
  flows/                     folded↔unfolded flow synopsis
variation_14/             Var. XIV, the most heavily worked-over movement
  audio/                     five historic recordings (FLAC / WAV)
  MEI/ MIDI/ MS4/ PDF/       score + transcriptions (transkun, hFT, HighRes, …)
  alignment_data/            note-level alignments (transkun, majority match)
  performance_data/CPJKU/    per-measure beats and dynamics, per recording
  mdw/                       six mdw student recordings + a Listen Here! audio↔audio alignment of the WHOLE opus
notebooks/                The workshop notebook (jupytext-synced)
```

The same piece appears here as: three score editions; MusicXML, MEI, MS4, and TSV
encodings; five-plus commercial recordings and six student recordings; several
independent transcriptions; and at least four kinds of alignment. That
multiplicity is the point.

A note on scope: every alignment under `variation_14/` concerns **Var. XIV
alone**, except the `mdw/` audio-to-audio alignment, which spans the **entire
Op. 35**. A model of musical time worth its name must hold both in one structure
without strain — which is what the workshop sets out to show.

## The notebook

`notebooks/mec2026_time_to_align.py` (jupytext `py:percent`; `.ipynb` is the
synced output) is the running companion. It first recovers the score's flow
structure across editions, then loads three communities' Var. XIV artifacts —
the *parangonada* note alignment, the CPJKU multi-granularity alignment, and the
MPM-Toolbox modelled+observed project — each in a single cell, each landing in
the same `AlignmentBundle` shape. Test corpora are fetched on demand via
`ensure_data(...)`; no data is bundled in this repository.

```bash
pip install -e .          # the timetoalign package, editable
jupytext --sync notebooks/mec2026_time_to_align.py
```
