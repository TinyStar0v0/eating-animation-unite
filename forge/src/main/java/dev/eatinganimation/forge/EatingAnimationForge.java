package dev.eatinganimation.forge;

import dev.eatinganimation.forge.client.ClientSetup;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.fml.loading.FMLEnvironment;

/**
 * Forge 1.21.1 (LexForge 52.x) entrypoint.
 *
 * All client code lives in dev.eatinganimation.forge.client and is only touched after the
 * dist check, so a dedicated server never resolves any net.minecraft.client.* type. The
 * @Mod class itself only registers one event listener.
 */
@Mod(EatingAnimationForge.MODID)
public final class EatingAnimationForge {

    public static final String MODID = "eatinganimationid";

    public EatingAnimationForge() {
        if (FMLEnvironment.dist == Dist.CLIENT) {
            FMLJavaModLoadingContext.get().getModEventBus().addListener(ClientSetup::onClientSetup);
        }
    }
}
