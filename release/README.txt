Eating Animation Unite
======================

Sprite animations for edible and drinkable items — one download, three loaders.

This archive contains two files. Pick the one for your game version.

  mods/
    EatingAnimation-Unite-2.0.0+1.21.1-universal.jar
        Minecraft 1.21.1 (also 1.21.2 / 1.21.3)
        One jar that works on Fabric, NeoForge and Forge. No need to pick a loader.

  resourcepacks/
    EatingAnimation-Unite-1.21.4plus.zip
        Minecraft 1.21.4 and newer (1.21.4 through 26.3)
        This is a resource pack, not a mod. Drop it in resourcepacks/ and enable it.

    EatingAnimation-Unite-compat-1.21.1.zip   (optional)
        Extra resource pack with the modded-food animations for 1.21.1 - 1.21.3.
        Only needed if you want to toggle those animations independently, or if you run a
        launcher setup where the bundled pack does not show up. See "Modded food" below.

Why two artifacts
-----------------
Since 1.21.4 Minecraft builds item models from data (assets/<ns>/items/*.json), so the
animation is expressible entirely in a resource pack - no Java, no mixin. Before that line
the animation depends on predicates registered by code, which a resource pack cannot do.
So: mod for 1.21.1-1.21.3, resource pack for 1.21.4+.

Installation
------------
1.21.1:
  Put the jar in .minecraft/mods/.
    Fabric   : Fabric Loader 0.16+ with Fabric API
    NeoForge : 21.1.0 or newer
    Forge    : 52.0 or newer
  Whichever loader you launch with, the same jar is picked up.

1.21.4+:
  Put the zip in .minecraft/resourcepacks/ and enable it under Options -> Resource Packs.
  Client-side only; servers need nothing installed.

Behaviour
---------
- Eating or drinking plays a three-frame animation (0.35 / 0.70 / 0.90) in hand, on the
  hotbar and in inventory slots.
- The NeoForge build has a guiFoodAnimation option (default true). Turning it off freezes
  ordinary food in GUI slots; it requires a game restart. The Forge build does not have
  this toggle yet.
- Stack counts, cooldown overlay and potion tinting follow vanilla rules.

Modded food
-----------
Animation assets for 15 mods are bundled (Farmer's Delight, Create, Botania and more).

- Fabric and NeoForge enable the bundled pack automatically; it shows up as
  "Eating Animation - mods support" in the resource pack list, so you can turn it off.
- Forge merges the same assets into the jar root and does not register a separate pack,
  so there is nothing to toggle there. If you would rather control it, enable
  EatingAnimation-Unite-compat-1.21.1.zip instead; both copies are identical.
- The 1.21.4+ resource pack already contains the modded models, no extra file needed.

Difference from upstream
------------------------
Upstream's DrawContextMixin forces the base model in GUI slots, freezing the icon while you
eat. This build does not include that logic, so the GUI shows the animation too - which is
also what 1.21.4+ does natively. This is deliberate, not a porting mistake; it was reported
upstream as issue #81.

License and credits
-------------------
MIT License, Copyright (c) 2024 theone_ss.
Original mod: https://github.com/Theoness1/EatingAnimation
All frame models and textures come from upstream, unmodified.

The 1.21.4+ data-driven asset layout follows:
https://github.com/Fring-BS/Eating-Animation-Fork (MIT)
