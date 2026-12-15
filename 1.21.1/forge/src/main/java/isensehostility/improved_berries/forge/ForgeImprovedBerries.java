package isensehostility.improved_berries.forge;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.api.Balm;
import net.blay09.mods.balm.forge.ForgeLoadContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(ImprovedBerries.MOD_ID)
public class ForgeImprovedBerries {

    @SuppressWarnings("deprecation") // Present in every Balm 21.0.x release; the newer overloads are not.
    public ForgeImprovedBerries(FMLJavaModLoadingContext context) {
        Balm.initialize(ImprovedBerries.MOD_ID, new ForgeLoadContext(context.getModEventBus()), ImprovedBerries::initialize);
    }
}
