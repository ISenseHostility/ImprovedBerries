package isensehostility.improved_berries.item;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.ComposterBlock;

import java.util.function.BiConsumer;

import static isensehostility.improved_berries.ImprovedBerries.id;

/**
 * Registers the eight berry items. The registry names are the same as in earlier versions,
 * so existing worlds keep their items after updating.
 */
public final class ModItems {

    public static final ResourceLocation SWEET_BERRY_PIE = id("sweet_berry_pie");
    public static final ResourceLocation GLOW_BERRY_PIE = id("glow_berry_pie");
    public static final ResourceLocation MIXED_BERRY_PIE = id("mixed_berry_pie");
    public static final ResourceLocation SWEET_BERRY_WINE = id("sweet_berry_wine");
    public static final ResourceLocation GLOW_BERRY_WINE = id("glow_berry_wine");
    public static final ResourceLocation SWEET_BERRY_JUICE = id("sweet_berry_juice");
    public static final ResourceLocation GLOW_BERRY_JUICE = id("glow_berry_juice");
    public static final ResourceLocation SWEET_BERRY_SORBET = id("sweet_berry_sorbet");

    /**
     * Creates the items and hands each one to {@code registry}, which registers it with the loader's own API.
     * Forge and NeoForge call this while they register items, Fabric when the mod starts.
     */
    public static void register(BiConsumer<ResourceLocation, Item> registry) {
        registry.accept(SWEET_BERRY_PIE, new BerryItem(new Item.Properties().food(ModFoods.SWEET_BERRY_PIE)));
        registry.accept(GLOW_BERRY_PIE, new BerryItem(new Item.Properties().food(ModFoods.GLOW_BERRY_PIE)));
        registry.accept(MIXED_BERRY_PIE, new BerryItem(new Item.Properties().food(ModFoods.MIXED_BERRY_PIE)));
        registry.accept(SWEET_BERRY_WINE, new DrinkItem(servedIn(Items.GLASS_BOTTLE).food(ModFoods.SWEET_BERRY_WINE)));
        registry.accept(GLOW_BERRY_WINE, new DrinkItem(servedIn(Items.GLASS_BOTTLE).food(ModFoods.GLOW_BERRY_WINE)));
        registry.accept(SWEET_BERRY_JUICE, new DrinkItem(servedIn(Items.GLASS_BOTTLE).food(ModFoods.SWEET_BERRY_JUICE)));
        registry.accept(GLOW_BERRY_JUICE, new DrinkItem(servedIn(Items.GLASS_BOTTLE).food(ModFoods.GLOW_BERRY_JUICE)));
        registry.accept(SWEET_BERRY_SORBET, new ServedItem(servedIn(Items.BOWL).food(ModFoods.SWEET_BERRY_SORBET), Items.BOWL));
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
     * Lets the pies fill a composter by one layer every time, like Pumpkin Pie and Cake. Fabric calls this once the
     * items are registered, Forge during common setup. NeoForge reads the chance from its compostables data map
     * instead, so it doesn't call this.
     */
    @SuppressWarnings("deprecation") // NeoForge deprecates the table for that data map.
    public static void makePiesCompostable() {
        ComposterBlock.COMPOSTABLES.put(BuiltInRegistries.ITEM.getOptional(SWEET_BERRY_PIE).orElseThrow(), 1.0F);
        ComposterBlock.COMPOSTABLES.put(BuiltInRegistries.ITEM.getOptional(GLOW_BERRY_PIE).orElseThrow(), 1.0F);
        ComposterBlock.COMPOSTABLES.put(BuiltInRegistries.ITEM.getOptional(MIXED_BERRY_PIE).orElseThrow(), 1.0F);
    }

    private static void insertAfter(BiConsumer<Item, Item> insertAfter, Item anchor, ResourceLocation... ids) {
        Item previous = anchor;
        for (ResourceLocation id : ids) {
            Item item = BuiltInRegistries.ITEM.getOptional(id).orElseThrow();
            insertAfter.accept(previous, item);
            previous = item;
        }
    }

    /** For food and drinks that hand back their container. {@link ServedItem} does that when they're used up. */
    private static Item.Properties servedIn(Item container) {
        return new Item.Properties()
                .stacksTo(16)
                .craftRemainder(container);
    }

    private ModItems() {
    }
}
