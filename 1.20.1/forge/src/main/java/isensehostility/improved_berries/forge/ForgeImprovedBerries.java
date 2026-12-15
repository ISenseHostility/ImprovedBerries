package isensehostility.improved_berries.forge;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.api.Balm;
import net.minecraftforge.fml.common.Mod;

@Mod(ImprovedBerries.MOD_ID)
public class ForgeImprovedBerries {

    @SuppressWarnings("deprecation") // Present in every Balm 7.x release; the newer overloads are not.
    public ForgeImprovedBerries() {
        // Balm picks up the mod event bus itself, which also keeps this compatible with NeoForge 1.20.1.
        Balm.initialize(ImprovedBerries.MOD_ID, ImprovedBerries::initialize);
    }
}
