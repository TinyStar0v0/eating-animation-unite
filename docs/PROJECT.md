# Project card: Eating Animation Unite

- Upstream: `Theoness1/EatingAnimation` @ `8dc8b78b2d7a73fa1895ca1d6bdb0c10eea5aca3`
- License: GPL-3.0-or-later for code and assets (`LICENSE`; relicensed from upstream MIT, Copyright 2024 theone_ss)
- Size: 4 Java files upstream, 1 mixin, 939 frame models, 957 textures
- Goal: continuous support from 1.21.1 onward, one jar per version line covering
  Fabric + NeoForge + Forge

## Why this niche

Coverage as of late 2026, checked against project metadata rather than store tags:

| MC | Fabric | NeoForge | Forge |
|---|---|---|---|
| 1.21 / 1.21.1 | upstream 1.9.72 | Matyrobbrt 6.0.1 (`minecraft [1.21.0,1.22)`) | — |
| 1.21.3 | upstream 1.9.73 | same, nominally | — |
| 1.21.4 – 26.3 | Fring-BS fork | Fring-BS fork | — |

By version alone only Forge 1.21+ is empty — and that platform is shrinking, so it would not
justify a project on its own. The actual gap is the **combination**: three projects, each
covering one loader or one slice of versions, and users picking the wrong jar crash-land.

Two things make this worth building:

1. Forge 1.21.1 genuinely has no eating-animation mod. The official Forge port stopped at
   1.20.1.
2. Nobody ships one artifact that all three loaders accept, even though this mod's Java
   surface is tiny enough that it is possible.

## Three decisions

1. **No GUI render injection** (upstream's `DrawContextMixin` is not carried over).
   See `upstream-diff.md`. This also removes the one piece that would silently break on
   1.21.4+.
2. **One jar per version line, not one jar for everything.** The resource layer changes
   completely at 1.21.4 (`overrides` → `items/*.json`), and the code layer goes from
   "register predicates" to "do nothing at all". Forcing them together would need runtime
   version probing, which buys one fewer download link and costs testability on both lines.
3. **No Architectury.** The shared part is a few dozen lines of arithmetic; another
   abstraction layer would only make the 26.x upgrade harder.

## Version matrix to test

| Line | Fabric | NeoForge | Forge |
|---|---|---|---|
| A | 1.21.1, 1.21.3 | 21.1.x | 52.1.x |
| B | 1.21.4, 1.21.6, 1.21.8, 1.21.11 | same | — |
| B | 26.1.2, 26.3 | same | — |

## Acceptance, per cell

- [ ] Eating an apple or bread shows three frames on the hotbar
- [ ] Inventory slots animate too (verified — do not judge this as a bug)
- [ ] Potion liquid colour is correct (`potion` tint)
- [ ] Stack counts and cooldown overlay are not disturbed
- [ ] Bundled compat assets work (Farmer's Delight and friends)
- [ ] A dedicated server does not crash on client-only classes
