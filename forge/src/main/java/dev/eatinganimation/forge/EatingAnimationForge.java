package dev.eatinganimation.forge;

import dev.eatinganimation.forge.client.ClientSetup;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.fml.loading.FMLEnvironment;

/**
 * 1.21.1 / Forge（LexForge 52.x）入口。
 *
 * 客户端代码全部关在 dev.eatinganimation.forge.client 包里，服务端启动时不会加载到
 * 任何 net.minecraft.client.* 类型——@Mod 类本身只做一次事件总线的注册。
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
