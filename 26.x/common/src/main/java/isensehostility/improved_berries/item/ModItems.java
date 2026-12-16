package isensehostility.improved_berries.item;

import isensehostility.improved_berries.ImprovedBerries;
import net.blay09.mods.balm.core.BalmRegistrar;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.Consumable;

import java.util.List;
import java.util.function.UnaryOperator;

/**
 * Registers the four berry items. The registry names are the same as in earlier versions,
 * so existing worlds keep their items after updating.
 */
public final class ModItems {

    public static final ResourceKey<Item> SWEET_BERRY_PIE = key("sweet_berry_pie");
    public static final ResourceKey<Item> GLOW_BERRY_PIE = key("glow_berry_pie");
    public static final ResourceKey<Item> SWEET_BERRY_WINE = key("sweet_berry_wine");
    public static final ResourceKey<Item> GLOW_BERRY_WINE = key("glow_berry_wine");

    /** In creative menu order. */
    private static final List<ResourceKey<Item>> ALL = List.of(SWEET_BERRY_PIE, GLOW_BERRY_PIE, SWEET_BERRY_WINE, GLOW_BERRY_WINE);

    /**
     * Registers the items through Balm's general registrar rather than its item registrar. On Forge 26.3 and 26.4,
     * Balm's item registrar looks each item up before Forge has registered it, and the game crashes.
     */
    public static void register(BalmRegistrar registrar) {
        register(registrar, SWEET_BERRY_PIE, properties -> pie(properties, ModFoods.SWEET_BERRY_PIE, ModFoods.SWEET_BERRY_PIE_CONSUMABLE));
        register(registrar, GLOW_BERRY_PIE, properties -> pie(properties, ModFoods.GLOW_BERRY_PIE, ModFoods.GLOW_BERRY_PIE_CONSUMABLE));
        register(registrar, SWEET_BERRY_WINE, properties -> wine(properties, ModFoods.SWEET_BERRY_WINE, ModFoods.SWEET_BERRY_WINE_CONSUMABLE));
        register(registrar, GLOW_BERRY_WINE, properties -> wine(properties, ModFoods.GLOW_BERRY_WINE, ModFoods.GLOW_BERRY_WINE_CONSUMABLE));
    }

    /** Appends the items to the end of the Food & Drinks tab, in the same order as before. */
    public static void addToCreativeTab(CreativeModeTab.Output output) {
        for (ResourceKey<Item> item : ALL) {
            output.accept(BuiltInRegistries.ITEM.getValueOrThrow(item));
        }
    }

    private static void register(BalmRegistrar registrar, ResourceKey<Item> key, UnaryOperator<Item.Properties> properties) {
        // What register() returns differs between Balm versions, so it isn't kept: the items are looked up by key.
        registrar.register(key, id -> new Item(properties.apply(new Item.Properties().setId(key))));
    }

    private static Item.Properties pie(Item.Properties properties, FoodProperties food, Consumable consumable) {
        return properties.food(food, consumable);
    }

    /**
     * A bottled drink that hands back its glass bottle, the same way a honey bottle does: the last bottle
     * stays in your hand, extra bottles go to your inventory or drop at your feet if it's full, and nothing
     * is given back in creative mode. Using a wine in a crafting recipe also leaves the bottle behind.
     */
    private static Item.Properties wine(Item.Properties properties, FoodProperties food, Consumable consumable) {
        return properties
                .food(food, consumable)
                .stacksTo(16)
                .craftRemainder(Items.GLASS_BOTTLE)
                .usingConvertsTo(Items.GLASS_BOTTLE);
    }

    private static ResourceKey<Item> key(String name) {
        return ResourceKey.create(Registries.ITEM, ImprovedBerries.id(name));
    }

    private ModItems() {
    }
}
