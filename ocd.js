import _ from "./libs/atomic_/core.js";
import {add, subtract, paths} from "./libs/paths.js";
export {add, subtract, paths} from "./libs/paths.js";

const WALL = "#";
const HERO = 0;
const X = WALL;

const isHero = _.eq(HERO, _);
const isMonster = _.notEq(HERO, _);

export const skills = ["speed", "attack", "defense", "range"];
const assignable = _.chain(skills, _.butlast, _.toArray);

export function level(level, hero, effs) {
  const spider = monster("spider", 2, 5, 4, 4, 3);
  const skeleton = monster("skeleton", 3, 4, 5, 4, 4);
  const troll = monster("troll", 5, 3, 7, 7, 2);
  const dragon = monster("dragon", 5, 5, 5, 5, 5);
  const v = null; //vacant

  const levels = [{
    dungeon: [ //1
      [v, v, v, 1, v],
      [v, v, v, X, v],
      [v, v, v, v, 2],
      [v, X, v, X, v],
      [0, v, v, v, v],
    ],
    occupants: [hero, spider, spider]
  }, {
    dungeon: [ //2
      [v, v, 2, v, v],
      [1, v, v, v, v],
      [X, v, v, X, v],
      [v, v, v, X, v],
      [v, v, v, v, 0],
    ],
    occupants: [hero, skeleton, skeleton]
  }, {
    dungeon: [ //3
      [v, v, v, v, v],
      [v, X, v, X, 1],
      [v, v, v, v, v],
      [v, X, v, v, v],
      [0, v, v, v, v],
    ],
    occupants: [hero, troll]
  },{
    dungeon: [ //4
      [v, 1, v, v, v],
      [v, X, v, v, v],
      [v, X, v, v, X],
      [v, v, v, v, v],
      [v, v, v, v, 0],
    ],
    occupants: [hero, dragon]
  },{
    dungeon: [ //5
      [v, 1, v, v, v],
      [v, v, v, X, 2],
      [v, v, v, v, v],
      [v, X, v, X, v],
      [0, v, v, v, 3],
    ],
    occupants: [hero, spider, spider, spider]
  }, {
    dungeon: [ //6
      [v, 1, v, v, v],
      [v, 2, v, v, v],
      [X, v, v, X, v],
      [v, v, v, X, v],
      [3, v, v, v, 0],
    ],
    occupants: [hero, skeleton, skeleton, skeleton]
  }, { //7
    dungeon: [
      [v, v, v, v, v],
      [v, X, 1, X, v],
      [v, v, v, v, v],
      [v, X, v, v, 2],
      [0, v, v, v, v],
    ],
    occupants: [hero, troll, troll]
  }, {
    dungeon: [ //8
      [v, v, v, 1, v],
      [v, X, v, v, v],
      [v, X, v, v, X],
      [v, v, v, v, v],
      [v, 2, v, v, 0],
    ],
    occupants: [hero, dragon, dragon]
  }, {
    dungeon: [ //9
      [1, v, v, v, v],
      [v, v, v, X, v],
      [v, v, 2, v, v],
      [v, X, v, X, v],
      [0, v, 3, v, v],
    ],
    occupants: [hero, spider, spider, spider]
  }, {
    dungeon: [ //10
      [v, v, v, v, v],
      [v, v, 3, v, v],
      [X, 2, v, X, v],
      [1, v, v, X, v],
      [v, v, v, v, 0],
    ],
    occupants: [hero, skeleton, skeleton, skeleton]
  }, {
    dungeon: [ //11
      [v, 1, v, 2, v],
      [v, X, v, X, v],
      [v, v, v, v, 3],
      [v, X, v, v, v],
      [0, v, v, v, v],
    ],
    occupants: [hero, troll, troll, troll]
  },{
    dungeon: [ //12
      [v, v, v, v, v],
      [1, X, 2, v, v],
      [v, X, v, v, X],
      [3, v, v, v, v],
      [v, v, v, v, 0],
    ],
    occupants: [hero, dragon, dragon, dragon]
  }];

  const {dungeon, occupants} = _.get(levels, level - 1);

  return _.chain({ level, dungeon, occupants, effs }, reset, beginEnergyPhase);
}

function permalink(state){
  const {occupants, level} = state;
  const hero = _.get(occupants, HERO);
  const {abilities} = hero;
  const permalink = _.chain(abilities, _.reducekv(function(memo, skill, value){
    return _.conj(memo, `${skill}=${value}`);
  }, [], _), _.join("&", _), _.str(`?level=${level}&`, _));
  return _.assoc(state, "permalink", permalink);
}

function beginEnergyPhase(state){
  const type = "allot-energy";
  const rolling = state.effs.dice();
  const details = {rolling};
  const action = {type, details};
  return _.chain(state,
    _.dissocIn(_, ["occupants", HERO, "speed"]),
    _.dissocIn(_, ["occupants", HERO, "defense"]),
    _.dissocIn(_, ["occupants", HERO, "attack"]),
    _.assoc(_, "phase", "energy"),
    listActions([action]));
}

const reset = _.pipe(
  permalink,
  _.assoc(_, "status", "adventuring"),
  _.assoc(_, "assigned", []),
  _.assoc(_, "energy", []),
  _.assoc(_, "moved", []),
  _.dissoc(_, "moving"),
  _.dissoc(_, "passed"),
  _.dissoc(_, "attacked"),
  _.dissoc(_, "damage"));

const wall = { type: "wall" };

const actions = _.get(_, "actions");

function validate(action){
  return function(state){
    const acts = actions(state);
    const found = _.detect(_.eq(action, _), acts);
    if (!found) {
      throw new Error(`Invalid action selected.`);
    }
    return _.assoc(state, "act", action);
  }
}

function act1(action){
  const {type, details} = action;
  switch(type){
    case "allot-energy":
      return _.pipe(
        validate(action),
        allotEnergy(details),
        closeEnergyPhase);

    case "assign-energy":
      return _.pipe(
        validate(action),
        assignEnergy(details),
        closeEnergyPhase);

    case "move":
      return _.pipe(
        validate(action),
        move(details),
        closeAdventurerPhase);

    case "pass":
      return _.pipe(
        validate(action),
        pass(),
        closeAdventurerPhase);

    case "monster-select":
      return _.pipe(
        validate(action),
        monsterSelect(details),
        closeMonsterMovementPhase);

    case "monster-move":
      return _.pipe(
        validate(action),
        monsterMove(details),
        closeMonsterMovementPhase);

    case "attack":
      return _.pipe(
        validate(action),
        attack(details),
        _.eq(details.defender, HERO) ? closeMonsterAttackPhase : closeAdventurerPhase,
        handleOutcomes(details));

    case "heal":
      return _.pipe(
        validate(action),
        heal(),
        descend);

    case "upgrade":
      return _.pipe(
        validate(action),
        upgrade(details),
        descend);
  }
}

function actN(...actions){ //a testing aid
  return function(state){
    return _.reduce(function(state, action){
      const f = act(action);
      return f(state);
    }, state, actions);
  }
}

export const act = _.overload(null, act1, actN);

function assignments(state){
  const {energy, assigned} = state;
  const unassigned = _.chain(assignable, _.remove(_.includes(assigned, _), _), _.toArray);
  const die = _.chain(energy, _.drop(_.count(assigned), _), _.first);
  return _.mapa(function(attribute){
    const type = "assign-energy";
    const details = {attribute, die};
    return {type, details};
  }, unassigned);
}

function closeEnergyPhase(state){
  const acts = _.chain(state, assignments, _.seq);
  return _.chain(state, acts ? listActions(acts) : beginAdventurerPhase);
}

function beginAdventurerPhase(state){
  return _.chain(state,
    _.assoc(_, "phase", "adventurer"),
    closeAdventurerPhase);
}

function closeAdventurerPhase(state){
  const acts = _.chain(state, adventures, _.seq);
  return _.chain(state, acts ? listActions(acts) : beginMonsterMovementPhase);
}

function beginMonsterMovementPhase(state){
  return _.chain(state,
    _.assoc(_, "attacked", null),
    _.assoc(_, "phase", "monster movement"),
    closeMonsterMovementPhase);
}

function closeMonsterMovementPhase(state){
  const moves = _.chain(state, monsterMoves, _.seq);
  const occupants = _.chain(moves, _.map(_.getIn(_, ["details", "occupant"]), _), _.unique, _.toArray);
  const acts = _.count(occupants) > 1 ? _.mapa(function(occupant){
    const type = "monster-select";
    const details = {occupant};
    return {type, details};
  }, occupants) : moves;
  if (_.chain(acts, stay)) {
    const occupant = _.chain(acts, _.first, _.getIn(_, ["details", "occupant"]));
    return _.chain(state,
      _.update(_, "moved", _.conj(_, occupant)),
      _.dissoc(_, "moving"),
      closeMonsterMovementPhase);
  }
  return _.chain(state, acts ? listActions(acts) : beginMonsterAttackPhase);
}

function beginMonsterAttackPhase(state){
  return _.chain(state,
    _.assoc(_, "phase", "monster attack"),
    closeMonsterAttackPhase);
}

function closeMonsterAttackPhase(state){
  const acts = _.chain(state, monsterAttacks, _.seq);
  return _.chain(state, acts ? listActions(acts) : _.pipe(reset, beginEnergyPhase));
}

function beginEndOfLevelPhase(state){
  const {occupants} = state;
  const {abilities} = _.get(occupants, HERO);
  const acts = _.chain(skills,
    _.filter(function(skill){
      const curr = _.get(abilities, skill);
      return curr < 6;
    }, _),
    _.mapa(function(skill){
      const type = "upgrade";
      const details = {skill};
      return {type, details};
    }, _),
    _.conj(_, {type: "heal"}));
  return _.chain(state, listActions(acts), _.assoc(_, "phase", "end of level"));
}

function direction(offset) {
  if (_.eq(offset, [-1, 0])) {
    return {key: "y", dir: "up"};
  } else if (_.eq(offset, [-1, 1])) {
    return {key: "u", dir: "up-right"};
  } else if (_.eq(offset, [0, 1])) {
    return {key: "j", dir: "right"};
  } else if (_.eq(offset, [1, 1])) {
    return {key: "m", dir: "right-down"};
  } else if (_.eq(offset, [1, 0])) {
    return {key: "n", dir: "down"};
  } else if (_.eq(offset, [1, -1])) {
    return {key: "b", dir: "down-left"};
  } else if (_.eq(offset, [0, -1])) {
    return {key: "g", dir: "left"};
  } else if (_.eq(offset, [-1, -1])) {
    return {key: "t", dir: "up-left"};
  } else {
    return {key: null, dir: null};
  }
}

function cellAddress([row, col]) {
  const c = _.get(["A", "B", "C", "D", "E"], col);
  const i = row + 1;
  return `${c}${i}`;
}

function asChoice(idx, {type, details}){
  switch(type) {
    case "allot-energy":
      return {key: "r", desc: "roll energy dice"};
    case "assign-energy": {
      const {attribute, die} = details;
      const key = _.first(attribute);
      const desc = `energize ${attribute} by ${die}`;
      return {key, desc};
    }
    case "monster-select": {
      const {occupant} = details;
      const key = occupant;
      const desc = `move monster ${occupant}`;
      return {key, desc};
    }
    case "monster-move": {
      const {source, dest} = details;
      const key = idx + 1;
      const cell = cellAddress(dest);
      const desc = _.eq(source, dest) ? `monster stays at ${cell}` : `monster to ${cell}`; //user sees locations as col:row
      return {key, desc};
    }
    case "move": {
      const {offset} = details;
      const {key, dir} = direction(offset);
      return {key, desc: `${dir}`};
    }
    case "attack": {
      const {source, dest} = details;
      if (source) {
        const offset = subtract(source, dest);
        const {key} = direction(offset);
        return {key, desc: `attack`};
      } else {
        return {key: "enter", desc: `attack`};
      }
    }
    case "pass":
      return {key: "escape", desc: "pass"};
    case "upgrade": {
      const {skill} = details;
      const key = _.first(skill);
      const desc = `upgrade ${skill}`;
      return {key, desc};
    }
    case "heal": {
      return {key: "h", desc: "heal"};
    }
    default:
      return {key: null, desc: null};
  }
}

export const listChoices =_.pipe(_.map(function({key, desc}){
  return `${key} = ${desc}`;
}, _), _.join(", ", _));

function listActions(acts){
  const choices = _.chain(acts, _.mapIndexed(asChoice, _), _.toArray);
  const monsterMoves = _.chain(acts, _.filtera(function({type}){
    return type === "monster-move";
  }, _), _.seq);
  const monsterSelects = _.chain(acts, _.filtera(function({type}){
    return type === "monster-select";
  }, _), _.seq);
  const sources = _.chain(_.concat(monsterMoves, monsterSelects), _.mapa(_.getIn(_, ["details", "occupant"]), _), _.unique, _.toArray, _.seq);
  const monsterDests = _.maybe(monsterMoves, _.mapIndexed(function(idx, {details}){
    const {dest} = details;
    const which = idx + 1;
    return {which, dest};
  }, _), _.toArray);
  const moves = _.chain(acts, _.filtera(function({type}){
    return type === "move";
  }, _), _.seq);
  const heroDests = _.maybe(moves, _.mapa(function({details}){
    const {source, offset} = details;
    const dest = step(source, offset);
    const {key} = direction(offset);
    const which = key;
    return {which, dest};
  }, _));
  const heroAttacks = _.maybe(acts, _.filtera(function({type, details}){
    const {attackers} = details || {};
    return type === "attack" && _.eq([0], attackers);
  }, _), _.seq, _.mapa(function({details}){
    const {source, dest} = details;
    const offset = subtract(source, dest);
    const {key} = direction(offset);
    const which = key;
    return {which, dest};
  }, _))
  const dests = _.maybe(_.concat(heroDests, heroAttacks), _.seq, _.toArray) ?? monsterDests;
  return _.pipe(
    _.assoc(_, "actions", acts),
    _.assoc(_, "choices", choices),
    _.assoc(_, "sources", sources),
    _.assoc(_, "dests", dests),
    _.compact);
}

function heal(){
  return _.assocIn(_, ["occupants", HERO, "health"], 6);
}

function upgrade({skill}){
  return _.updateIn(_, ["occupants", HERO, "abilities", skill], _.inc);
}

function descend(state){
  const {occupants, effs} = state;
  const hero = _.get(occupants, HERO);
  return level(state.level + 1, hero, effs);
}

function handleOutcomes({defender}){
  return function(state){
    if (defeat(state)) {
      return _.assoc(state, "status", "defeat");
    } else if (victory(state)) {
      return state.level < 12 ? beginEndOfLevelPhase(state) : recoverSceptre(state, defender);
    } else {
      return state;
    }
  }
}

function recoverSceptre(state, defender){
  const {occupants} = state;
  const {spot} = _.get(occupants, defender);
  return _.chain(state,
    _.assoc(_, "sceptre", spot),
    _.assoc(_, "status", "victory"));
}

function defeat({occupants}){
  const hero = _.get(occupants, HERO);
  const {health} = hero;
  return health < 1;
}

function victory({occupants}){
  const foe = _.chain(occupants, _.rest, _.detect(function({health}){
    return health > 0;
  }, _));
  return !foe;
}

function monster(type, health, speed, attack, defense, range) {
  return { type, health, speed, attack, defense, range };
}

export function hero({ speed = 1, attack = 1, defense = 1, range = 2 } = {}) {
  const abilities = {speed, attack, defense, range};
  return { type: "hero", health: 6, abilities };
}

function skill(key) {
  return function (who) {
    return _.get(who, key) + _.getIn(who, ["abilities", key], 0);
  }
}

function allotEnergy(details) {
  const {rolling} = details;
  const energy = rolling;
  return function (state) {
    return { ...state, energy };
  };
}

function assignEnergy({attribute}) {
  if (!["speed", "attack", "defense"].includes(attribute)) {
    throw new Error("Invalid attribute selection.");
  }
  return function (state) {
    const { energy, assigned } = state;
    const increase = _.chain(energy, _.drop(_.count(assigned), _), _.first);
    return _.chain(
      state,
      _.update(_, "assigned", _.conj(_, attribute)),
      _.updateIn(_, ["occupants", HERO], function (hero) {
        const { abilities } = hero;
        const ability = abilities[attribute];
        const value = ability + increase;
        return _.assoc(hero, attribute, value);
      }),
    );
  };
}

const step = _.mapa(_.add, _, _);

function coord(occupant, { occupants, dungeon }) {
  if (!_.isInt(occupant)) {
    throw new Error(`Occupant must be an int.`);
  }
  if (!_.get(occupants, occupant)) {
    throw new Error(`Occupant must be present.`);
  }
  const row = _.detectIndex(function (row) {
    return _.includes(row, occupant);
  }, dungeon);
  const col = _.chain(dungeon, _.nth(_, row), _.indexOf(_, occupant));
  return [row, col];
}

const offsets = [[0, 0], [-1, 0], [-1, 1], [0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1]];

function inBounds([row, col], size = [5, 5]) {
  const [height, width] = size;
  return row > -1 && row < height && col > -1 && col < width;
}

function adjacencies(origin, { occupants, dungeon }) {
  const [row, col] = origin;
  return _.chain(
    offsets,
    _.map(function (offset) {
      const [r, c] = offset;
      const speed = cost(offset);
      const coord = [row + r, col + c];
      const at = _.getIn(dungeon, coord);
      const id = at != null && at !== WALL ? at : null;
      const what = at === WALL ? wall : _.maybe(id, _.get(occupants, _));
      return { coord, offset, id, what, speed };
    }, _),
    _.filtera(function ({ coord }) {
      return inBounds(coord);
    }, _),
  );
}

function cost(offset) {
  const [r, c] = offset;
  return _.eq([0, 0], offset) ? 0 : Math.abs(r) + Math.abs(c) == 2 ? 3 : 2;
}

function dist(path) {
  return _.reduce(function (sum, offset) {
    return sum + cost(offset);
  }, 0, path) || null;
}

function cheapest(paths) {
  const distances = _.mapa(dist, paths);
  const cheapest = _.count(distances) ? _.min(...distances) : null;
  return cheapest ? _.reducekv(function (memo, idx, path) {
    return _.get(distances, idx) === cheapest ? _.conj(memo, path) : memo;
  }, [], paths) : null;
}

export function los(source, target, dungeon){
  if (_.eq(source, target)) return [[0, 0]];
  const modified = without(dungeon, source, target);
  const cleared = bulldoze(dungeon);
  const distance = range(source, target, cleared);
  return _.chain(
    paths(source, target, modified),
    _.filter(_.comp(_.lte(_, distance), dist), _),
    _.remove(hasHardHook, _),
    _.toArray,
    _.seq);
}

function hasHardHook(path) {
  if (path.length <= 3) return false;

  // Look for the specific pattern: consecutive orthogonal moves (>=2)
  // followed immediately by diagonal moves (>=1) with no mixing
  let i = 0;
  while (i < path.length - 1) {
    // Find consecutive orthogonal moves
    let orthogonalCount = 0;
    while (i < path.length && Math.abs(path[i][0]) + Math.abs(path[i][1]) === 1) {
      orthogonalCount++;
      i++;
    }

    // If we found >=2 orthogonal moves and next move is diagonal, that's a hard hook
    if (orthogonalCount >= 2 && i < path.length && Math.abs(path[i][0]) + Math.abs(path[i][1]) === 2) {
      return true;
    }

    // Skip diagonal moves
    while (i < path.length && Math.abs(path[i][0]) + Math.abs(path[i][1]) === 2) {
      i++;
    }
  }

  return false;
}

function bulldoze(dungeon){
  const [h, w] = dim(dungeon);
  return _.chain(
    _.repeat(w, null),
    _.toArray,
    _.repeat(h, _),
    _.toArray);
}

function moves(state) {
  const hero = _.get(state.occupants, HERO);
  const source = where(HERO, state.dungeon);
  const { speed } = hero;
  return _.chain(coord(HERO, state), (coord) => adjacencies(coord, state), _.filtera(function (meta) {
    return meta.speed <= speed && meta.speed !== 0 && meta.what == null;
  }, _), _.mapa(function ({ offset, speed }) {
    const type = "move";
    const details = { source, offset, speed };
    return { type, details };
  }, _), _.filtera(function({details}){
    const {source, offset} = details;
    const dest = add(source, offset);
    return los(source, dest, state.dungeon);
  }, _));
}

function pass(){
  return function (state) {
    const found = _.chain(state,
      adventures,
      _.detect(_.pipe(_.get(_, "type"), _.eq("pass", _)), _));
    if (!found){
      throw new Error(`Invalid move.`);
    }
    return _.chain(state,
      _.assoc(_, "passed", true),
      _.updateIn(_, ["occupants", HERO, "speed"], _.comp(nonneg, _.subtract(_, Infinity))));
  }
}

function move(details) {
  const { offset, speed } = details;
  return function (state) {
    const found = _.chain(state,
      moves,
      _.detect(_.pipe(_.get(_, "details"), _.eq(details, _)), _));
    if (!found){
      throw new Error(`Invalid move.`);
    }
    const from = coord(HERO, state);
    const to = add(from, offset);
    return _.chain(state,
      _.assocIn(_, ["dungeon", ...from], null),
      _.assocIn(_, ["dungeon", ...to], HERO),
      _.updateIn(_, ["occupants", HERO, "speed"], _.comp(nonneg, _.subtract(_, speed))));
  }
}

function where(occupant, dungeon) {
  return _.reducekv(function (memo, r, row) {
    return _.maybe(row, _.reducekv(function (memo, c, content) {
      return _.eq(occupant, content) ? _.conj(memo, [r, c]) : memo;
    }, [], _), _.first, _.reduced) || memo;
  }, null, dungeon);
}

function without(dungeon, ...targets){
  return _.reduce(_.assocIn(_, _, null), dungeon, targets);
}

function team(how, occupants){
  return _.reducekv(function(memo, idx, occupant){
    return how(idx) && occupant && occupant.health > 0 ? _.conj(memo, idx) : memo;
  }, [], occupants);
}

function uniq(items, key){
  return _.chain(items, _.mapa(_.get(_, key), _), _.set, _.toArray);
}

const range = _.pipe(paths, cheapest, _.first, dist, _.otherwise(_, Infinity));

function closestMonsters(state){
  const {occupants, dungeon, moved} = state;
  const monsters = _.chain(team(isMonster, occupants), _.remove(_.includes(moved, _), _), _.toArray);
  const target = where(HERO, dungeon);
  const stats = _.chain(monsters,
    _.mapa(function(monster){
      const source = where(monster, dungeon);
      const distance = source ? range(source, target, dungeon) : null;
      return {distance, monster, source};
    }, _),
    _.filtera(_.get(_, "source"), _));
  const distance = _.maybe(stats, _.seq, _.mapa(_.get(_, "distance"), _), _.spread(_.min));
  return _.maybe(stats, _.seq, _.filter(_.comp(_.eq(distance, _), _.get(_, "distance")), _), _.mapa(_.get(_, "monster"), _));
}

function vacated(dungeon){
  return _.reducekv(function(memo, r, row){
    return _.reducekv(function(memo, c, contents){
      return contents == null ? _.conj(memo, [r, c]) : memo;
    }, memo, row);
  }, [], dungeon);
}

export function kill(occupant){ //a tests aid
  if (!_.isInt(occupant)) {
    throw new Error(`Occupants are identified by ints.`);
  }
  return _.pipe(
    _.assocIn(_, ["occupants", occupant, "health"], 0),
    takeOutTheDead);
}

export function teleport(occupant, coord){ //a tests aid
  if (!_.isInt(occupant)) {
    throw new Error(`Occupants are identified by ints.`);
  }
  return function(state){
    const {dungeon} = state;
    const target = where(occupant, dungeon);
    if (!target) {
      throw new Error("Occupant not found in dungeon.");
    }
    return _.chain(state,
      _.assocIn(_, ["dungeon", ...target], null),
      _.assocIn(_, ["dungeon", ...coord], occupant));
  }
}

export function energizing(speed, attack, defense){ //a tests aid
  const rolling = [defense, attack, speed];
  return act(
    {type: "allot-energy", details: {rolling}},
    {type: "assign-energy", details: {attribute: "speed", die: speed}},
    {type: "assign-energy", details: {attribute: "attack", die: attack}},
    {type: "assign-energy", details: {attribute: "defense", die: defense}}
  );
}

function monsterSelect({occupant}) {
  return _.assoc(_, "moving", occupant);
}

function monsterMove({occupant, source, dest}){
  return _.pipe(
    _.update(_, "moved", _.conj(_, occupant)),
    _.assoc(_, "moving", null),
    _.assocIn(_, ["dungeon", ...source], null),
    _.assocIn(_, ["dungeon", ...dest], occupant));
}

function stay(moves){
  const move = _.first(moves);
  const {details} = move ?? {};
  const {source, dest} = details ?? {};
  return _.count(moves) === 1 && _.eq(source, dest);
}

function monsterMoves(state){
  const {dungeon, moving} = state;
  return _.maybe(state, closestMonsters, _.mapcat(function(occupant){
    const source = where(occupant, dungeon);
    return _.chain(state, seek(occupant), dests, _.map(function(dest){
      //const route = _.first(paths(source, dest, dungeon));
      const type = "monster-move";
      const details = {occupant, source, dest}; //TODO add route?
      return {type, details};
    }, _));
  }, _), moving == null ? _.toArray : _.filtera(function({details}){
    const {occupant} = details;
    return occupant === moving;
  }, _));
}

const dests = _.mapa(_.get(_, "coord"), _);

export function track(monster, spd = null){
  if (!_.isInt(monster)) {
    throw new Error(`Monsters are identified by ints.`);
  }
  return function({dungeon, occupants}){
    const target = where(HERO, dungeon);
    const source = where(monster, dungeon);
    const occupant = _.get(occupants, monster);
    const rng = _.chain(occupant, skill("range"));
    const speed = spd ?? _.chain(occupant, skill("speed"));
    const obstacled = without(dungeon, target, source);
    return _.chain(without(dungeon, source),
      vacated,
      _.map(function(coord){
        const gap = range(coord, target, obstacled);
        const distance  = range(source, coord, dungeon);
        const way = los(coord, target, obstacled);
        const sight = !!way;
        const maximum = gap === rng;
        const striking = gap <= rng && !!sight;
        return {coord, distance, speed, gap, striking, maximum, source, way, target, sight};
      }, _),
      _.filtera(function({distance, speed}){
        return distance <= speed;
      }, _));
  }
}

export function seek(monster, spd = null){
  if (!_.isInt(monster)) {
    throw new Error(`Monsters are identified by ints.`);
  }
  return function(state){
    const ranked =
      _.chain(state,
        track(monster, spd),
        _.sort(
          _.desc(function({maximum, striking}){
            return maximum && striking;
          }),
          _.desc(function({striking}){
            return striking;
          }),
          _.desc(function({maximum}){
            return maximum;
          }),
          _.asc(function({gap}){
            return gap;
          }), _));
    const best = _.maybe(ranked, _.first, function({striking, maximum, sight, gap}){
      return {striking, maximum, sight, gap};
    });
    return _.filtera(function({striking, maximum, sight, gap}){
      return _.eq({striking, maximum, sight, gap}, best);
    }, ranked);
  }
}

export function positions({dungeon, occupants}){
  return _.chain(occupants, _.mapIndexed(function(id, occupant){
    const coord = where(id, dungeon) ?? occupant.spot;
    return {id, occupant, coord};
  }, _), _.toArray);
}

function canAttack(attacker, defender, state){
  const {dungeon, occupants} = state;
  const source = where(attacker, dungeon);
  const target = where(defender, dungeon);
  if (source && target) {
    const att = _.get(occupants, attacker);
    const def = _.get(occupants, defender);
    const range = _.chain(att, skill("range"));
    const distance = _.chain(los(source, target, dungeon), _.first, dist);
    const able = distance && distance <= range && (attacker !== HERO || att.attack >= def.defense);
    return able ? {attacker, defender, range, distance} : null;
  } else {
    return null;
  }
}

function strikes(friend = isHero) {
  const foe = _.complement(friend);
  return function (state) {
    const { dungeon, occupants } = state;
    const friends = team(friend, occupants);
    const foes = team(foe, occupants);
    const attacks = _.chain(
      _.braid(_.plug(canAttack, _, _, state), friends, foes),
      _.compact,
      _.toArray);
    const attackers = uniq(attacks, "attacker");
    const defenders = uniq(attacks, "defender");
    const type = "attack";
    return (friend === isHero && !state.passed && !state.attacked) || (friend == isMonster && !state.attacked) ? _.chain(defenders, _.mapa(function(defender){
      if (friend === isHero) {
        const source = where(HERO, dungeon);
        const dest = where(defender, dungeon);
        const details = {attackers, defender, source, dest};
        return {type, details};
      } else {
        const details = {attackers, defender};
        return {type, details};
      }
    }, _), _.seq) : null;
  }
}

const attacks = strikes(isHero);
const monsterAttacks = strikes(isMonster);

function takeOutTheDead(state){
  const {dungeon, occupants} = state;
  const newlyDead = _.detectIndex(function({health, spot}){
   return health < 1 && !spot;
  }, occupants);
  if (newlyDead) {
    const spot = where(newlyDead, dungeon);
    return _.chain(state,
      _.assocIn(_, ["occupants", newlyDead, "spot"], spot), //where they fell, if for UI purposes
      _.update(_, "dungeon", without(_, spot)));
  }
  return state;
}

const nonneg = _.clamp(_, 0, Infinity);

function attack({attackers, defender}){
  return function(state){
    const {occupants} = state;
    const attack = _.reduce(function(total, occupant){
      const {attack} = _.get(occupants, occupant);
      return total + attack;
    }, 0, attackers);
    const {defense} = _.get(occupants, defender);
    const damage = defender === HERO ? Math.floor(attack / defense) : 1;
    return _.chain(state,
      _.assoc(_, "damage", damage),
      defender === HERO ? _.assoc(_, "attacked", attackers) : _.updateIn(_, ["occupants", HERO, "attack"], _.comp(nonneg, _.subtract(_, defense))),
      _.updateIn(_, ["occupants", defender, "health"], _.comp(nonneg, _.subtract(_, damage))),
      takeOutTheDead);
  }
}

const adventures = _.comp(
  _.branch(_.seq, _.conj(_, {type: "pass"}), _.identity),
  _.toArray,
  _.spread(_.concat),
  _.juxt(attacks, moves));

function dim(grid){
  const height = _.count(grid);
  const width = _.chain(grid, _.first, _.count);
  return [height, width];
}

export function keycombo(e){
  return _.chain(["ctrl", "shift", "key"], _.reduce(function(memo, what){
    if (what === "key") {
      const pressed = e[what];
      return pressed === "Shift" || pressed === "Control" ? memo : _.conj(memo, pressed);
    } else if (what == "ctrl") {
      return e.ctrlKey ? _.conj(memo, what) : memo;
    } else if (what == "shift") {
      return e.shiftKey ? _.conj(memo, what) : memo;
    }
    return memo;
  }, [], _), _.join("+", _), _.replace(_, "Arrow", ""), _.lowerCase);
}
