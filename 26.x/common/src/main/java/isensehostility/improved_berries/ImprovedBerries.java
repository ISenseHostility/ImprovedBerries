package isensehostility.improved_berries;

import isensehostility.improved_berries.item.ModItems;
import net.blay09.mods.balm.core.BalmRegistrar;
import net.blay09.mods.balm.platform.event.callback.CreativeModeTabCallback;
import net.blay09.mods.balm.platform.module.BalmModule;
import net.minecraft.resources.Identifier;

/**
 * Loader-independent entry point. Each loader hands this module to Balm, which calls {@link #registerAdditional}.
 * The loaders then list the items in the creative menu, see {@link #addToCreativeTabWithBalm}.
 */
public class ImprovedBerries implements BalmModule {

    public static final String MOD_ID = "improved_berries";

    /** Vanilla's "Food & Drinks" creative tab. */
    public static final Identifier FOOD_AND_DRINKS = Identifier.withDefaultNamespace("food_and_drinks");

    @Override
    public Identifier getId() {
        return id("common");
    }

    @Override
    public void registerAdditional(BalmRegistrar registrar) {
        ModItems.register(registrar);
    }

    /**
     * Lists the items in the Food &amp; Drinks tab through Balm. Fabric and Forge call this. NeoForge listens on its
     * mod event bus instead, because Balm registers this callback on NeoForge's game event bus, which refuses
     * creative tab events.
     */
    public static void addToCreativeTabWithBalm() {
        CreativeModeTabCallback.BuildContents.forTab(FOOD_AND_DRINKS)
                .register((tab, output) -> ModItems.addToCreativeTab(output));
    }

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MOD_ID, path);
    }
}
