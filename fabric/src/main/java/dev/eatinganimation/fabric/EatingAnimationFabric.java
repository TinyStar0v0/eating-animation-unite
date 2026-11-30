package dev.eatinganimation.fabric;

import dev.eatinganimation.common.EatingMath;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.resource.ResourceManagerHelper;
import net.fabricmc.fabric.api.resource.ResourcePackActivationType;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.item.ModelPredicateProviderRegistry;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.entity.LivingEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;

/**
 * Fabric entrypoint for the 1.21.1 line.
 *
 * The only difference from upstream 1.9.72 is that DrawContextMixin is not registered.
 * That mixin forced the base model into GUI slots; without it the GUI goes through vanilla
 * override resolution and the animated model applies there as well.
 * See docs/upstream-diff.md.
 */
public final class EatingAnimationFabric implements ClientModInitializer {

    private static final String MOD_ID = "eatinganimationid";

    @Override
    public void onInitializeClient() {
        registerPredicates();
        registerSupportPack();
    }

    private void registerPredicates() {
        for (Item item : Registries.ITEM) {
            if (item.getDefaultStack().contains(DataComponentTypes.FOOD)) {
                registerEatPredicates(item);
            }
        }
        // Milk buckets have no FOOD component but still need the drinking animation
        registerEatPredicates(net.minecraft.item.Items.MILK_BUCKET);
        registerDrinkPredicates(net.minecraft.item.Items.POTION);
    }

    private void registerEatPredicates(Item item) {
        ModelPredicateProviderRegistry.register(item, Identifier.ofVanilla("eat"),
                (ItemStack stack, net.minecraft.client.world.ClientWorld world, LivingEntity entity, int seed) ->
                        entity == null || entity.getActiveItem() != stack
                                ? 0.0F
                                : EatingMath.progress(stack.getMaxUseTime(entity) - entity.getItemUseTimeLeft()));

        ModelPredicateProviderRegistry.register(item, Identifier.ofVanilla("eating"),
                (ItemStack stack, net.minecraft.client.world.ClientWorld world, LivingEntity entity, int seed) ->
                        entity != null && EatingMath.isUsing(entity.isUsingItem(), entity.getActiveItem() == stack)
                                ? 1.0F : 0.0F);
    }

    private void registerDrinkPredicates(Item item) {
        ModelPredicateProviderRegistry.register(item, Identifier.ofVanilla("drink"),
                (ItemStack stack, net.minecraft.client.world.ClientWorld world, LivingEntity entity, int seed) ->
                        entity == null || entity.getActiveItem() != stack
                                ? 0.0F
                                : EatingMath.progress(stack.getMaxUseTime(entity) - entity.getItemUseTimeLeft()));

        ModelPredicateProviderRegistry.register(item, Identifier.ofVanilla("drinking"),
                (ItemStack stack, net.minecraft.client.world.ClientWorld world, LivingEntity entity, int seed) ->
                        entity != null && EatingMath.isUsing(entity.isUsingItem(), entity.getActiveItem() == stack)
                                ? 1.0F : 0.0F);
    }

    private void registerSupportPack() {
        FabricLoader.getInstance().getModContainer(MOD_ID).ifPresent(container ->
                ResourceManagerHelper.registerBuiltinResourcePack(
                        Identifier.of(MOD_ID, "supporteatinganimation"),
                        container,
                        ResourcePackActivationType.DEFAULT_ENABLED));
    }
}
