package isensehostility.improved_berries.forge;

import isensehostility.improved_berries.ImprovedBerries;
import isensehostility.improved_berries.item.ModItems;
import isensehostility.improved_berries.loot.ModLoot;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.LootTableLoadEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.RegisterEvent;

@Mod(ImprovedBerries.MOD_ID)
public class ForgeImprovedBerries {

    public ForgeImprovedBerries(FMLJavaModLoadingContext context) {
        RegisterEvent.getBus(context.getModBusGroup()).addListener(event ->
                event.register(Registries.ITEM, helper -> ModItems.register(helper::register)));
        // The composter's table isn't thread-safe and setup runs in parallel, so this waits for the main thread.
        FMLCommonSetupEvent.getBus(context.getModBusGroup()).addListener(event ->
                event.enqueueWork(ModItems::makePiesCompostable));
        // If the vanilla item isn't in the tab, putAfter adds the item at the end instead.
        BuildCreativeModeTabContentsEvent.BUS.addListener(event -> {
            if (event.getTabKey().equals(ImprovedBerries.FOOD_AND_DRINKS)) {
                ModItems.addToFoodAndDrinks((anchor, item) -> event.getEntries().putAfter(
                        new ItemStack(anchor), new ItemStack(item), CreativeModeTab.TabVisibility.PARENT_AND_SEARCH_TABS));
            }
        });
        // The parameter type picks the plain listener: this bus also takes ones that return true to cancel the event.
        LootTableLoadEvent.BUS.addListener((LootTableLoadEvent event) ->
                ModLoot.addPools(event.getName(), pool -> event.getTable().addPool(pool.build())));
    }
}
