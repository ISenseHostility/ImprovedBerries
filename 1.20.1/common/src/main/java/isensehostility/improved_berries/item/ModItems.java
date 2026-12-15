package isensehostility.improved_berries.item;

import net.blay09.mods.balm.api.DeferredObject;
import net.blay09.mods.balm.api.item.BalmItems;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

import static isensehostility.improved_berries.ImprovedBerries.id;

/**
 * Registers the four berry items. The registry names are the same as in earlier versions,
 * so existing worlds keep their items after updating.
 */
public final class ModItems {

    /** Vanilla's "Food & Drinks" creative tab. */
    @SuppressWarnings("removal") // See ImprovedBerries#id.
    private static final ResourceLocation FOOD_AND_DRINKS = new ResourceLocation("minecraft", "food_and_drinks");

    public static DeferredObject<Item> sweetBerryPie;
    public static DeferredObject<Item> sweetBerryWine;
    public static DeferredObject<Item> glowBerryPie;
    public static DeferredObject<Item> glowBerryWine;

    @SuppressWarnings("deprecation") // The Supplier overload exists in every Balm 7.x release.
    public static void initialize(BalmItems items) {
        sweetBerryPie = items.registerItem(
                () -> new Item(new Item.Properties().food(ModFoods.SWEET_BERRY_PIE)),
                id("sweet_berry_pie"), FOOD_AND_DRINKS);
        glowBerryPie = items.registerItem(
                () -> new Item(new Item.Properties().food(ModFoods.GLOW_BERRY_PIE)),
                id("glow_berry_pie"), FOOD_AND_DRINKS);
        sweetBerryWine = items.registerItem(
                () -> new WineItem(wineProperties().food(ModFoods.SWEET_BERRY_WINE)),
                id("sweet_berry_wine"), FOOD_AND_DRINKS);
        glowBerryWine = items.registerItem(
                () -> new WineItem(wineProperties().food(ModFoods.GLOW_BERRY_WINE)),
                id("glow_berry_wine"), FOOD_AND_DRINKS);
    }

    private static Item.Properties wineProperties() {
        return new Item.Properties()
                .stacksTo(16)
                .craftRemainder(Items.GLASS_BOTTLE);
    }

    private ModItems() {
    }
}
