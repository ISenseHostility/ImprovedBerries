# Changelog

All notable changes to Improved Berries are listed here. The publish workflow copies the section that matches
`mod_version` into the release notes on CurseForge, so keep the `## [x.y.z]` headings intact.

## [1.16.0] - 2027-01-02

A frozen treat made of snow and sweet berries.

### Added
- **Sweet Berry Sorbet**: a bowl, a snowball, sugar and sweet berries. It fills 4 hunger, as much as the juices, and gives
  Fire Resistance for 15 seconds: enough to get you out of a fire, but no replacement for the potion. You need to be
  hungry to eat it. It stacks to 16 and gives the bowl back.
- Snowy village houses now stock the sorbet: 1 in 4 of their chests holds one, on top of the usual loot. Chests that
  haven't been opened yet get it in existing worlds too.
- The sorbet cools you down with two survival mods. [Tough As Nails](https://www.curseforge.com/minecraft/mc-mods/tough-as-nails)
  treats it like its own Ice Cream, and on 1.20.1 and 1.21.1 also lets you eat it when you're full. With
  [Legendary Survival Overhaul](https://www.curseforge.com/minecraft/mc-mods/legendary-survival-overhaul) (Forge 1.20.1
  and NeoForge 1.21.1), it cools for 1 minute, as much as the ice creams that mod already knows.

### Notes
- The other items are unchanged.
- Both survival mods are optional. Without them, the sorbet works the same but doesn't change your temperature.
- Every Minecraft version gets 1.16.0.

## [1.15.0] - 2027-01-01

Glow berry food in ancient cities, and pies made with other mods' eggs.

### Added
- Ancient cities now stock glow berry food: a third of their chests hold a Glow Berry Pie (1 in 6), a Glow Berry Juice
  (1 in 12) or a Glow Berry Wine (1 in 12), on top of the usual loot. These are the same chances as in mineshafts. Chests
  that haven't been opened yet get it in existing worlds too.
- The three pies can now be made with eggs from other mods, such as the duck eggs of
  [Naturalist](https://www.curseforge.com/minecraft/mc-mods/naturalist). Before, 1.20.1 and 1.21.1 only took the normal
  egg, and 26.x only eggs in the game's own egg tag. Now any egg that its mod adds to `c:eggs`, `forge:eggs` or
  `minecraft:eggs` works, on every Minecraft version.

### Notes
- Food values and effects are unchanged, and the pies still take the normal egg.
- Every Minecraft version gets 1.15.0.

## [1.14.0] - 2026-12-31

The drinks quench your thirst with Thirst Was Taken, and stand upright on Create's belts.

### Added
- With [Thirst Was Taken](https://www.curseforge.com/minecraft/mc-mods/thirst-was-taken) (Forge 1.20.1 and NeoForge
  1.21.1), the drinks now restore thirst. Before, they restored none unless you added them to that mod's config
  yourself. The wines restore 6 thirst, as much as a water bottle, and the juices 8, as much as Farmer's Delight's Melon
  Juice. Values you already set in that mod's config are kept.
- The same goes for its follow-up Thirst Was Reclaimed (Forge 1.20.1, NeoForge 1.21.1 and NeoForge 26.1.2).
- With [ThirstWasTaken2](https://www.curseforge.com/minecraft/mc-mods/thirst-was-taken-2) (Fabric, Forge and NeoForge,
  1.20.1 to 26.3), the wines restore 6 thirst and the juices 8. On 1.20.1 they restored none. On newer versions, that mod
  already counted all four as plain water, 6 thirst, so there only the juices change.
- With [Create](https://www.curseforge.com/minecraft/mc-mods/create) (1.20.1 and 1.21.1), the wines and the juices now
  stand upright on belts and depots, like potions and honey bottles, instead of lying flat. This also works with Create
  Fly on Fabric 26.1.2 to 26.3.

### Notes
- Food values, effects and recipes are unchanged.
- All of these mods are optional. Without them, nothing changes in game.
- Every Minecraft version gets 1.14.0.

## [1.13.0] - 2026-12-30

A glow berry drink without the dizzy spell.

### Added
- **Glow Berry Juice**: a glass bottle and two glow berries. It fills 4 hunger and gives Night Vision for 45 seconds.
  It has no Nausea, and unlike the Glow Berry Pie and the Glow Berry Wine it doesn't make you glow, so it won't give
  you away to other players. Those two still give Night Vision for longer, and the wine is the one you can drink when
  you're full. Like the other drinks, it stacks to 16 and gives the bottle back.
- Abandoned mineshafts now also stock the Glow Berry Juice, in 1 in 12 of their chest minecarts. The chances for the
  Glow Berry Pie and the Glow Berry Wine stay the same, so a third of the chest minecarts now hold glow berry food
  instead of a quarter. Chests that haven't been opened yet get it in existing worlds too.
- The new juice works with the same mods as the other drinks. It restores as much thirst as the Sweet Berry Juice with
  Tough As Nails, Dehydration and Legendary Survival Overhaul, and lights up the area around you when you hold it with
  LambDynamicLights.

### Notes
- The other items are unchanged.
- Every Minecraft version gets 1.13.0.

## [1.12.0] - 2026-12-28

Wandering traders sell wine, and the drinks quench your thirst with two more survival mods.

### Added
- Wandering traders can now sell the Sweet Berry Wine and the Glow Berry Wine, for 2 emeralds a bottle and up to 4
  bottles each. The wines join the trader's list of common trades, so about one trader in eight has one for sale.
  Traders you have already met keep the trades they have.
- With [Dehydration](https://www.curseforge.com/minecraft/mc-mods/dehydration) (1.20.1, 1.21.1 and 26.3), the drinks now
  restore thirst. Before, they restored none. The wines count as hydrating drinks (2 thirst, as much as a water bottle)
  and the Sweet Berry Juice as a stronger one (4 thirst). Both amounts follow that mod's config.
- With [Legendary Survival Overhaul](https://www.curseforge.com/minecraft/mc-mods/legendary-survival-overhaul) (Forge
  1.20.1 and NeoForge 1.21.1), the Sweet Berry Juice now restores 6 thirst and the wines 3, as much as a water bottle.
  Unlike plain water, they never make you thirsty.

### Notes
- Food values, effects and recipes are unchanged.
- Both mods are optional. Without them, the drinks work as before.
- Every Minecraft version gets 1.12.0.

## [1.11.0] - 2026-12-27

Glow berry food in mineshafts, and drinks that quench your thirst with Tough As Nails.

### Added
- Abandoned mineshafts now stock glow berry food: a quarter of their chest minecarts hold a Glow Berry Pie (1 in 6) or a
  Glow Berry Wine (1 in 12), on top of the usual loot. Chests that haven't been opened yet get it in existing worlds
  too.
- With [Tough As Nails](https://www.curseforge.com/minecraft/mc-mods/tough-as-nails), the drinks now restore thirst.
  Before, they restored none. The Sweet Berry Juice restores 6 thirst and 20% hydration, the same as that mod's own
  berry juices. The wines restore 3 thirst, as much as a water bottle, but only 10% hydration.

### Changed
- Improved Berries is now released under the MIT License. The license file in each jar and the license in the mod
  metadata say MIT.
- New versions are published on CurseForge. On Fabric, the Mod Menu page links to the CurseForge page.

### Notes
- Food values, effects and recipes are unchanged.
- Tough As Nails is optional. Without it, the drinks work as before.
- Every Minecraft version gets 1.11.0.

## [1.10.0] - 2026-12-26

A third pie, berry food in taiga villages, and the mod in 15 more languages.

### Added
- **Mixed Berry Pie**: sweet berries, glow berries, an egg and sugar. It fills 8 hunger with 9.6 saturation, as much
  hunger as Pumpkin Pie with twice its saturation, which makes it the most filling of the three pies. It has no
  effects, so the Glow Berry Pie stays the one with Night Vision. Like the other pies, it can go in a composter.
- Taiga village houses now stock berry food: half their chests hold a Sweet Berry Pie (1 in 4), a Sweet Berry Juice
  (1 in 6) or a Sweet Berry Wine (1 in 12), on top of the usual loot. Chests that haven't been opened yet get it in
  existing worlds too.
- Translations into German, Spanish (Spain and Mexico), French, Italian, Japanese, Korean, Dutch, Polish, Brazilian
  Portuguese, Russian, Turkish, Ukrainian, and Simplified and Traditional Chinese. The names use the game's own words
  for sweet berries and glow berries in each language.

### Notes
- The other items are unchanged.
- Every Minecraft version gets 1.10.0.

## [1.9.0] - 2026-12-25

A balance update, and a berry drink without the dizzy spell.

### Added
- **Sweet Berry Juice**: a glass bottle and two sweet berries. It fills 4 hunger, heals about one heart with a short
  Regeneration, and has no Nausea. It stacks to 16 and gives the bottle back, like the wines.
- The Glow Berry Pie now also gives Night Vision for 1 minute, and the Glow Berry Wine for 1 minute 30 seconds.

### Changed
- The pies are less filling: Sweet Berry Pie now gives 7.2 saturation instead of 12.7, and Glow Berry Pie 8.4
  instead of 14.8. They used to match steak for one berry, an egg and sugar; now they sit with bread and baked
  potatoes. Hunger is unchanged.
- Sweet Berry Wine now gives Absorption I for 1 minute instead of Absorption II for 30 seconds, and you can drink it
  when you're full, so it works right before a fight.

### Notes
- Every Minecraft version gets 1.9.0.

## [1.8.0] - 2026-12-24

Small touches that make the pies and wines easier to understand and use.

### Added
- The pies and wines now list their effects in the tooltip, the way potions do, so the wine's Nausea no longer comes
  as a surprise. The lines use the game's own effect names, so they show up in your language.
- The pies can go in a composter, and like Pumpkin Pie each one always adds a layer.
- A new advancement in the Husbandry tab, **Wine Tasting**: drink a Sweet Berry Wine and a Glow Berry Wine.
- With [LambDynamicLights](https://www.curseforge.com/minecraft/mc-mods/lambdynamiclights), the Glow Berry Pie and the Glow Berry Wine
  now light up the area around you when you hold them, like Glow Berries do.

### Notes
- Food values and effects are unchanged.
- Every Minecraft version gets 1.8.0.

## [1.7.0] - 2026-12-21

Improved Berries no longer needs Balm, and Forge now works on every supported Minecraft version.

### Changed
- The mod no longer needs [Balm](https://www.curseforge.com/minecraft/mc-mods/balm). You can remove Balm from your `mods` folder if no
  other mod needs it. On Fabric you still need [Fabric API](https://www.curseforge.com/minecraft/mc-mods/fabric-api).
- In the Food & Drinks creative tab, the pies now come right after the Pumpkin Pie and the wines right after the
  Honey Bottle, instead of at the end of the tab.

### Added
- Forge support on Minecraft **26.1** and **26.2**. Balm didn't run on Forge for those versions. The Forge 26.1 file
  also runs on 26.1.1 and 26.1.2.
- On Forge and NeoForge, the mod list now tells you when a newer version of Improved Berries is out.
- On Fabric with [Mod Menu](https://www.curseforge.com/minecraft/mc-mods/modmenu), the mod's page links to its download pages.

### Notes
- Item IDs are unchanged, so existing worlds keep their pies and wines.
- Every Minecraft version gets 1.7.0: 1.20.1 and 1.21.1 come from 1.6.1, and 26.x from 1.6.2.

## [1.6.2] - 2026-12-21

Improved Berries now supports Minecraft 26.4.1.

### Added
- Support for Minecraft **26.4.1** on **Fabric**, **Forge** and **NeoForge**. The same file runs on 26.4 and 26.4.1,
  so it replaces the 26.4 file. You need [Balm](https://www.curseforge.com/minecraft/mc-mods/balm) 26.4 or later, and
  [Fabric API](https://www.curseforge.com/minecraft/mc-mods/fabric-api) on Fabric.

### Notes
- Nothing changes in game. The 26.1, 26.2 and 26.3 files are the same as in 1.6.1: they only get the new version
  number, because every 26.x file shares one.
- 1.20.1 and 1.21.1 stay on 1.6.1.

## [1.6.1] - 2026-12-19

A small fix release for every Minecraft version.

### Fixed
- The wines now give Nausea instead of Nausea II. The game ignores Nausea's level, so the effect is exactly the same,
  but the effect list no longer shows a misleading "II".
- On 1.20.1 and 1.21.1, the pie and wine recipes named a recipe book category that doesn't exist. The game already
  filed them under Miscellaneous, so nothing changes in game.

### Notes
- 1.20.1 and 1.21.1 go straight from 1.5.0 to 1.6.1, because 1.6.0 only added Minecraft 26.x.

## [1.6.0] - 2026-12-16

Improved Berries comes to Minecraft 26.1, 26.2, 26.3 and 26.4.

### Added
- Support for Minecraft **26.1** (the same file runs on 26.1.1 and 26.1.2), **26.2**, **26.3** and **26.4** on
  **Fabric**, **Forge** and **NeoForge**. You need [Balm](https://www.curseforge.com/minecraft/mc-mods/balm) for your Minecraft version,
  and [Fabric API](https://www.curseforge.com/minecraft/mc-mods/fabric-api) on Fabric.
- On 26.x, the pies also take brown and blue eggs, like vanilla's pumpkin pie and cake.

### Notes
- Forge isn't supported on 26.1 itself or on 26.2, because Balm doesn't run on Forge there. On Forge, use 26.1.1,
  26.1.2, 26.3 or 26.4.
- Nothing changes on 1.20.1 and 1.21.1, so those files stay on 1.5.0.

## [1.5.0] - 2026-12-15

A full rewrite for Minecraft 1.20.1 and 1.21.1, now on every major loader.

### Added
- Support for Minecraft **1.20.1** and **1.21.1** on **Fabric**, **Forge** and **NeoForge**. On NeoForge 1.20.1,
  use the Forge file. The mod now needs [Balm](https://www.curseforge.com/minecraft/mc-mods/balm), and
  [Fabric API](https://www.curseforge.com/minecraft/mc-mods/fabric-api) on Fabric.
- Recipes unlock in the recipe book as soon as you pick up sweet berries or glow berries.
- The items now appear in the vanilla Food & Drinks creative tab.
- On 1.21.1, the pies are tagged `c:foods/pie`, and the wines are tagged `c:drinks` and `c:drink_containing/bottle`.
- A new pixel-art icon, shown in the mod list.

### Fixed
- Drinking a wine with a full inventory no longer destroys the glass bottle. It now drops at your feet.
- Drinking your last wine now leaves the empty bottle in your hand, as with vanilla potions, instead of in
  another slot.
- Finishing a wine now plays the drinking sound instead of the eating crunch.
- The 1.19.2 file also claimed to support every later Minecraft version, and it crashed on them. Each file now
  only accepts the version it was built for.
- The mod logo was missing from the mod list.
- The issue tracker link pointed at an old repository, and the website link used the wrong CurseForge address.
- The mod description now mentions the glow berry items.
- The license in the mod metadata now matches the repository license.
- The jar's version info and resource pack format were wrong.
- The sweet berry to red dye recipe now appears with vanilla's other red dye recipes in the recipe book.

### Changed
- Item textures moved from `textures/items/` to the standard `textures/item/` folder. Resource packs that
  retexture these items need to move their files to match.
- Item IDs are unchanged, so existing worlds keep their pies and wines.

## Older versions

Releases up to 1.4.0 (Forge only, up to Minecraft 1.19.2) were made before this changelog existed. See the
[CurseForge files page](https://www.curseforge.com/minecraft/mc-mods/improved-berries/files) for those releases.
