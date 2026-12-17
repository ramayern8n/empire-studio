// Set library: a set builds static scenery into a scene from a params object (defaults merged with per-shot overrides).
import type * as THREE from "three";
import plazaDefaults from "../../../params/plaza_defaults.json";
import { Registry } from "../core/registry";
import { buildRoblox, type RobloxSetParams } from "./roblox";
import { buildTabletPlaza, type TabletPlazaParams } from "./tabletPlaza";
import aerialDefaults from "../../../params/aerial_defaults.json";
import { buildAerialKingdoms, type AerialParams } from "./aerialKingdoms";
import { buildTownStreet, FIRE_STREET, WATER_STREET, type TownStreetParams } from "./townStreet";
import { vfx, type Vfx } from "../vfx";
import { buildRiverWalk, RIVER_WALK_DEFAULTS, RIVER_Y, type RiverWalkParams } from "./riverWalk";
import { buildCourtyard, FIRE_COURTYARD, WATER_COURTYARD, type CourtyardParams } from "./courtyard";
import { buildVolcano, VOLCANO_DEFAULTS, type VolcanoParams } from "./volcano";
import { buildKitchen, KITCHEN_DEFAULTS, type KitchenParams } from "./kitchen";
import { buildHibachi, HIBACHI_DEFAULTS, type HibachiParams } from "./hibachi";
import { buildFairNight, FAIR_NIGHT_DEFAULTS, type FairNightParams } from "./fairNight";
import { buildGolfRange, GOLF_RANGE_DEFAULTS, type GolfRangeParams } from "./golfRange";
import { buildFenceNight, FENCE_NIGHT_DEFAULTS, type FenceNightParams } from "./fenceNight";
import { buildHouseNight } from "./houseNight";
import { buildLaundryGarage, LAUNDRY_GARAGE_DEFAULTS, type LaundryGarageParams } from "./laundryGarage";
import { buildGarageStreet, GARAGE_STREET_DEFAULTS, type GarageStreetParams } from "./garageStreet";
import { buildHouseSidewalk, HOUSE_SIDEWALK_DEFAULTS, type HouseSidewalkParams } from "./houseSidewalk";
import { buildSushiDesk, SUSHI_DESK_DEFAULTS, type SushiDeskParams } from "./sushiDesk";
import { buildLivingRoom, LIVING_ROOM_DEFAULTS, type LivingRoomParams } from "./livingRoom";
import { buildBackyard } from "./backyard";
import { buildPlayground, PLAYGROUND_DEFAULTS, type PlaygroundParams } from "./playground";
import { buildShopLounge, SHOP_LOUNGE_DEFAULTS, type ShopLoungeParams } from "./shopLounge";
import { buildMallDoor, buildMallRoof, buildUfoBay, MALL_DOOR_DEFAULTS, type MallDoorParams } from "./mall";
import { buildAquarium, AQUARIUM_DEFAULTS, type AquariumParams } from "./aquarium";
import { buildGym, GYM_DEFAULTS, type GymParams } from "./gym";
import { buildNightField, NIGHT_FIELD_DEFAULTS, type NightFieldParams } from "./nightField";
import { buildAuraGym, buildCafeteria, buildHallway, buildSchoolyard, buildSpace, AURA_GYM_DEFAULTS, CAFETERIA_DEFAULTS, HALLWAY_DEFAULTS, SPACE_DEFAULTS, YARD_DEFAULTS, type AuraGymParams, type CafeteriaParams, type HallwayParams, type SpaceParams, type YardParams } from "./school";
import { buildHall, buildRooftop, buildUpstairs, type HallParams, type RooftopParams, type UpstairsParams } from "./ballHouse";

/** a set may return effects it placed itself (e.g. flames on its fire bowls); the shot updates them every frame */
export type SetBuilder = (scene: THREE.Scene, params: Record<string, unknown>, seed: number) => void | Vfx[];
export const sets = new Registry<SetBuilder>("set");

sets.add("tabletPlaza", (scene, p) => buildTabletPlaza(scene, { ...(plazaDefaults as unknown as TabletPlazaParams), ...p }));
sets.add("nightField", (scene, p) => {
  const q = p as Partial<NightFieldParams>;
  buildNightField(scene, { ground: { ...NIGHT_FIELD_DEFAULTS.ground, ...q.ground }, houses: { ...NIGHT_FIELD_DEFAULTS.houses, ...q.houses }, canal: q.canal });
});
sets.add("aerialKingdoms", (scene, p) => buildAerialKingdoms(scene, { ...(aerialDefaults as unknown as AerialParams), ...p }));

const street = (base: TownStreetParams): SetBuilder => (scene, p, seed) => {
  const q = p as Partial<TownStreetParams> & { flames?: boolean };
  const params: TownStreetParams = {
    seed: q.seed ?? base.seed, ground: { ...base.ground, ...q.ground }, houses: { ...base.houses, ...q.houses },
    kerb: q.kerb === null ? null : base.kerb ? { ...base.kerb, ...q.kerb } : q.kerb ?? null,
    bowls: q.bowls === null ? null : base.bowls ? { ...base.bowls, ...q.bowls } : q.bowls ?? null,
  };
  const { bowlSpots } = buildTownStreet(scene, params);
  if (q.flames === false) return;
  return bowlSpots.map((pos, i) => {
    const f = vfx.get("flame")({ pos, size: 1.5 * (params.bowls?.scale ?? 1), light: i < 3 ? 9 : 0 }, seed + i * 17); // only the nearest bowls carry a light
    scene.add(f.object);
    return f;
  });
};
sets.add("fireStreet", street(FIRE_STREET));
sets.add("waterStreet", street(WATER_STREET));
sets.add("kitchen", (scene, p) => {
  const q = p as Partial<KitchenParams>;
  buildKitchen(scene, { ...KITCHEN_DEFAULTS, ...q, window: { ...KITCHEN_DEFAULTS.window, ...q.window }, table: q.table === null ? null : { ...KITCHEN_DEFAULTS.table!, ...q.table } });
});
sets.add("riverWalk", (scene, p, seed) => {
  buildRiverWalk(scene, { ...RIVER_WALK_DEFAULTS, ...(p as Partial<RiverWalkParams>) });
  const river = vfx.get("water")({ pos: [0, RIVER_Y, -10], size: [120, 19.6], deep: "#46604e", light: "#738f78", line: "#c2d6c4", lineAmount: 0.2, foamAmount: 0.03, scale: 0.55, flow: 0.45 }, seed);
  scene.add(river.object);
  return [river];
});
sets.add("gym", (scene, p) => buildGym(scene, { ...GYM_DEFAULTS, ...(p as Partial<GymParams>) }));
sets.add("aquarium", (scene, p) => buildAquarium(scene, { ...AQUARIUM_DEFAULTS, ...(p as Partial<AquariumParams>) }));
sets.add("mallDoor", (scene, p) => buildMallDoor(scene, { ...MALL_DOOR_DEFAULTS, ...(p as Partial<MallDoorParams>) }));
sets.add("mallRoof", (scene) => buildMallRoof(scene));
sets.add("ufoBay", (scene) => buildUfoBay(scene));
sets.add("fenceNight", (scene, p) => buildFenceNight(scene, { ...FENCE_NIGHT_DEFAULTS, ...(p as Partial<FenceNightParams>) }));
sets.add("hibachi", (scene, p) => buildHibachi(scene, { ...HIBACHI_DEFAULTS, ...(p as Partial<HibachiParams>) }));
sets.add("fairNight", (scene, p) => buildFairNight(scene, { ...FAIR_NIGHT_DEFAULTS, ...(p as Partial<FairNightParams>) }));
sets.add("golfRange", (scene, p) => buildGolfRange(scene, { ...GOLF_RANGE_DEFAULTS, ...(p as Partial<GolfRangeParams>) }));
sets.add("livingRoom", (scene, p) => buildLivingRoom(scene, { ...LIVING_ROOM_DEFAULTS, ...(p as Partial<LivingRoomParams>) }));
sets.add("shopLounge", (scene, p) => buildShopLounge(scene, { ...SHOP_LOUNGE_DEFAULTS, ...(p as Partial<ShopLoungeParams>) }));
sets.add("backyard", (scene, p) => buildBackyard(scene, p));
sets.add("laundryGarage", (scene, p) => buildLaundryGarage(scene, { ...LAUNDRY_GARAGE_DEFAULTS, ...(p as Partial<LaundryGarageParams>) }));
sets.add("garageStreet", (scene, p) => buildGarageStreet(scene, { ...GARAGE_STREET_DEFAULTS, ...(p as Partial<GarageStreetParams>) }));
sets.add("houseNight", (scene) => buildHouseNight(scene));
sets.add("hall", (scene, p) => buildHall(scene, { hole: false, ...(p as Partial<HallParams>) }));
sets.add("upstairs", (scene, p) => buildUpstairs(scene, { floorHole: false, ceilingHole: false, ...(p as Partial<UpstairsParams>) }));
sets.add("rooftop", (scene, p) => buildRooftop(scene, { hole: false, ...(p as Partial<RooftopParams>) }));
sets.add("houseSidewalk", (scene, p) => buildHouseSidewalk(scene, { ...HOUSE_SIDEWALK_DEFAULTS, ...(p as Partial<HouseSidewalkParams>) }));
sets.add("sushiDesk", (scene, p) => buildSushiDesk(scene, { ...SUSHI_DESK_DEFAULTS, ...(p as Partial<SushiDeskParams>) }));
sets.add("playground", (scene, p) => buildPlayground(scene, { ...PLAYGROUND_DEFAULTS, ...(p as Partial<PlaygroundParams>) }));
sets.add("fireCourtyard", (scene, p, seed) => buildCourtyard(scene, { ...FIRE_COURTYARD, ...(p as Partial<CourtyardParams>) }, seed));
sets.add("waterCourtyard", (scene, p, seed) => buildCourtyard(scene, { ...WATER_COURTYARD, ...(p as Partial<CourtyardParams>) }, seed));
sets.add("volcano", (scene, p, seed) => {
  const q = p as Partial<VolcanoParams>;
  return buildVolcano(scene, { ...VOLCANO_DEFAULTS, ...q, houses: q.houses === null ? null : { ...VOLCANO_DEFAULTS.houses!, ...q.houses } }, seed);
});

// funny-remix field fails
import { buildSportsField } from "./sportsField";
sets.add("sportsField", (scene, p) => buildSportsField(scene, p));

// funny-remix butterfly girl
import { buildCurtainRoom, buildFlightSky } from "./curtainRoom";
sets.add("curtainRoom", (scene) => buildCurtainRoom(scene));
sets.add("flightSky", (scene) => buildFlightSky(scene));

// funny-remix milk bag
import { buildSnackBar, SNACK_BAR_DEFAULTS, type SnackBarParams } from "./snackBar";
sets.add("snackBar", (scene, p) => buildSnackBar(scene, { ...SNACK_BAR_DEFAULTS, ...(p as Partial<SnackBarParams>) }));

// aura zero
sets.add("cafeteria", (scene, p) => buildCafeteria(scene, { ...CAFETERIA_DEFAULTS, ...(p as Partial<CafeteriaParams>) }));
sets.add("hallway", (scene, p) => buildHallway(scene, { ...HALLWAY_DEFAULTS, ...(p as Partial<HallwayParams>) }));
sets.add("schoolyard", (scene, p) => buildSchoolyard(scene, { ...YARD_DEFAULTS, ...(p as Partial<YardParams>) }));
sets.add("auraGym", (scene, p) => buildAuraGym(scene, { ...AURA_GYM_DEFAULTS, ...(p as Partial<AuraGymParams>) }));
sets.add("space", (scene, p) => buildSpace(scene, { ...SPACE_DEFAULTS, ...(p as Partial<SpaceParams>) }));

// cookie trade
import { buildBakery, buildLake, buildMansion, buildMansionHall, buildMansionKitchen, buildNanaStreet, LAKE_WATER, MANSION_DEFAULTS, POOL_WATER, type MansionParams } from "./cookie";
const withWater = (scene: THREE.Scene, water: Record<string, unknown>, seed: number) => { const w = vfx.get("water")(water, seed); scene.add(w.object); return [w]; };
sets.add("lake", (scene, _p, seed) => { buildLake(scene); return withWater(scene, LAKE_WATER, seed); });
sets.add("bakery", (scene) => buildBakery(scene));
sets.add("nanaStreet", (scene) => buildNanaStreet(scene));
sets.add("mansion", (scene, p, seed) => { const q = { ...MANSION_DEFAULTS, ...(p as Partial<MansionParams>) }; buildMansion(scene, q); return q.pool ? withWater(scene, POOL_WATER, seed) : undefined; });
sets.add("mansionHall", (scene) => buildMansionHall(scene));
sets.add("mansionKitchen", (scene) => buildMansionKitchen(scene));

// teste-hydrogen: rustic barn corridor
import { buildBarn, BARN_DEFAULTS, type BarnParams } from "./barn";
sets.add("barn", (scene, p) => buildBarn(scene, { ...BARN_DEFAULTS, ...(p as Partial<BarnParams>) }));

// teste-neon: upgraded cinematic barn corridor
import { buildBarnNeon, BARN_NEON_DEFAULTS, type BarnNeonParams } from "./barnNeon";
sets.add("barnNeon", (scene, p) => buildBarnNeon(scene, { ...BARN_NEON_DEFAULTS, ...(p as Partial<BarnNeonParams>) }));

// funny-stuck-ball: outdoor night park basketball court
import { buildNightCourt, NIGHT_COURT_DEFAULTS, type NightCourtParams } from "./nightCourt";
sets.add("nightCourt", (scene, p) => buildNightCourt(scene, { ...NIGHT_COURT_DEFAULTS, ...(p as Partial<NightCourtParams>) }));

// secret-closet: school hallway with real doorway portal into Level 0/1/10/999 + Nana's Sky Kingdom closet room
import {
  buildClosetHallway,
  buildNanaClosetRoom,
  CLOSET_HALLWAY_DEFAULTS,
  NANA_CLOSET_DEFAULTS,
  PENTHOUSE_POOL_WATER,
  type ClosetHallwayParams,
  type NanaClosetParams,
} from "./secretCloset";
sets.add("closetHallway", (scene, p, seed) => {
  const q = { ...CLOSET_HALLWAY_DEFAULTS, ...(p as Partial<ClosetHallwayParams>) };
  buildClosetHallway(scene, q);
  return q.inside === "penthouse" ? withWater(scene, PENTHOUSE_POOL_WATER, seed) : undefined;
});
sets.add("nanaClosetRoom", (scene, p) => buildNanaClosetRoom(scene, { ...NANA_CLOSET_DEFAULTS, ...(p as Partial<NanaClosetParams>) }));

// funny-choco-pool: sunlit living room armchair & backyard swimming pool
import { buildChocoLiving, CHOCO_LIVING_DEFAULTS, type ChocoLivingParams } from "./chocoLiving";
import { buildChocoLivingCinema, type ChocoLivingCinemaParams } from "./chocoLivingCinema";
import { buildBackyardPool, BACKYARD_POOL_DEFAULTS, type BackyardPoolParams } from "./backyardPool";
import { buildParkourAlley, PARKOUR_ALLEY_DEFAULTS, type ParkourAlleyParams } from "./parkourAlley";
sets.add("chocoLiving", (scene, p) => buildChocoLiving(scene, { ...CHOCO_LIVING_DEFAULTS, ...(p as Partial<ChocoLivingParams>) }));
sets.add("chocoLivingCinema", (scene, p) => buildChocoLivingCinema(scene, p as ChocoLivingCinemaParams));
sets.add("backyardPool", (scene, p) => buildBackyardPool(scene, { ...BACKYARD_POOL_DEFAULTS, ...(p as Partial<BackyardPoolParams>) }));
sets.add("parkourAlley", (scene, p) => buildParkourAlley(scene, { ...PARKOUR_ALLEY_DEFAULTS, ...(p as Partial<ParkourAlleyParams>) }));

// dog-overtook-car: Empire Cinema sunlit suburban boulevard with speed bump, PBR asphalt, houses & sculpted trees
import { buildSuburbanRoad, SUBURBAN_ROAD_DEFAULTS, type SuburbanRoadParams } from "./suburbanRoad";
sets.add("suburbanRoad", (scene, p) => buildSuburbanRoad(scene, { ...SUBURBAN_ROAD_DEFAULTS, ...(p as Partial<SuburbanRoadParams>) }));

// funny-mouse-fan: 360-degree Empire Cinema sunlit living room with beige sectional sofa, gallery wall & travertine tiles
import { buildMouseLiving, MOUSE_LIVING_DEFAULTS, type MouseLivingParams } from "./mouseLiving";
sets.add("mouseLiving", (scene, p) => buildMouseLiving(scene, { ...MOUSE_LIVING_DEFAULTS, ...(p as Partial<MouseLivingParams>) }));

// funny-egg-catch: 360-degree Empire Cinema sunlit luxury kitchen with Calacatta marble ES-medallion island & garden windows
import { buildEggKitchen, EGG_KITCHEN_DEFAULTS, type EggKitchenParams } from "./eggKitchen";
sets.add("eggKitchen", (scene, p) => buildEggKitchen(scene, { ...EGG_KITCHEN_DEFAULTS, ...(p as Partial<EggKitchenParams>) }));

// funny-skeleton-backflip: Empire Cinema sunlit modern airport terminal with Gate B7, departure board & coffee shop
import { buildAirportTerminal, AIRPORT_TERMINAL_DEFAULTS, type AirportTerminalParams } from "./airportTerminal";
sets.add("airportTerminal", (scene, p) => buildAirportTerminal(scene, { ...AIRPORT_TERMINAL_DEFAULTS, ...(p as Partial<AirportTerminalParams>) }));

// funny-grandpa-ramp: semi-realistic Norwegian fjord greased wooden curved ramp, mahogany pier, alpine mountains & realistic water
import { buildFjordRamp, FJORD_RAMP_DEFAULTS, FJORD_WATER_Y, type FjordRampParams } from "./fjordRamp";
sets.add("fjordRamp", (scene, p, seed) => {
  buildFjordRamp(scene, { ...FJORD_RAMP_DEFAULTS, ...(p as Partial<FjordRampParams>) });
  const water = vfx.get("fjordWater")({
    pos: [0, FJORD_WATER_Y, -60],
    size: [680, 680],
    deep: "#0c354c",
    shallow: "#1d5d77",
    skyHorizon: "#dceef9",
    skyZenith: "#5a97d6",
  }, seed);
  scene.add(water.object);
  return [water];
});

// funny-paint-hole: Empire Cinema sunlit London pedestrian promenade with 3D cracked stone staircase pit & red double-decker bus
import { buildLondonStreet, LONDON_STREET_DEFAULTS, type LondonStreetParams } from "./londonStreet";
import { buildBurgerStand } from "./burgerStand";
import { buildVetStreet } from "./vetStreet";
sets.add("burgerStand", (scene, p) => buildBurgerStand(scene, p));
sets.add("vetStreet", (scene, p) => buildVetStreet(scene, p));
sets.add("londonStreet", (scene, p) => buildLondonStreet(scene, { ...LONDON_STREET_DEFAULTS, ...(p as Partial<LondonStreetParams>) }));

// funny-my-precious: Empire Cinema supermarket interior & sunny BIG DEAL MART storefront boulevard
import { buildKeychainStore, KEYCHAIN_STORE_DEFAULTS, type KeychainStoreParams } from "./keychainStore";
import { buildStoreParkingRoad, STORE_PARKING_ROAD_DEFAULTS, type StoreParkingRoadParams } from "./storeParkingRoad";
sets.add("keychainStore", (scene, p) => buildKeychainStore(scene, { ...KEYCHAIN_STORE_DEFAULTS, ...(p as Partial<KeychainStoreParams>) }));
sets.add("storeParkingRoad", (scene, p) => buildStoreParkingRoad(scene, { ...STORE_PARKING_ROAD_DEFAULTS, ...(p as Partial<StoreParkingRoadParams>) }));

sets.add("roblox", (scene, p) => buildRoblox(scene, p as unknown as RobloxSetParams));
