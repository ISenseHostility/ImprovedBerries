package isensehostility.improved_berries.neoforge;

import isensehostility.improved_berries.ImprovedBerries;
import isensehostility.improved_berries.item.ModItems;
import isensehostility.improved_berries.loot.ModLoot;
import isensehostility.improved_berries.trade.ModTrades;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.LootTableLoadEvent;
import net.neoforged.neoforge.event.village.WandererTradesEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

@Mod(ImprovedBerries.MOD_ID)
public class NeoForgeImprovedBerries {

    public NeoForgeImprovedBerries(IEventBus modEventBus) {
        modEventBus.addListener(RegisterEvent.class, event ->
                event.register(Registries.ITEM, helper -> ModItems.register(helper::register)));
        modEventBus.addListener(BuildCreativeModeTabContentsEvent.class, event -> {
            if (event.getTabKey().equals(ImprovedBerries.FOOD_AND_DRINKS)) {
                ModItems.addToFoodAndDrinks((anchor, item) -> insertAfter(event, anchor, item));
            }
        });
        NeoForge.EVENT_BUS.addListener(LootTableLoadEvent.class, event ->
                ModLoot.addPools(event.getName(), pool -> event.getTable().addPool(pool.build())));
        NeoForge.EVENT_BUS.addListener(WandererTradesEvent.class, event ->
                ModTrades.addWanderingTraderTrades(event.getGenericTrades()::add));
        ThirstWasTaken.register();
    }

    /** NeoForge refuses to insert after an item the tab doesn't list, so such an item goes at the end of the tab. */
    private static void insertAfter(BuildCreativeModeTabContentsEvent event, Item anchor, Item item) {
        ItemStack anchorStack = new ItemStack(anchor);
        if (event.getParentEntries().contains(anchorStack) && event.getSearchEntries().contains(anchorStack)) {
            event.insertAfter(anchorStack, new ItemStack(item), CreativeModeTab.TabVisibility.PARENT_AND_SEARCH_TABS);
        } else {
            event.accept(item);
        }
    }
}
