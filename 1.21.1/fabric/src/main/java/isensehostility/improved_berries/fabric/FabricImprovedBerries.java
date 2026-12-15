package isensehostility.improved_berries.fabric;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.api.Balm;
import net.blay09.mods.balm.api.EmptyLoadContext;
import net.fabricmc.api.ModInitializer;

public class FabricImprovedBerries implements ModInitializer {

    @Override
    @SuppressWarnings("deprecation") // Present in every Balm 21.0.x release; the newer overloads are not.
    public void onInitialize() {
        Balm.initialize(ImprovedBerries.MOD_ID, EmptyLoadContext.INSTANCE, ImprovedBerries::initialize);
    }
}
