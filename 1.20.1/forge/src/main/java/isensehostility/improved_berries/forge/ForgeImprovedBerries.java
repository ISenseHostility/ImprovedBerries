package isensehostility.improved_berries.forge;

import isensehostility.improved_berries.ImprovedBerries;
import isensehostility.improved_berries.item.ModItems;
import isensehostility.improved_berries.loot.ModLoot;
import isensehostility.improved_berries.trade.ModTrades;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.LootTableLoadEvent;
import net.minecraftforge.event.village.WandererTradesEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.RegisterEvent;

@Mod(ImprovedBerries.MOD_ID)
public class ForgeImprovedBerries {

    // Late Forge 47 releases deprecate FMLJavaModLoadingContext.get() in favour of a constructor parameter, but
    // early Forge 47 releases and NeoForge 1.20.1 only have get(), so this file keeps using it.
    @SuppressWarnings({"deprecation", "removal"})
    public ForgeImprovedBerries() {
        IEventBus modEventBus = FMLJavaModLoadingContext.get().getModEventBus();
        modEventBus.addListener(EventPriority.NORMAL, false, RegisterEvent.class, event ->
                event.register(Registries.ITEM, helper -> ModItems.register(helper::register)));
        // The composter's table isn't thread-safe and setup runs in parallel, so this waits for the main thread.
        modEventBus.addListener(EventPriority.NORMAL, false, FMLCommonSetupEvent.class, event ->
                event.enqueueWork(ModItems::makePiesCompostable));
        // If the vanilla item isn't in the tab, putAfter adds the item at the end instead.
        modEventBus.addListener(EventPriority.NORMAL, false, BuildCreativeModeTabContentsEvent.class, event -> {
            if (event.getTabKey().equals(ImprovedBerries.FOOD_AND_DRINKS)) {
                ModItems.addToFoodAndDrinks((anchor, item) -> event.getEntries().putAfter(
                        new ItemStack(anchor), new ItemStack(item), CreativeModeTab.TabVisibility.PARENT_AND_SEARCH_TABS));
            }
        });
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, LootTableLoadEvent.class, event ->
                ModLoot.addPools(event.getName(), pool -> event.getTable().addPool(pool.build())));
        MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, WandererTradesEvent.class, event ->
                ModTrades.addWanderingTraderTrades(event.getGenericTrades()::add));
        ThirstWasTaken.register();
    }
}
