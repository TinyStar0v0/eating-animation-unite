# Building and verifying

## The three modules

| Module | Origin | Build stack |
|---|---|---|
| `fabric/` | ported from upstream 1.21.1 | Gradle 8.6 + Loom 1.6-SNAPSHOT |
| `neoforge/` | the working 1.9.72-neoforge.2 project, adopted | Gradle 9.2.1 + ModDevGradle 2.0.148 + NeoForge 21.1.268 |
| `forge/` | new, 1.21.1 Forge 52.x | Gradle 8.6 + ForgeGradle 6.0.24 |

All three share mod id `eatinganimationid` and read resources from `out/1.21.1/resources`,
so the merged jar has byte-identical assets and no duplicate conflicts.

## 0. Prerequisites

| Need | Notes |
|---|---|
| JDK 21 **with `javac`** | a JRE or a Minecraft runtime is not enough |
| Python 3.9+ | asset generation and jar merging |
| Git | Gradle plugins are fetched over the network |

On Windows, check `JAVA_HOME` first — pointing it at a `java.exe` rather than a JDK root
produces `JAVA_HOME is set to an invalid directory`. The scripts find a real JDK 21
themselves, but for manual builds set it explicitly:

```powershell
$env:JAVA_HOME = 'C:\path\to\jdk-21'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
```

## 1. Sanity check (10 seconds)

```powershell
powershell -ExecutionPolicy Bypass -File scripts\check-env.ps1
```

Reports which JDK 21 it found, whether the Gradle distribution is cached, and whether the
three Maven endpoints are reachable. **If `maven.neoforged.net` is unreachable, the NeoForge
module cannot build** — that is its only dependency source.

## 2. One-shot build

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build.ps1
```

| Flag | Purpose |
|---|---|
| `-Only fabric` / `-Only neoforge` / `-Only forge` | build a single module |
| `-Retry 2` | retry each build twice (useful on flaky networks) |
| `-NoMerge` | build only, skip the merge |

Output: `dist/EatingAnimation-Unite-<version>-universal.jar`
Logs: `logs/<module>-build.log`

On Windows the two `.bat` files at the repository root do the same thing on double-click.

## 3. Manual equivalent

```powershell
cd fabric   ; .\gradlew.bat build --stacktrace
cd ..\neoforge ; .\gradlew.bat build --stacktrace
cd ..\forge ; .\gradlew.bat build --stacktrace

cd ..
python tools\merge_jars.py `
  --fabric   fabric\build\libs\EatingAnimation-Unite-2.0.0+1.21.1.jar `
  --neoforge neoforge\build\libs\EatingAnimation-Unite-2.0.0+1.21.1.jar `
  --forge    forge\build\libs\EatingAnimation-Unite-2.0.0+1.21.1.jar `
  --out dist\EatingAnimation-Unite-2.0.0+1.21.1-universal.jar
```

The merge warns when the same path exists in more than one jar with different bytes. One
warning is expected and harmless: `dev/eatinganimation/common/EatingMath.class`, because
Loom remaps its copy while the Forge/NeoForge builds compile it directly. The class contains
no Minecraft types, so either copy behaves identically.

## 4. Testing the 1.21.4+ line without any build

That line has no Java at all:

```powershell
python tools\pack_resourcepack.py --src out\1.21.4\resources --out out\EatingAnimation-Unite-1.21.4plus.zip
```

Drop the zip into `.minecraft/resourcepacks/` on 1.21.4+ and enable it. No JDK, no Gradle,
no network.

## 5. In-game checklist

1. Main menu loads; resource pack list shows no red entries (`F3+T` to reload)
2. Eating an apple: hotbar shows three frames (0.35 / 0.70 / 0.90)
3. Inventory slots animate as well — expected, not a bug
4. Drinking a potion: liquid colour correct, not white
5. Stack counts, cooldown overlay, durability bar all intact
6. With Farmer's Delight installed, `apple_pie_slice` and friends animate too
7. Dedicated server starts without `NoClassDefFoundError` (all entrypoints are client-only)

## 6. Error reference

| Symptom | Cause | Fix |
|---|---|---|
| `JAVA_HOME is set to an invalid directory` | JAVA_HOME points at an executable | use `build.ps1`, or set it per §0 |
| `Unexpected character: '?' @ line 1` | `build.gradle` saved with a UTF-8 BOM | save as UTF-8 without BOM |
| `No matching variant of net.fabricmc:fabric-loom:1.7.x` | Loom 1.7 plugin metadata vs Gradle 8.6 | use `1.6-SNAPSHOT` |
| `Could not resolve net.fabricmc:...` | maven.fabricmc.net hiccup | retry, or configure a mirror |
| `Could not resolve net.neoforged...` / plugin not found | maven.neoforged.net unreachable | proxy, or skip the NeoForge module |
| `Could not GET ... The server may not support the client's requested TLS protocol versions` | local TLS interception | add `-Dhttps.protocols=TLSv1.2 -Djdk.tls.client.protocols=TLSv1.2` to `org.gradle.jvmargs` |
| `NoSuchFieldError: ... f_xxxxxx_` | ForgeGradle reobfuscated to SRG | disable `reobfJar` (see `docs/VERIFIED.md`) |
| `Failed to load a valid ResourcePackInfo` | no `pack.mcmeta` at jar root | add one (`pack_format` 34 for 1.21.1–1.21.3) |
| Resource pack shows a format warning | `pack_format` mismatch | change `PACK_FORMAT` in `tools/pack_resourcepack.py` |

## 7. What to send when something breaks

The full command output plus the matching log file (`logs/<module>-build.log`). Do not
screenshot and do not trim — the first `error:` line is the only part that matters.
