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
    @SuppressWarnings("removal") // See #id.
    public static final ResourceKey<CreativeModeTab> FOOD_AND_DRINKS =
            ResourceKey.create(Registries.CREATIVE_MODE_TAB, new ResourceLocation("minecraft", "food_and_drinks"));

    @SuppressWarnings("removal") // Forge flags this constructor, but vanilla 1.20.1 has no other way to build one.
    public static ResourceLocation id(String path) {
        return new ResourceLocation(MOD_ID, path);
    }

    private ImprovedBerries() {
    }
}
