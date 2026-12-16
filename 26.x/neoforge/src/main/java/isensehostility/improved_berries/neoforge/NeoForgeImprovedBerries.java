package isensehostility.improved_berries.neoforge;

import isensehostility.improved_berries.ImprovedBerries;
import isensehostility.improved_berries.item.ModItems;
import net.blay09.mods.balm.Balm;
import net.blay09.mods.balm.neoforge.platform.runtime.NeoForgeLoadContext;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;

@Mod(ImprovedBerries.MOD_ID)
public class NeoForgeImprovedBerries {

    public NeoForgeImprovedBerries(ModContainer modContainer, IEventBus modEventBus) {
        Balm.initializeMod(ImprovedBerries.MOD_ID, new NeoForgeLoadContext(modContainer, modEventBus), new ImprovedBerries());
        // NeoForge fires the creative tab event on the mod event bus. Balm's creative tab callback listens on the
        // game event bus, which NeoForge refuses with a crash, so listen here instead.
        modEventBus.addListener(BuildCreativeModeTabContentsEvent.class, event -> {
            if (event.getTabKey().identifier().equals(ImprovedBerries.FOOD_AND_DRINKS)) {
                ModItems.addToCreativeTab(event);
            }
        });
    }
}
