package isensehostility.improved_berries.forge;

import isensehostility.improved_berries.item.ModItems;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.EventPriority;

import java.lang.reflect.Method;

/**
 * Lets the drinks restore thirst with Thirst Was Taken and its successor Thirst Was Reclaimed. Both take thirst values
 * from an event, which this listens to through reflection, so the mod builds and runs without them. Thirst Was Reclaimed also
 * posts it under the old name, for mods made for the original.
 * <p>
 * ThirstWasTaken2 is another mod. It reads data/improved_berries/thirstwastaken2 instead.
 */
final class ThirstWasTaken {

    /** Thirst Was Reclaimed's event first: it is the parent of the one it posts under the old name. */
    private static final String[] EVENTS = {
            "cn.mlus.thirst.foundation.common.event.RegisterThirstValueEvent",
            "dev.ghen.thirst.foundation.common.event.RegisterThirstValueEvent"
    };

    /** Does nothing if neither mod is installed. They post the event once the server has started. */
    static void register() {
        for (String name : EVENTS) {
            try {
                Class<? extends Event> event = Class.forName(name, false, ThirstWasTaken.class.getClassLoader()).asSubclass(Event.class);
                Method addDrink = event.getMethod("addDrink", Item.class, int.class, int.class);
                MinecraftForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, event, values -> addDrinks(addDrink, values));
                return;
            } catch (ClassNotFoundException | NoSuchMethodException e) {
                // Not installed, or a version without this event.
            }
        }
    }

    /**
     * Thirst, then "quenched", that mod's saturation. A wine restores as much as its water bottle, a juice as much as
     * the Melon Juice of Farmer's Delight. Values that players set in that mod's config win over these.
     */
    private static void addDrinks(Method addDrink, Event values) {
        add(addDrink, values, ModItems.SWEET_BERRY_WINE, 6, 8);
        add(addDrink, values, ModItems.GLOW_BERRY_WINE, 6, 8);
        add(addDrink, values, ModItems.SWEET_BERRY_JUICE, 8, 13);
        add(addDrink, values, ModItems.GLOW_BERRY_JUICE, 8, 13);
    }

    @SuppressWarnings("deprecation") // Forge deprecates BuiltInRegistries for its own registries, which wrap it.
    private static void add(Method addDrink, Event values, ResourceLocation id, int thirst, int quenched) {
        try {
            addDrink.invoke(values, BuiltInRegistries.ITEM.getOptional(id).orElseThrow(), thirst, quenched);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("Could not set the thirst value of " + id, e);
        }
    }

    private ThirstWasTaken() {
    }
}
