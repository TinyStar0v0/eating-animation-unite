package dev.eatinganimation.forge.client;

import dev.eatinganimation.common.EatingMath;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.client.renderer.item.ItemPropertyFunction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Predicate registration. Same semantics as the Fabric and NeoForge lines:
 *   eat / drink       = ticks elapsed / 30
 *   eating / drinking = is this stack the one currently being used
 *
 * Only versions 1.21.3 and older need this code. From 1.21.4 the game provides
 * using_item and use_duration itself, and that line is a pure resource pack.
 */
public final class ClientPredicates {

    private ClientPredicates() {
    }

    public static void register() {
        for (Item item : BuiltInRegistries.ITEM) {
            if (item.getDefaultInstance().has(DataComponents.FOOD)) {
                register(item, "eat", ClientPredicates::eat);
                register(item, "eating", ClientPredicates::using);
            }
        }
        // Milk buckets have no FOOD component but still need the drinking animation
        register(Items.MILK_BUCKET, "eat", ClientPredicates::eat);
        register(Items.MILK_BUCKET, "eating", ClientPredicates::using);

        register(Items.POTION, "drink", ClientPredicates::eat);
        register(Items.POTION, "drinking", ClientPredicates::using);
    }

    private static void register(Item item, String name, ItemPropertyFunction function) {
        ItemProperties.register(item, ResourceLocation.withDefaultNamespace(name), function);
    }

    private static float eat(ItemStack stack, ClientLevel level, LivingEntity entity, int seed) {
        if (entity == null || entity.getUseItem() != stack) {
            return 0.0F;
        }
        int elapsed = entity.getTicksUsingItem();
        if (entity instanceof RemotePlayer) {
            // Another player's use progress cannot be read directly; upstream folds it by hand
            int duration = Math.max(1, stack.getUseDuration(entity));
            return duration > 16
                    ? ((float) elapsed / (float) duration) % 1.0F
                    : ((float) elapsed / 32.0F) % 0.5F;
        }
        return EatingMath.progress(elapsed);
    }

    private static float using(ItemStack stack, ClientLevel level, LivingEntity entity, int seed) {
        if (entity == null) {
            return 0.0F;
        }
        return EatingMath.isUsing(entity.isUsingItem(), entity.getUseItem() == stack) ? 1.0F : 0.0F;
    }
}
