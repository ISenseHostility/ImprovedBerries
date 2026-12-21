package isensehostility.improved_berries;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;

/**
 * Shared constants. Each loader registers the items with its own API, see {@link isensehostility.improved_berries.item.ModItems}.
 */
public final class ImprovedBerries {

    public static final String MOD_ID = "improved_berries";

    /** Vanilla's "Food & Drinks" creative tab. */
    public static final ResourceKey<CreativeModeTab> FOOD_AND_DRINKS =
            ResourceKey.create(Registries.CREATIVE_MODE_TAB, ResourceLocation.withDefaultNamespace("food_and_drinks"));

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD_ID, path);
    }

    private ImprovedBerries() {
    }
}
