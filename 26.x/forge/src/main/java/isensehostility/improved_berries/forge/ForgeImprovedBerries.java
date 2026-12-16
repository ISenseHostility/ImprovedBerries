package isensehostility.improved_berries.forge;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.Balm;
import net.blay09.mods.balm.forge.platform.runtime.ForgeLoadContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(ImprovedBerries.MOD_ID)
public class ForgeImprovedBerries {

    public ForgeImprovedBerries(FMLJavaModLoadingContext context) {
        Balm.initializeMod(ImprovedBerries.MOD_ID, new ForgeLoadContext(context.getModBusGroup()), new ImprovedBerries());
        ImprovedBerries.addToCreativeTabWithBalm();
    }
}
