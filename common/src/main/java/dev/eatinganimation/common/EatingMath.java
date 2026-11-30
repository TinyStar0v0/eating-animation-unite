package dev.eatinganimation.common;

/**
 * Pure arithmetic, independent of loader and game version.
 *
 * Upstream computes the animation progress as (maxUseTime - useTimeLeft) / 30.0.
 * On 1.21.4+ the equivalent in item model definitions is minecraft:use_duration
 * (ticks elapsed) with scale 1/30, so the constant is kept identical here to keep both
 * version lines animating at the same pace.
 */
public final class EatingMath {

    /** Ticks for one full eating animation cycle (the hard-coded 30.0 upstream). */
    public static final float TICKS_PER_CYCLE = 30.0F;

    private EatingMath() {
    }

    /** Ticks elapsed -> predicate value. 0 at the start, above 1.0 past one full cycle. */
    public static float progress(int elapsedTicks) {
        return elapsedTicks / TICKS_PER_CYCLE;
    }

    /** Only animate when the item is being used and it is this stack that is being used. */
    public static boolean isUsing(boolean usingItem, boolean heldStackMatches) {
        return usingItem && heldStackMatches;
    }
}
