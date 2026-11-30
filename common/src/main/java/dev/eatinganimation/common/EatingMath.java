package dev.eatinganimation.common;

/**
 * 与加载器和游戏版本无关的纯计算。
 *
 * 上游把动画进度写成 (maxUseTime - useTimeLeft) / 30.0，1.21.4+ 的物品模型定义里
 * 对应的东西是 minecraft:use_duration（已用刻数）+ scale 1/30，这里保留同一个常量，
 * 保证两条版本线的动画节奏一致。
 */
public final class EatingMath {

    /** 一个完整进食动画周期对应的刻数（上游硬编码的 30.0）。 */
    public static final float TICKS_PER_CYCLE = 30.0F;

    private EatingMath() {
    }

    /** 已用刻数 -> 谓词值。0 表示刚开始，1.0 以上表示超过一个周期。 */
    public static float progress(int elapsedTicks) {
        return elapsedTicks / TICKS_PER_CYCLE;
    }

    /** 物品使用中且用的就是这一格时才算动画，否则回到静态模型。 */
    public static boolean isUsing(boolean usingItem, boolean heldStackMatches) {
        return usingItem && heldStackMatches;
    }
}
