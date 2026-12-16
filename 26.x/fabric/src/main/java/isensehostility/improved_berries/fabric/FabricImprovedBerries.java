package isensehostility.improved_berries.fabric;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.Balm;
import net.blay09.mods.balm.fabric.platform.runtime.FabricLoadContext;
import net.fabricmc.api.ModInitializer;

public class FabricImprovedBerries implements ModInitializer {

    @Override
    public void onInitialize() {
        Balm.initializeMod(ImprovedBerries.MOD_ID, FabricLoadContext.INSTANCE, new ImprovedBerries());
        ImprovedBerries.addToCreativeTabWithBalm();
    }
}
