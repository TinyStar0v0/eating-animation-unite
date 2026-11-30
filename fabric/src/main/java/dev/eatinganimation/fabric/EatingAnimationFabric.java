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
 * 1.21.1 版本线的 Fabric 入口。
 *
 * 与上游 1.9.72 的差异只有一处：不注册 DrawContextMixin。
 * 上游那个 mixin 会把 GUI 里的食物模型强制换回基础模型；去掉之后，物品栏/快捷栏
 * 会走原版的 override 解析，动画模型自然生效。详见 docs/upstream-diff.md。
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
