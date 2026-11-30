# Verification log

What was actually run, where, and what came out of it — so nothing gets assumed.

| Date | Subject | Environment | Result | Notes |
|---|---|---|---|---|
| 2026-11-30 | Upstream baseline `8dc8b78b` (Fabric) | JDK 21.0.10 / Gradle 8.6 / Windows 11 | `clean compileJava` **BUILD SUCCESSFUL** (6m13s, 52s warm) | Repro material in `build-report-*` |
| 2026-11-30 | Fabric artifact `eating-animation-fabric` | same | `gradlew build` **BUILD SUCCESSFUL** (4m44s), 1.05 MB / 2305 entries | contains `EatingAnimationFabric`, `EatingMath` |
| 2026-11-30 | 1.21.4+ resource pack | **26.3 client** | **passes**: hand, hotbar and inventory all play the three frames | |
| 2026-11-30 | NeoForge module (adopted MDK project) | Gradle 9.2.1 + MDG 2.0.148 + NeoForge 21.1.268 | `gradlew build` **BUILD SUCCESSFUL**, 1.02 MB | |
| 2026-11-30 | Merged universal jar | — | 2222 entries, 989 KB, zip integrity OK, all metadata present, no duplicate conflicts | |
| 2026-11-30 | Universal jar in game | NeoForge 21.1.268 + Fabric Loader 0.20.1 | **both load and animate** | one jar, two loaders |
| 2026-11-30 | Universal jar, after widening dependency ranges | **NeoForge 21.1.220 / 21.1.268** | **both pass** | 21.1.219 was rejected by an exact version pin |
| 2026-11-30 | Renamed to **Eating Animation Unite** | — | display name and artifact names unified; mod id stays `eatinganimationid` | config file, saves, dependency declarations unchanged |
| 2026-11-30 | Forge 1.21.1 module | ForgeGradle 6.0.24 + Forge 52.1.21 + Gradle 8.6 | `gradlew build` **BUILD SUCCESSFUL**, 1.06 MB | |
| 2026-11-30 | Universal jar in Forge | **Forge 52.1.21** | **passes**: no ResourcePackInfo warning, animation works | after the reobf and `pack.mcmeta` fixes |

## Known gaps

- 1.21.2 / 1.21.3 have not been launched; the jar declares support for them.
- Modded-food compat on the Forge build is included but not yet observed in game.
- Forge build has no `guiFoodAnimation` toggle (that one is NeoForge's `ModelEvent` path).

## Assumption that had to be dropped

The early design expected inventory slots to stay static, on the theory that the GUI path
passes a null entity and the predicate would evaluate to `0`. That is wrong for 1.21.4+:
item model definitions do receive the entity in GUI context, so `using_item` and
`use_duration` evaluate normally and inventory slots animate as well. This also retroactively
confirmed the decision to drop the mixin — no injection is needed for GUI animation.

## Three failures worth remembering

**Exact version pin.** The MDK template writes `versionRange="[${neo_version}]"`, i.e.
`[21.1.268]`, which is an exact-match range. Any other 21.1.x build is rejected at load
time. Now `[21.1.0,)` and minecraft `[1.21.1,1.21.2)` → later `[1.21,1.21.4)`.

**Forgotten reobfuscation.** ForgeGradle 6 still rewrites classes to SRG names by default,
but Forge 21.1+ runs on official names, so the mod dies with
`NoSuchFieldError: ... f_257033_` the moment predicates are registered. Fix:

```groovy
tasks.matching { it.name == 'reobfJar' }.configureEach { enabled = false }
```

Checked by counting symbols in the class bytes: before the fix `f_257033_` appears once and
`ITEM` zero times; after, the reverse.

**Missing `pack.mcmeta`.** Forge loads every mod jar as a resource pack. Without a
`pack.mcmeta` at the jar root it logs `Failed to load a valid ResourcePackInfo` — and the
consequence is not cosmetic: the whole `assets/` tree is never mounted, so models and
textures do not load and the mod behaves as if it were absent. Fabric and NeoForge tolerate
the omission, which is why only Forge exposed it.
