# DrawContextMixin freezes GUI food models — intentional?

Hi, thanks for the mod — I've been porting it around and hit something I can't explain away as a port artifact, so I'd rather ask than guess.

## What the mixin does

`DrawContextMixin#getModel` replaces the resolved model with the **base** model for every food stack:

```java
if (stack.contains(FOOD) && stack.get(CUSTOM_MODEL_DATA) == null)
    return getHeldFoodItemModel(stack, entity, seed);

// getHeldFoodItemModel
BakedModel itemBakedModel = stack.contains(FOOD)
        ? models.getModel(stack)                            // always the base model
        : currentItemBakedModel.getOverrides().apply(...);  // unreachable: caller already checked FOOD
```

Two things make me unsure whether this is deliberate:

1. The `else` branch is unreachable — the method is only called when `contains(FOOD)` is true.
2. The method is named `getHeldFoodItemModel`, which reads like "the model you'd see while holding it" — i.e. the animated one — but it returns the static base model.

Meanwhile the shipped models do define the animation: `assets/minecraft/models/item/apple.json` has `eating: 1` + `eat: 0.35/0.70/0.90` overrides, which can only ever apply outside the GUI path.

## What I did, and why I'm asking

I'm building a NeoForge port for 1.21.1. Since vanilla already resolves those overrides through `ItemRenderer#getModel`, **removing the mixin is enough to get the animation in GUI/hotbar** — no replacement injection needed. That's what I did, and it matches what players see on 1.21.4+, where the data-driven item definitions animate in GUI on their own.

But if the GUI freeze is intentional — e.g. to stop the hotbar icon morphing into a half-eaten apple while you eat — then I've just undone a deliberate fix, and I should put a config behind it defaulting to off.

So: **was freezing the GUI model a deliberate choice, or leftover from the 1.21 data-component refactor?**

## One more thing you may want to know

On 1.21.4+ the mixin can't work at all: GUI item rendering goes through `ItemStackRenderState` and `ItemRenderer#getModel` is no longer on that path. It won't crash — mixin just finds no target — so the config would silently stop doing anything.

Happy to send a PR either way (delete it, or keep it behind a toggle). Thanks!
