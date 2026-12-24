package isensehostility.improved_berries.fabric;

import isensehostility.improved_berries.ImprovedBerries;
import isensehostility.improved_berries.item.ModItems;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;

public class FabricImprovedBerries implements ModInitializer {

    @Override
    public void onInitialize() {
        ModItems.register((id, item) -> Registry.register(BuiltInRegistries.ITEM, id, item));
        ModItems.makePiesCompostable();
        ItemGroupEvents.modifyEntriesEvent(ImprovedBerries.FOOD_AND_DRINKS)
                .register(entries -> ModItems.addToFoodAndDrinks((anchor, item) -> entries.addAfter(anchor, item)));
    }
}
