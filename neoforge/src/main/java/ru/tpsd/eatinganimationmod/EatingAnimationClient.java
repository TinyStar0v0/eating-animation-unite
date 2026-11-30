package ru.tpsd.eatinganimationmod;

import java.util.ArrayList;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.client.renderer.item.ItemPropertyFunction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.event.AddPackFindersEvent;

@EventBusSubscriber(modid = EatingAnimation.MODID, value = Dist.CLIENT)
public final class EatingAnimationClient {
    private EatingAnimationClient() {}

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(EatingAnimationClient::registerProperties);
    }

    @SubscribeEvent
    public static void addBuiltInPack(AddPackFindersEvent event) {
        event.addPackFinders(
                ResourceLocation.fromNamespaceAndPath(EatingAnimation.MODID, "resourcepacks/supporteatinganimation"),
                PackType.CLIENT_RESOURCES, Component.literal("Eating Animation – Mods Support"),
                PackSource.BUILT_IN, false, Pack.Position.TOP);
    }

    private static void registerProperties() {
        var foods = new ArrayList<>(BuiltInRegistries.ITEM.stream()
                .filter(item -> item.getDefaultInstance().has(DataComponents.FOOD)).toList());
        foods.add(Items.MILK_BUCKET);
        for (Item food : foods) {
            register(food, "eat", EatingAnimationClient::eat);
            register(food, "eating", EatingAnimationClient::using);
        }
        register(Items.POTION, "drink", EatingAnimationClient::elapsed);
        register(Items.POTION, "drinking", EatingAnimationClient::using);
    }

    private static void register(Item item, String name, ItemPropertyFunction property) {
        ItemProperties.register(item, ResourceLocation.withDefaultNamespace(name), property);
    }

    private static float eat(ItemStack stack, ClientLevel level, LivingEntity entity, int seed) {
        if (entity == null) return 0.0F;
        if (entity instanceof RemotePlayer) {
            if (stack.getUseDuration(entity) > 16) {
                return entity.getUseItem() != stack ? 0.0F :
                        ((float) entity.getTicksUsingItem() / (float) stack.getUseDuration(entity)) % 1;
            }
            return entity.getUseItem() != stack ? 0.0F :
                    ((float) entity.getTicksUsingItem() / 32.0F) % 0.5F;
        }
        return elapsed(stack, level, entity, seed);
    }

    private static float elapsed(ItemStack stack, ClientLevel level, LivingEntity entity, int seed) {
        return entity == null || entity.getUseItem() != stack ? 0.0F :
                (stack.getUseDuration(entity) - entity.getUseItemRemainingTicks()) / 30.0F;
    }

    private static float using(ItemStack stack, ClientLevel level, LivingEntity entity, int seed) {
        return entity != null && entity.isUsingItem() && entity.getUseItem() == stack ? 1.0F : 0.0F;
    }
}
