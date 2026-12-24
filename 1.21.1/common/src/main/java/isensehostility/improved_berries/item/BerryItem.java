package isensehostility.improved_berries.item;

import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffectUtil;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

/**
 * A berry food or drink that lists the effects it gives in its tooltip, the way potions do. The game doesn't show
 * food effects, so without this the wine's nausea catches players by surprise. The lines come from the item's own
 * food properties and use the game's effect names, so they need no translations of their own.
 */
public class BerryItem extends Item {

    public BerryItem(Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        FoodProperties food = stack.get(DataComponents.FOOD);
        if (food == null) {
            return;
        }
        for (FoodProperties.PossibleEffect effect : food.effects()) {
            tooltip.add(describe(effect.effect(), context.tickRate()));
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
