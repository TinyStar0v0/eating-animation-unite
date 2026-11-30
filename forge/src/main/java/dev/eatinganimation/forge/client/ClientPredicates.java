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
 * 谓词注册。与 NeoForge/Fabric 两条线用的是同一套语义：
 *   eat / drink   = 已用刻数 / 30
 *   eating / drinking = 是否正在用这一格
 *
 * 注意：只有 ≤1.21.3 需要这段代码。1.21.4 起原版自带 using_item / use_duration，
 * 那条线是纯资源包，没有 Java。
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
        // 牛奶桶没有 FOOD 组件，但喝的时候也要动画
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
