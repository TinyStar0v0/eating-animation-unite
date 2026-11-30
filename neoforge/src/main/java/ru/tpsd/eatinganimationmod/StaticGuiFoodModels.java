package ru.tpsd.eatinganimationmod;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.BakedModelWrapper;
import org.jetbrains.annotations.Nullable;

/** Opt-in legacy appearance, implemented through NeoForge's model extension rather than a GUI injection. */
@EventBusSubscriber(modid = EatingAnimation.MODID, value = Dist.CLIENT)
public final class StaticGuiFoodModels {
    private StaticGuiFoodModels() {}

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onBake(ModelEvent.ModifyBakingResult event) {
        if (EatingAnimation.guiFoodAnimation()) return;
        event.getModels().replaceAll((id, base) ->
                ModelResourceLocation.INVENTORY_VARIANT.equals(id.getVariant()) && base.getOverrides() != ItemOverrides.EMPTY
                        ? new WithLegacyGuiOverrides(base) : base);
    }

    private static final class WithLegacyGuiOverrides extends BakedModelWrapper<BakedModel> {
        private final ItemOverrides overrides;

        WithLegacyGuiOverrides(BakedModel base) {
            super(base);
            ItemOverrides delegate = base.getOverrides();
            overrides = new ItemOverrides() {
                @Override
                public BakedModel resolve(BakedModel model, ItemStack stack, @Nullable ClientLevel level,
                                          @Nullable LivingEntity entity, int seed) {
                    BakedModel resolved = delegate.resolve(base, stack, level, entity, seed);
                    if (resolved == null || resolved == base || !stack.has(DataComponents.FOOD)
                            || stack.get(DataComponents.CUSTOM_MODEL_DATA) != null) {
                        return resolved;
                    }
                    return new ContextualFoodModel(resolved, base);
                }
            };
        }

        @Override
        public ItemOverrides getOverrides() {
            return overrides;
        }
    }

    private static final class ContextualFoodModel extends BakedModelWrapper<BakedModel> {
        private final BakedModel base;

        ContextualFoodModel(BakedModel resolved, BakedModel base) {
            super(resolved);
            this.base = base;
        }

        @Override
        public BakedModel applyTransform(ItemDisplayContext context, PoseStack pose, boolean leftHand) {
            BakedModel chosen = context == ItemDisplayContext.GUI ? base : originalModel;
            return chosen.applyTransform(context, pose, leftHand);
        }
    }
}
