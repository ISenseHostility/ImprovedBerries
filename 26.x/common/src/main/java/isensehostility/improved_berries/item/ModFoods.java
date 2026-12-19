package isensehostility.improved_berries.item;

import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.component.Consumable;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;

import java.util.List;

/**
 * Food values, unchanged from Improved Berries 1.4.0 so existing players keep the same balance.
 * Durations are in ticks (20 ticks = 1 second); amplifier 0 is level I, 1 is level II.
 * Nausea is level I: the game ignores Nausea's level, so a higher one only adds a misleading "II" to its name.
 * <p>
 * Since Minecraft 1.21.2, hunger and saturation are {@link FoodProperties}, while the effects, eating
 * animation and sound belong to a {@link Consumable}.
 */
public final class ModFoods {

    public static final FoodProperties SWEET_BERRY_PIE = new FoodProperties.Builder()
            .nutrition(6)
            .saturationModifier(1.06F)
            .build();
    public static final Consumable SWEET_BERRY_PIE_CONSUMABLE = Consumables.DEFAULT_FOOD;

    public static final FoodProperties GLOW_BERRY_PIE = new FoodProperties.Builder()
            .nutrition(7)
            .saturationModifier(1.06F)
            .build();
    public static final Consumable GLOW_BERRY_PIE_CONSUMABLE = Consumables.defaultFood()
            .onConsume(new ApplyStatusEffectsConsumeEffect(new MobEffectInstance(MobEffects.GLOWING, 600, 0)))
            .build();

    public static final FoodProperties SWEET_BERRY_WINE = new FoodProperties.Builder()
            .nutrition(3)
            .saturationModifier(0.33F)
            .build();
    public static final Consumable SWEET_BERRY_WINE_CONSUMABLE = Consumables.defaultDrink()
            .onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                    new MobEffectInstance(MobEffects.NAUSEA, 200, 0),
                    new MobEffectInstance(MobEffects.ABSORPTION, 600, 1))))
            .build();

    public static final FoodProperties GLOW_BERRY_WINE = new FoodProperties.Builder()
            .nutrition(3)
            .saturationModifier(0.33F)
            .alwaysEdible()
            .build();
    public static final Consumable GLOW_BERRY_WINE_CONSUMABLE = Consumables.defaultDrink()
            .onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                    new MobEffectInstance(MobEffects.NAUSEA, 200, 0),
                    new MobEffectInstance(MobEffects.GLOWING, 800, 0))))
            .build();

    private ModFoods() {
    }
}
