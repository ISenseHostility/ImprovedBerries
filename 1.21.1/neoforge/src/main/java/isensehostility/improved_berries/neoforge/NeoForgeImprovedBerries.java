package isensehostility.improved_berries.neoforge;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.api.Balm;
import net.blay09.mods.balm.neoforge.NeoForgeLoadContext;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;

@Mod(ImprovedBerries.MOD_ID)
public class NeoForgeImprovedBerries {

    @SuppressWarnings("deprecation") // Present in every Balm 21.0.x release; the newer overloads are not.
    public NeoForgeImprovedBerries(IEventBus modEventBus) {
        Balm.initialize(ImprovedBerries.MOD_ID, new NeoForgeLoadContext(modEventBus), ImprovedBerries::initialize);
    }
}
