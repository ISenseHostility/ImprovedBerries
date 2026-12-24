package isensehostility.improved_berries.fabric;

import isensehostility.improved_berries.ImprovedBerries;
import isensehostility.improved_berries.item.ModItems;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;

public class FabricImprovedBerries implements ModInitializer {

    @Override
    public void onInitialize() {
        ModItems.register((key, item) -> Registry.register(BuiltInRegistries.ITEM, key, item));
        ModItems.makePiesCompostable();
        CreativeModeTabEvents.modifyOutputEvent(ImprovedBerries.FOOD_AND_DRINKS)
                .register(output -> ModItems.addToFoodAndDrinks((anchor, item) -> output.insertAfter(anchor, item)));
    }
}
