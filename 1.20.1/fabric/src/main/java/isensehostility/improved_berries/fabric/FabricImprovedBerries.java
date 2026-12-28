package isensehostility.improved_berries.fabric;

import isensehostility.improved_berries.ImprovedBerries;
import isensehostility.improved_berries.item.ModItems;
import isensehostility.improved_berries.loot.ModLoot;
import isensehostility.improved_berries.trade.ModTrades;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.loot.v2.LootTableEvents;
import net.fabricmc.fabric.api.object.builder.v1.trade.TradeOfferHelper;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;

public class FabricImprovedBerries implements ModInitializer {

    @Override
    public void onInitialize() {
        ModItems.register((id, item) -> Registry.register(BuiltInRegistries.ITEM, id, item));
        ModItems.makePiesCompostable();
        LootTableEvents.MODIFY.register((resourceManager, lootManager, id, table, source) ->
                ModLoot.addPools(id, table::withPool));
        // 1 is the list of common trades, 2 the list of rare ones.
        TradeOfferHelper.registerWanderingTraderOffers(1, trades -> ModTrades.addWanderingTraderTrades(trades::add));
        ItemGroupEvents.modifyEntriesEvent(ImprovedBerries.FOOD_AND_DRINKS)
                .register(entries -> ModItems.addToFoodAndDrinks((anchor, item) -> entries.addAfter(anchor, item)));
    }
}
