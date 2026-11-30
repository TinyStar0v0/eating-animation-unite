package dev.eatinganimation.forge.client;

import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/** 只在客户端加载的入口转发，避免服务端触碰 client 包。 */
public final class ClientSetup {

    private ClientSetup() {
    }

    public static void onClientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(ClientPredicates::register);
    }
}
