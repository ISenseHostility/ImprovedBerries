package isensehostility.improved_berries;

import isensehostility.improved_berries.item.ModItems;
import net.blay09.mods.balm.api.Balm;
import net.minecraft.resources.ResourceLocation;

/**
 * Loader-independent entry point. Each loader calls {@link #initialize()} through Balm.
 */
public class ImprovedBerries {

    public static final String MOD_ID = "improved_berries";

    public static void initialize() {
        ModItems.initialize(Balm.getItems());
    }

    @SuppressWarnings("removal") // Forge flags this constructor, but vanilla 1.20.1 has no other way to build one.
    public static ResourceLocation id(String path) {
        return new ResourceLocation(MOD_ID, path);
    }
}
