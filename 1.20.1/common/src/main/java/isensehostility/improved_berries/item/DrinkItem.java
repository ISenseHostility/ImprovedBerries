package isensehostility.improved_berries.item;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.UseAnim;

/**
 * A bottled drink (the wines and the juices) that gives back its glass bottle, the same way a honey bottle does.
 */
public class DrinkItem extends ServedItem {

    public DrinkItem(Properties properties) {
        super(properties, Items.GLASS_BOTTLE);
    }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return UseAnim.DRINK;
    }

    @Override
    public SoundEvent getEatingSound() {
        // Played when the drink is finished; without this it would be the chewing sound.
        return SoundEvents.GENERIC_DRINK;
    }
}
