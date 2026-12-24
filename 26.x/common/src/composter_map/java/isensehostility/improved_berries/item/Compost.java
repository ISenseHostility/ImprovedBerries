package isensehostility.improved_berries.item;

import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.ComposterBlock;

/**
 * Compost chances on Minecraft 26.1 and 26.2, which keep them in a table on the composter. From 26.3 on they are an
 * item property instead (see src/compostable_component). The versions/&lt;mc&gt;.properties file picks one of the two.
 */
final class Compost {

    /** Nothing to set on the item here: {@link #register} puts the chance in the composter's table. */
    static Item.Properties alwaysAddsLayer(Item.Properties properties) {
        return properties;
    }

    /** Gives the item a 100% chance to add a layer, like Pumpkin Pie. */
    static void register(Item item) {
        ComposterBlock.COMPOSTABLES.put(item, 1.0F);
    }

    private Compost() {
    }
}
