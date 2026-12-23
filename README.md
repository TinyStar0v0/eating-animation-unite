# Eating Animation Unite

One download for every loader, and a continuous version range from **1.21.1 to 26.3**.</a>
<a href="https://www.curseforge.com/minecraft/mc-mods/eating-animation-unite"><img src="https://cf.way2muchnoise.eu/eating-animation-unite.svg?badge_style=for_the_badge" alt="CurseForge"></a>

A port and repackaging of [Eating Animation](https://github.com/Theoness1/EatingAnimation) (MIT),
which originally shipped Fabric-only and split its support across several forks.

| | |
|---|---|
| Mod name | Eating Animation Unite |
| Mod id | `eatinganimationid` (unchanged — configs and saves keep working) |
| Upstream | `Theoness1/EatingAnimation` @ `8dc8b78b` |
| License | MIT (Copyright 2024 theone_ss) |

## Two artifacts, not one per version

| Your game | Use this | Loaders |
|---|---|---|
| **1.21 – 1.21.3** | `mods/EatingAnimation-Unite-2.0.0+1.21.1-universal.jar` | Fabric · NeoForge · Forge — same file |
| **1.21.4 – 26.3** | `resourcepacks/EatingAnimation-Unite-1.21.4plus.zip` | none needed, it is a resource pack |

The split is not arbitrary. 1.21.4 is where Mojang replaced item-model overrides with the
data-driven `assets/<ns>/items/*.json` format, where `using_item` and `use_duration` are
built into the game. Before that line the animation needs code-registered predicates, so a
resource pack alone cannot work — vanilla would evaluate the unknown predicate as `0` and
always pick the static model. After it, no Java is required at all.

Everything on the 1.21.4+ side is a single 314-file item-model definition set
(43 vanilla items + 271 modded compat items).

## Install

**1.21.1 (or 1.21.2 / 1.21.3)** — drop the jar in `.minecraft/mods/`. Pick whichever loader
you like at launch; the same jar declares all three:

- Fabric Loader 0.16+ with Fabric API
- NeoForge 21.1.0+
- Forge 52.0+

**1.21.4+** — drop the zip in `.minecraft/resourcepacks/`, then enable it in
*Options → Resource Packs*. Client-side only; servers need nothing.

## Behaviour

- Eating or drinking plays a three-frame animation (`0.35 / 0.70 / 0.90`) in hand, on the
  hotbar and in inventory slots.
- NeoForge build has a `guiFoodAnimation` config option (default `true`). Turning it off
  freezes ordinary food in GUI slots; it needs a game restart.
- Stack counts, cooldown overlay and potion tinting follow vanilla rules.
- 15 modded food sets are included (Farmer's Delight, Create, Botania, BetterEnd, …).
  Fabric and NeoForge enable the bundled pack automatically; the Forge build merges the
  same assets into the jar root.

## Difference from upstream (on purpose)

Upstream's `DrawContextMixin` forces the **base** model for any food stack, which freezes
the GUI icon while eating. This port does not include that logic: vanilla already resolves
the item overrides through `ItemRenderer#getModel`, so the animated model simply shows up in
GUI as well — matching what players see on 1.21.4+, where the data-driven definitions
animate on their own.

That is a deliberate behavioural difference, not a porting accident. It was reported
upstream: [issue #81](https://github.com/Theoness1/EatingAnimation/issues/81).

Two side effects worth knowing: the mixin is dead code on 1.21.4+ anyway (GUI rendering
goes through `ItemStackRenderState`), and dropping it means the 1.21.1 NeoForge and Forge
ports need no mixin at all.

## Building

Requires JDK 21 (with `javac`) and Python 3.9+.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1   # JDK / Gradle cache / maven reachability
powershell -ExecutionPolicy Bypass -File scripts\build.ps1       # all three loaders -> one jar
```

`build.ps1` locates a real JDK 21, builds each module, then merges the results into
`dist/EatingAnimation-Unite-<version>-universal.jar`. Logs land in `logs/`.

Individual modules can be built on their own — `fabric/`, `neoforge/` and `forge/` are
standalone Gradle projects:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build.ps1 -Only forge
```

Regenerating the 1.21.4+ assets (only needed if upstream models change):

```bash
python tools/gen_item_definitions.py --src out/1.21.1/resources --dst out/1.21.4/resources
python tools/validate_assets.py --root out/1.21.4/resources
python tools/pack_resourcepack.py --src out/1.21.4/resources --out out/EatingAnimation-Unite-1.21.4plus.zip
```

## Layout

```
common/        shared maths, no Minecraft types at all
fabric/        1.21.1 Fabric entrypoint
neoforge/      1.21.1 NeoForge entrypoint + guiFoodAnimation config
forge/         1.21.1 Forge entrypoint
out/1.21.1/    legacy assets (predicate overrides) — the source tree for both lines
tools/         asset generator, validator, jar merger, resource pack packer
scripts/       env check and one-shot build
docs/          project notes, verification log, upstream diff, Chinese README
```

## Status

| | Verified |
|---|---|
| Fabric 1.21.1 | in game |
| NeoForge 21.1.220 / 21.1.268 | in game |
| Forge 52.1.21 | in game |
| 1.21.4+ pack on 26.3 | in game |

Details and the fixes behind them: [`docs/VERIFIED.md`](docs/VERIFIED.md).
Not verified yet: 1.21.2 / 1.21.3 in game, and modded-food compat on the Forge build.

## Credits

Original mod, models and textures: **theone_ss**, spusik_, PinkGoosik, DoctorNight1.
The 1.21.4+ data-driven asset layout follows
[Fring-BS/Eating-Animation-Fork](https://github.com/Fring-BS/Eating-Animation-Fork) (MIT).
Every frame model and texture is taken from upstream unchanged.

夸克盘下载https://pan.quark.cn/s/1150f00d5f12

