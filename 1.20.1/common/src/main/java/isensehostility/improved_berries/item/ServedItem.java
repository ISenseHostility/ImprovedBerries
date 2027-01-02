package isensehostility.improved_berries.item;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * Food or drink that gives back its container (a bowl or a glass bottle), the same way a honey bottle does.
 */
public class ServedItem extends BerryItem {

    private final Item container;

    public ServedItem(Properties properties, Item container) {
        super(properties);
        this.container = container;
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        // Applies hunger, saturation and effects, then shrinks the stack (except in creative).
        ItemStack remaining = super.finishUsingItem(stack, level, entity);

        if (entity instanceof Player player && player.getAbilities().instabuild) {
            return remaining;
        }

        // Last one used: the empty container takes its place in the hand.
        if (remaining.isEmpty()) {
            return new ItemStack(container);
        }

        // Some left: put the container in the inventory, or drop it if there is no room.
        if (entity instanceof Player player) {
            ItemStack empty = new ItemStack(container);
            if (!player.getInventory().add(empty)) {
                player.drop(empty, false);
            }
        }
        return remaining;
    }
}
