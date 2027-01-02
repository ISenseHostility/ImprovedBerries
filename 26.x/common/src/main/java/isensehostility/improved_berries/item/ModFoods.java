package isensehostility.improved_berries.item;

import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.component.Consumable;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;

import java.util.List;

/**
 * Food values. Durations are in ticks (20 ticks = 1 second); amplifier 0 is level I, 1 is level II.
 * Nausea is level I: the game ignores Nausea's level, so a higher one only adds a misleading "II" to its name.
 * <p>
 * The game gives hunger &times; modifier &times; 2 saturation. The pies use 0.6, the modifier of bread, baked potatoes
 * and stews: they cost one berry, an egg and sugar, like Pumpkin Pie (8 hunger, 4.8 saturation). Up to 1.8.0 they
 * used 1.06, the 1.4.0 value, which gave as much saturation as steak.
 * <p>
 * Since Minecraft 1.21.2, hunger and saturation are {@link FoodProperties}, while the effects, eating
 * animation and sound belong to a {@link Consumable}.
 */
public final class ModFoods {

    public static final FoodProperties SWEET_BERRY_PIE = new FoodProperties.Builder()
            .nutrition(6)
            .saturationModifier(0.6F)
            .build();
    public static final Consumable SWEET_BERRY_PIE_CONSUMABLE = Consumables.DEFAULT_FOOD;

    /** Night Vision lasts a minute, so most of it is spent before the effect starts flickering in its last 10 seconds. */
    public static final FoodProperties GLOW_BERRY_PIE = new FoodProperties.Builder()
            .nutrition(7)
            .saturationModifier(0.6F)
            .build();
    public static final Consumable GLOW_BERRY_PIE_CONSUMABLE = Consumables.defaultFood()
            .onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                    new MobEffectInstance(MobEffects.GLOWING, 600, 0),
                    new MobEffectInstance(MobEffects.NIGHT_VISION, 1200, 0))))
            .build();

    /**
     * The most filling pie, as filling as Pumpkin Pie and with twice its saturation, because it takes both kinds of
     * berry. It has no effects, so the Glow Berry Pie stays the pie with Night Vision.
     */
    public static final FoodProperties MIXED_BERRY_PIE = new FoodProperties.Builder()
            .nutrition(8)
            .saturationModifier(0.6F)
            .build();
    public static final Consumable MIXED_BERRY_PIE_CONSUMABLE = Consumables.DEFAULT_FOOD;

    /**
     * Drinkable when full, so it can be had right before a fight. Absorption I for a minute: half the extra hearts of
     * the old Absorption II, for twice as long, and still less than a golden apple (Absorption I for 2 minutes).
     */
    public static final FoodProperties SWEET_BERRY_WINE = new FoodProperties.Builder()
            .nutrition(3)
            .saturationModifier(0.33F)
            .alwaysEdible()
            .build();
    public static final Consumable SWEET_BERRY_WINE_CONSUMABLE = Consumables.defaultDrink()
            .onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                    new MobEffectInstance(MobEffects.NAUSEA, 200, 0),
                    new MobEffectInstance(MobEffects.ABSORPTION, 1200, 0))))
            .build();

    /** Drinkable when full. Night Vision lasts longer than the pie's. */
    public static final FoodProperties GLOW_BERRY_WINE = new FoodProperties.Builder()
            .nutrition(3)
            .saturationModifier(0.33F)
            .alwaysEdible()
            .build();
    public static final Consumable GLOW_BERRY_WINE_CONSUMABLE = Consumables.defaultDrink()
            .onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                    new MobEffectInstance(MobEffects.NAUSEA, 200, 0),
                    new MobEffectInstance(MobEffects.GLOWING, 800, 0),
                    new MobEffectInstance(MobEffects.NIGHT_VISION, 1800, 0))))
            .build();

    /**
     * Alcohol-free: no nausea. Better than eating its two berries (4 hunger, 0.8 saturation), plus a short
     * Regeneration that heals about one heart. Only when hungry, so it can't be drunk for healing again and again.
     */
    public static final FoodProperties SWEET_BERRY_JUICE = new FoodProperties.Builder()
            .nutrition(4)
            .saturationModifier(0.3F)
            .build();
    public static final Consumable SWEET_BERRY_JUICE_CONSUMABLE = Consumables.defaultDrink()
            .onConsume(new ApplyStatusEffectsConsumeEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 0)))
            .build();

    /**
     * The same hunger as the Sweet Berry Juice. Its Night Vision is the shortest of the three glow berry items, but it
     * is the only one without Glowing, so it doesn't give you away to others. Only when hungry, unlike the wine.
     */
    public static final FoodProperties GLOW_BERRY_JUICE = new FoodProperties.Builder()
            .nutrition(4)
            .saturationModifier(0.3F)
            .build();
    public static final Consumable GLOW_BERRY_JUICE_CONSUMABLE = Consumables.defaultDrink()
            .onConsume(new ApplyStatusEffectsConsumeEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 900, 0)))
            .build();

    /**
     * As filling as the juices. Fire Resistance is short, so it gets you out of a fire but doesn't replace the potion
     * (3 minutes). Only when hungry, so a stack of it can't be eaten to stay fireproof.
     */
    public static final FoodProperties SWEET_BERRY_SORBET = new FoodProperties.Builder()
            .nutrition(4)
            .saturationModifier(0.3F)
            .build();
    public static final Consumable SWEET_BERRY_SORBET_CONSUMABLE = Consumables.defaultFood()
            .onConsume(new ApplyStatusEffectsConsumeEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 300, 0)))
            .build();

    private ModFoods() {
    }
}
