package isensehostility.improved_berries;

import isensehostility.improved_berries.item.ModItems;
import net.blay09.mods.balm.api.Balm;
import net.minecraft.resources.ResourceLocation;

/**
 * Loader-independent entry point. Each loader calls {@link #initialize()} through Balm.
 */
public class ImprovedBerries {

    public static final String MOD_ID = "improved_berries";

    @SuppressWarnings("deprecation") // Balm 21 keeps this API for its whole 1.21.1 line.
    public static void initialize() {
        ModItems.initialize(Balm.getItems());
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD_ID, path);
    }
}
