package isensehostility.improved_berries.item;

import isensehostility.improved_berries.ImprovedBerries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.Consumable;

import java.util.function.BiConsumer;
import java.util.function.UnaryOperator;

/**
 * Registers the eight berry items. The registry names are the same as in earlier versions,
 * so existing worlds keep their items after updating.
 */
public final class ModItems {

    public static final ResourceKey<Item> SWEET_BERRY_PIE = key("sweet_berry_pie");
    public static final ResourceKey<Item> GLOW_BERRY_PIE = key("glow_berry_pie");
    public static final ResourceKey<Item> MIXED_BERRY_PIE = key("mixed_berry_pie");
    public static final ResourceKey<Item> SWEET_BERRY_WINE = key("sweet_berry_wine");
    public static final ResourceKey<Item> GLOW_BERRY_WINE = key("glow_berry_wine");
    public static final ResourceKey<Item> SWEET_BERRY_JUICE = key("sweet_berry_juice");
    public static final ResourceKey<Item> GLOW_BERRY_JUICE = key("glow_berry_juice");
    public static final ResourceKey<Item> SWEET_BERRY_SORBET = key("sweet_berry_sorbet");

    /**
     * Creates the items and hands each one to {@code registry}, which registers it with the loader's own API.
     * Forge and NeoForge call this while they register items, Fabric when the mod starts.
     */
    public static void register(BiConsumer<ResourceKey<Item>, Item> registry) {
        register(registry, SWEET_BERRY_PIE, properties -> pie(properties, ModFoods.SWEET_BERRY_PIE, ModFoods.SWEET_BERRY_PIE_CONSUMABLE));
        register(registry, GLOW_BERRY_PIE, properties -> pie(properties, ModFoods.GLOW_BERRY_PIE, ModFoods.GLOW_BERRY_PIE_CONSUMABLE));
        register(registry, MIXED_BERRY_PIE, properties -> pie(properties, ModFoods.MIXED_BERRY_PIE, ModFoods.MIXED_BERRY_PIE_CONSUMABLE));
        register(registry, SWEET_BERRY_WINE, properties -> drink(properties, ModFoods.SWEET_BERRY_WINE, ModFoods.SWEET_BERRY_WINE_CONSUMABLE));
        register(registry, GLOW_BERRY_WINE, properties -> drink(properties, ModFoods.GLOW_BERRY_WINE, ModFoods.GLOW_BERRY_WINE_CONSUMABLE));
        register(registry, SWEET_BERRY_JUICE, properties -> drink(properties, ModFoods.SWEET_BERRY_JUICE, ModFoods.SWEET_BERRY_JUICE_CONSUMABLE));
        register(registry, GLOW_BERRY_JUICE, properties -> drink(properties, ModFoods.GLOW_BERRY_JUICE, ModFoods.GLOW_BERRY_JUICE_CONSUMABLE));
        register(registry, SWEET_BERRY_SORBET, properties -> served(properties, ModFoods.SWEET_BERRY_SORBET, ModFoods.SWEET_BERRY_SORBET_CONSUMABLE, Items.BOWL));
    }

    /**
     * Lists the items in the Food &amp; Drinks tab next to their vanilla counterparts: the pies after Pumpkin Pie, the
     * sorbet after Rabbit Stew, and the wines and the juices after Honey Bottle.
     * {@code insertAfter} receives an item already in the tab and the item to put right after it. Each item goes after
     * the one before it, so the pies and the drinks keep their order.
     */
    public static void addToFoodAndDrinks(BiConsumer<Item, Item> insertAfter) {
        insertAfter(insertAfter, Items.PUMPKIN_PIE, SWEET_BERRY_PIE, GLOW_BERRY_PIE, MIXED_BERRY_PIE);
        insertAfter(insertAfter, Items.RABBIT_STEW, SWEET_BERRY_SORBET);
        insertAfter(insertAfter, Items.HONEY_BOTTLE, SWEET_BERRY_WINE, GLOW_BERRY_WINE, SWEET_BERRY_JUICE, GLOW_BERRY_JUICE);
    }

    /**
     * Lets the pies fill a composter by one layer every time, like Pumpkin Pie and Cake. Fabric and Forge call this
     * once the items exist. NeoForge reads the chance from its compostables data map instead. From Minecraft 26.3 on
     * the chance is an item property, set when the items are created, so this does nothing there.
     */
    public static void makePiesCompostable() {
        Compost.register(BuiltInRegistries.ITEM.getValueOrThrow(SWEET_BERRY_PIE));
        Compost.register(BuiltInRegistries.ITEM.getValueOrThrow(GLOW_BERRY_PIE));
        Compost.register(BuiltInRegistries.ITEM.getValueOrThrow(MIXED_BERRY_PIE));
    }

    @SafeVarargs
    private static void insertAfter(BiConsumer<Item, Item> insertAfter, Item anchor, ResourceKey<Item>... keys) {
        Item previous = anchor;
        for (ResourceKey<Item> key : keys) {
            Item item = BuiltInRegistries.ITEM.getValueOrThrow(key);
            insertAfter.accept(previous, item);
            previous = item;
        }
    }

    private static void register(BiConsumer<ResourceKey<Item>, Item> registry, ResourceKey<Item> key, UnaryOperator<Item.Properties> properties) {
        registry.accept(key, new BerryItem(properties.apply(new Item.Properties().setId(key))));
    }

    private static Item.Properties pie(Item.Properties properties, FoodProperties food, Consumable consumable) {
        return Compost.alwaysAddsLayer(properties.food(food, consumable));
    }

    /** A bottled drink, which hands back its glass bottle. */
    private static Item.Properties drink(Item.Properties properties, FoodProperties food, Consumable consumable) {
        return served(properties, food, consumable, Items.GLASS_BOTTLE);
    }

    /**
     * Food or drink that hands back its container, the same way a honey bottle does: the last one leaves it in your
     * hand, others put it in your inventory or drop it at your feet if that's full, and nothing is given back in
     * creative mode. Using the item in a crafting recipe also leaves the container behind.
     */
    private static Item.Properties served(Item.Properties properties, FoodProperties food, Consumable consumable, Item container) {
        return properties
                .food(food, consumable)
                .stacksTo(16)
                .craftRemainder(container)
                .usingConvertsTo(container);
    }

    private static ResourceKey<Item> key(String name) {
        return ResourceKey.create(Registries.ITEM, ImprovedBerries.id(name));
    }

    private ModItems() {
    }
}
