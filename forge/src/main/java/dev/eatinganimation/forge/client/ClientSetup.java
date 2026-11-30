package dev.eatinganimation.forge.client;

import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/** Client-only forwarder, kept separate so the server never loads this package. */
public final class ClientSetup {

    private ClientSetup() {
    }

    public static void onClientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(ClientPredicates::register);
    }
}
