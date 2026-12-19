package isensehostility.improved_berries.item;

import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.food.FoodProperties;

/**
 * Food values, unchanged from Improved Berries 1.4.0 so existing players keep the same balance.
 * Durations are in ticks (20 ticks = 1 second); amplifier 0 is level I, 1 is level II.
 * Nausea is level I: the game ignores Nausea's level, so a higher one only adds a misleading "II" to its name.
 */
public final class ModFoods {

    public static final FoodProperties SWEET_BERRY_PIE = new FoodProperties.Builder()
            .nutrition(6)
            .saturationModifier(1.06F)
            .build();

    public static final FoodProperties GLOW_BERRY_PIE = new FoodProperties.Builder()
            .nutrition(7)
            .saturationModifier(1.06F)
            .effect(new MobEffectInstance(MobEffects.GLOWING, 600, 0), 1.0F)
            .build();

    public static final FoodProperties SWEET_BERRY_WINE = new FoodProperties.Builder()
            .nutrition(3)
            .saturationModifier(0.33F)
            .effect(new MobEffectInstance(MobEffects.CONFUSION, 200, 0), 1.0F)
            .effect(new MobEffectInstance(MobEffects.ABSORPTION, 600, 1), 1.0F)
            .build();

    public static final FoodProperties GLOW_BERRY_WINE = new FoodProperties.Builder()
            .nutrition(3)
            .saturationModifier(0.33F)
            .alwaysEdible()
            .effect(new MobEffectInstance(MobEffects.CONFUSION, 200, 0), 1.0F)
            .effect(new MobEffectInstance(MobEffects.GLOWING, 800, 0), 1.0F)
            .build();

    private ModFoods() {
    }
}
