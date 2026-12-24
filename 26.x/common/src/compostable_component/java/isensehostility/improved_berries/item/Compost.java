package isensehostility.improved_berries.item;

import net.minecraft.world.item.Item;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;

/**
 * Compost chances on Minecraft 26.3 and later, where they are an item property. Before 26.3 they lived in a table on
 * the composter (see src/composter_map). The versions/&lt;mc&gt;.properties file picks one of the two.
 */
final class Compost {

    /** Gives the item a 100% chance to add a layer, like Pumpkin Pie. */
    static Item.Properties alwaysAddsLayer(Item.Properties properties) {
        return properties.compostable(ContextIntProviders.COMPOSTABLE_ALWAYS_ADD_ONE);
    }

    /** Nothing to register: {@link #alwaysAddsLayer} already set the chance when the item was created. */
    static void register(Item item) {
    }

    private Compost() {
    }
}
