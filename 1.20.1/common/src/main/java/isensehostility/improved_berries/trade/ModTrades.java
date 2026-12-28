package isensehostility.improved_berries.trade;

import isensehostility.improved_berries.item.ModItems;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.npc.VillagerTrades;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.MerchantOffer;

import java.util.function.Consumer;

/**
 * Lets wandering traders sell the wines. From Minecraft 26.1 on, trades are data pack files instead, so the 26.x build
 * has them in data/improved_berries/villager_trade.
 */
public final class ModTrades {

    /** Adds the wines to the trader's list of common trades. Each trader offers five trades from that list. */
    public static void addWanderingTraderTrades(Consumer<VillagerTrades.ItemListing> trades) {
        trades.accept(sell(ModItems.SWEET_BERRY_WINE));
        trades.accept(sell(ModItems.GLOW_BERRY_WINE));
    }

    /** One bottle for two emeralds, up to four times per trader. */
    @SuppressWarnings("deprecation") // Forge deprecates BuiltInRegistries for its own registries, which wrap it.
    private static VillagerTrades.ItemListing sell(ResourceLocation id) {
        Item item = BuiltInRegistries.ITEM.getOptional(id).orElseThrow();
        return (trader, random) -> new MerchantOffer(new ItemStack(Items.EMERALD, 2), new ItemStack(item), 4, 1, 0.05F);
    }

    private ModTrades() {
    }
}
