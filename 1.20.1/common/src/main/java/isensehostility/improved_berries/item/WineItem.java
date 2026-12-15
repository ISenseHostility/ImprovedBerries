package isensehostility.improved_berries.item;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;

/**
 * A bottled drink that gives back its glass bottle, the same way a honey bottle does.
 */
public class WineItem extends Item {

    public WineItem(Properties properties) {
        super(properties);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        // Applies hunger, saturation and effects, then shrinks the stack (except in creative).
        ItemStack remaining = super.finishUsingItem(stack, level, entity);

        if (entity instanceof Player player && player.getAbilities().instabuild) {
            return remaining;
        }

        // Last bottle drunk: the empty bottle takes its place in the hand.
        if (remaining.isEmpty()) {
            return new ItemStack(Items.GLASS_BOTTLE);
        }

        // More wine left: put the bottle in the inventory, or drop it if there is no room.
        if (entity instanceof Player player) {
            ItemStack bottle = new ItemStack(Items.GLASS_BOTTLE);
            if (!player.getInventory().add(bottle)) {
                player.drop(bottle, false);
            }
        }
        return remaining;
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
