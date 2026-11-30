package ru.tpsd.eatinganimationmod;

import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;

@Mod(EatingAnimation.MODID)
public final class EatingAnimation {
    public static final String MODID = "eatinganimationid";
    static final String CLIENT_CONFIG = "eatinganimationid-client.toml";
    private static final ModConfigSpec CLIENT_SPEC;
    private static final ModConfigSpec.BooleanValue GUI_FOOD_ANIMATION;

    static {
        var builder = new ModConfigSpec.Builder();
        GUI_FOOD_ANIMATION = builder.comment("Animate ordinary food in GUI item slots. Requires a game restart.")
                .gameRestart().define("guiFoodAnimation", true);
        CLIENT_SPEC = builder.build();
    }

    public EatingAnimation(ModContainer container) {
        container.registerConfig(ModConfig.Type.CLIENT, CLIENT_SPEC, CLIENT_CONFIG);
    }

    static boolean guiFoodAnimation() {
        return !CLIENT_SPEC.isLoaded() || GUI_FOOD_ANIMATION.getAsBoolean();
    }
}
