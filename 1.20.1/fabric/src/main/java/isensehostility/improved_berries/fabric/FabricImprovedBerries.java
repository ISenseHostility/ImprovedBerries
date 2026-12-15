package isensehostility.improved_berries.fabric;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.api.Balm;
import net.fabricmc.api.ModInitializer;

public class FabricImprovedBerries implements ModInitializer {

    @Override
    @SuppressWarnings("deprecation") // Present in every Balm 7.x release; the newer overloads are not.
    public void onInitialize() {
        Balm.initialize(ImprovedBerries.MOD_ID, ImprovedBerries::initialize);
    }
}
