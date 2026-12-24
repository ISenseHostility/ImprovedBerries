package isensehostility.improved_berries.item;

import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffectUtil;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.Consumable;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;
import net.minecraft.world.item.consume_effects.ConsumeEffect;

import java.util.function.Consumer;

/**
 * A berry food or drink that lists the effects it gives in its tooltip, the way potions do. The game doesn't show
 * food effects, so without this the wine's nausea catches players by surprise. The lines come from the item's own
 * consume effects and use the game's effect names, so they need no translations of their own.
 */
public class BerryItem extends Item {

    public BerryItem(Properties properties) {
        super(properties);
    }

    // Mojang marks this deprecated, but the game still calls it for every item tooltip.
    @SuppressWarnings("deprecation")
    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display,
                                Consumer<Component> tooltip, TooltipFlag flag) {
        Consumable consumable = stack.get(DataComponents.CONSUMABLE);
        if (consumable == null || !display.shows(DataComponents.CONSUMABLE)) {
            return;
        }
        for (ConsumeEffect effect : consumable.onConsumeEffects()) {
            if (effect instanceof ApplyStatusEffectsConsumeEffect statusEffects) {
                for (MobEffectInstance instance : statusEffects.effects()) {
                    tooltip.accept(describe(instance, context.tickRate()));
                }
            }
        }
    }

    /** One effect as a potion tooltip shows it, for example "Absorption II (0:30)" in blue. */
    private static Component describe(MobEffectInstance effect, float tickRate) {
        MutableComponent text = Component.translatable(effect.getDescriptionId());
        if (effect.getAmplifier() > 0) {
            text = Component.translatable("potion.withAmplifier", text,
                    Component.translatable("potion.potency." + effect.getAmplifier()));
        }
        if (!effect.endsWithin(20)) {
            text = Component.translatable("potion.withDuration", text,
                    MobEffectUtil.formatDuration(effect, 1.0F, tickRate));
        }
        return text.withStyle(effect.getEffect().value().getCategory().getTooltipFormatting());
    }
}
