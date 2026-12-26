package isensehostility.improved_berries.loot;

import isensehostility.improved_berries.item.ModItems;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.storage.loot.BuiltInLootTables;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.EmptyLootItem;
import net.minecraft.world.level.storage.loot.entries.LootItem;

import java.util.function.Consumer;

/**
 * Puts berry food in the chests of taiga village houses, which already hold sweet berries and now and then a Pumpkin
 * Pie. Each loader calls {@link #addPools} for every loot table it loads.
 */
public final class ModLoot {

    /** Hands {@code addPool} the pool to add to {@code table}, if that table gets one. */
    public static void addPools(ResourceLocation table, Consumer<LootPool.Builder> addPool) {
        if (table.equals(BuiltInLootTables.VILLAGE_TAIGA_HOUSE)) {
            addPool.accept(taigaHouse());
        }
    }

    /**
     * One extra roll per chest: nothing half the time, otherwise a Sweet Berry Pie (3 in 12), a Sweet Berry Juice
     * (2 in 12) or a Sweet Berry Wine (1 in 12). A pool rolls once unless told otherwise.
     */
    private static LootPool.Builder taigaHouse() {
        return LootPool.lootPool()
                .add(LootItem.lootTableItem(item(ModItems.SWEET_BERRY_PIE)).setWeight(3))
                .add(LootItem.lootTableItem(item(ModItems.SWEET_BERRY_JUICE)).setWeight(2))
                .add(LootItem.lootTableItem(item(ModItems.SWEET_BERRY_WINE)).setWeight(1))
                .add(EmptyLootItem.emptyItem().setWeight(6));
    }

    @SuppressWarnings("deprecation") // Forge deprecates BuiltInRegistries for its own registries, which wrap it.
    private static Item item(ResourceLocation id) {
        return BuiltInRegistries.ITEM.getOptional(id).orElseThrow();
    }

    private ModLoot() {
    }
}
