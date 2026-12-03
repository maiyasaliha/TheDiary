# The Diary

A command-line diary that slowly forgets — and quietly rewrites — what you tell it. Every entry is altered a little each time you read it, grows until it overflows into its neighbours, sometimes gets replaced by a memory that never happened, and can eventually be forgotten entirely.

Part of [**chm**](https://github.com/maiyasaliha/chm) (*Can't Help Myself*), a series of small programs about ordinary human failings. The Diary is about how memory actually works: not a recording you play back, but something *reconstructed*, and quietly edited, every time it's recalled.

## Overview

On the surface it's a plain CLI — write dated entries, list them, view them. The point is underneath: the act of *reading* a memory is what damages it. An entry left alone is safe; recalling one rewrites it. The piece takes a few real findings about memory — reconstruction, reconsolidation, false memories — and cranks them well past their real strength, on purpose. A separate, un-corrupted ledger quietly records the truth, so the diary can later be confronted with what really happened.

## How it works

```mermaid
flowchart TD
    CLI["program.py — CLI loop"] --> D["diary.Diary — orchestrates"]
    D --> ME["memory_engine — byte block, overflow, wrap, allocator"]
    D --> RT["retelling — recall-drift: paraphrase / filler / borrow"]
    D --> CF["confabulator — order-2 Markov, invents false entries"]
    D --> LG["ledger — append-only record of what was real"]
    RT --> ME
    ME --> F1[("memory.txt + metadata.json")]
    LG --> F2[("ledger.json")]
    D -->|reveal| RV[("reveal.txt")]
```

- **`memory_engine.py`** — the substrate. One `bytearray` of 50 fixed regions; each entry stores its byte-length in its first box, then its text. Reads/writes, overflow, persistence, and the "overwrite the least-recently-read slot" policy live here.
- **`retelling.py`** — distortion on recall. `paraphrase` (hedge a word: *"sure" → "pretty sure"*), `filler` (insert a word that was never there), `borrow` (splice in a word from a neighbouring entry), dispatched by probability.
- **`confabulator.py`** — an order-2 Markov generator that invents a whole new entry in the diary's own voice, behind a gate that only lets it "lie" once there are enough branch points to do so convincingly.
- **`ledger.py`** — an append-only, un-corrupted record of every entry ever written, keyed by a stable id, marking each as real or fabricated. The diary forgets; the ledger doesn't.
- **`diary.py`** — the `Diary` object: holds the byte block, metadata and ledger; exposes write / list / view / reveal. Viewing an entry recalls it (drift) and *may* confabulate a new false one.
- **`program.py`** — the CLI loop.

State lives in three files: `memory.txt` (the raw byte block), `metadata.json` (per-slot `last_seen` + id, un-corrupted), and `ledger.json` (the truth record). `reveal` writes a fourth, `reveal.txt`. All are git-ignored.

## Tech stack

Python 3, standard library only. No dependencies.

## Run it

```bash
python program.py
```

Commands: `write`, `list`, `view`, `reveal`, `help`, `ciao` (quit). `reveal` writes `reveal.txt` — the confrontation (see below). State files are created in the working directory.

## The reveal

`reveal` is the payoff. For everything the ledger has ever seen, it writes out:

- **Real, still here** — the true original beside what the diary now remembers (how far it's rotted).
- **Never happened** — a fabricated entry, shown as planted vs. what it's since drifted into.
- **Forgotten** — entries (real or fabricated) the diary has overwritten entirely, recoverable only from the ledger.

## Design decisions

The project *is* the way the corruption is built, so the choices that matter:

- **Simulated, not faked.** The corruption runs on a real `bytearray`. A write whose byte-length exactly matches its slice is a clean overwrite — so a too-long entry genuinely spills past its region into the next one's bytes. A real buffer overflow; the neighbour's corruption isn't scripted, it falls out of the rules.
- **Length-in-block, so damage has two stages.** Each entry keeps its length in its own first byte. An overflow first rewrites a neighbour's *words*; if it reaches the neighbour's length byte, it changes how much that entry *thinks it remembers*.
- **Wrap, don't cap.** Recall makes entries grow; when a length passes 255 it wraps (`length % 256`) rather than clamping — honest `uint8` overflow. An over-recalled memory can suddenly collapse to a stub.
- **Read through the damage.** Decoding uses `errors="replace"`, so corrupted bytes surface as `�` inside the entry instead of crashing. The corruption is the output, not an error.
- **Confabulation is born from a recall.** Viewing an entry can spawn a nearby false one, stitched by a Markov chain from the diary's *current* (already-drifted) entries — so it lies in the voice of what it now, inaptly, remembers. A capability gate holds it back until there's enough material to *lie convincingly*.
- **Truth lives outside the corrupting block.** `metadata.json` (which drives honest forgetting) and `ledger.json` (the record of what was real) are never corrupted. So the reveal can hold the *real past* up against the *rotted present* — including entries the diary itself has lost.
- **The modules mirror the idea.** Physical decay (`memory_engine`), drift-on-recall (`retelling`), invention (`confabulator`) and the incorruptible record (`ledger`) are kept separate — different ways a memory betrays you, and the one thing that doesn't.

## Limitations & next steps

- The core piece is complete: recall-drift, overflow, wrap, finite-and-forgetting storage, confabulation, and the reveal.
- Possible future layers, designed but not built: dates that drift *inside* an entry, and retrieval-induced *fading* (a quieter forgetting than overwrite).
