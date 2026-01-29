import { assert, assertEquals } from "jsr:@std/assert";
import _ from "../libs/atomic_/core.js";
import $ from "../libs/atomic_/shell.js";
import * as eff from "../libs/effects.js";
import * as o from "../ocd.js";

Deno.test("Situate monsters for movement", function(){
  const rolled = [6, 6, 6];
  const dice = eff.roll(eff.rolling(...rolled));
  _.chain(
    o.level(1, o.hero(), {dice}),
    o.teleport(0, [2, 2]),
    o.teleport(1, [2, 0]),
    o.teleport(2, [2, 4]),
    o.energizing(...rolled),
    o.digest([{type: "pass"}]),
    console.log);
});

false && Deno.test("Situate monsters for movement", function(){
  const rolled = [6, 6, 6];
  const dice = eff.roll(eff.rolling(...rolled));
  _.chain(
    o.level(1, o.hero(), {dice}),
    o.teleport(0, [2, 2]),
    o.teleport(1, [0, 3]),
    o.teleport(2, [2, 4]),
    o.energizing(...rolled),
    o.digest([{type: "pass"}]),
    console.log);
});

false && Deno.test("Choose from multiple defenders which to attack", function(){
  const dice = eff.roll(eff.rolling(4, 5, 6));
  _.chain(
    o.level(2, o.hero(), {dice}),
    o.digest([
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "attack", die: 5}},
      {type: "assign-energy", details: {attribute: "defense", die: 6}},
      {type: "move", details: {source: [4, 4], offset: [0, -1], speed: 2}},
      {type: "move", details: {source: [4, 3], offset: [-1, -1], speed: 3}},
      {type: "monster-move", details: {occupant: 1, source: [1, 0], dest: [1, 2]}},
      {type: "monster-move", details: {occupant: 2, source: [0, 2], dest: [1, 1]}},
      {type: "attack", details: {attackers: [1], defender: 0}},
      {type: "allot-energy", details: {rolling: [4,5,6]}},
      {type: "assign-energy", details: {attribute: "attack", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "speed", die: 6}},
      {type: "move", details: {source: [3, 2], offset: [-1, -1], speed: 3}}
    ]),
    console.log);
});

false && Deno.test("Original story", function(){
  const dice = eff.roll(eff.rolling(4, 5, 6));
  _.chain(
    o.level(1, o.hero(), {dice}),
    o.digest([
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "attack", die: 5}},
      {type: "assign-energy", details: {attribute: "defense", die: 6}},
      {type: "move", details: {source: [4, 0], offset: [0, 1], speed: 2}},
      {type: "move", details: {source: [4, 1], offset: [0, 1], speed: 2}},
      {type: "monster-move", details: {occupant: 2, source: [2, 4], dest: [3, 2]}},
      {type: "monster-move", details: {occupant: 1, source: [0, 3], dest: [2, 4]}},
      {type: "attack", details: {attackers: [2], defender: 0}},
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "attack", die: 6}},
      {type: "attack", details: {attackers: [0], defender: 2}},
      {type: "pass"},
      {type: "monster-move", details: {occupant: 1, source: [2, 4], dest: [3, 2]}},
      {type: "attack", details: {attackers: [1], defender: 0}},
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "attack", die: 6}},
      {type: "attack", details: {attackers: [0], defender: 1}},
      {type: "upgrade", details: {skill: "range"}},
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "attack", die: 6}},
      {type: "move", details: {source: [4, 4], offset: [-1, 0], speed: 2}},
      {type: "pass"},
      {type: "monster-move", details: {occupant: 2, source: [0, 2], dest: [1, 3]}},
      {type: "monster-move", details: {occupant: 1, source: [1, 0], dest: [2, 1]}},
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "attack", die: 6}},
      {type: "move", details: {source: [3, 4], offset: [-1, 0], speed: 2}},
      {type: "attack", details: {attackers: [0], defender: 2}},
      {type: "move", details: {source: [2, 4], offset: [1, 0], speed: 2}},
      {type: "monster-move", details: {occupant: 2, source: [1, 3], dest: [1, 4]}},
      {type: "monster-move", details: {occupant: 1, source: [2, 1], dest: [3, 2]}},
      {type: "attack", details: {attackers: [2], defender: 0}},
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "attack", die: 6}},
      {type: "move", details: {source: [3, 4], offset: [-1, 0], speed: 2}},
      {type: "attack", details: {attackers: [0], defender: 2}},
      {type: "pass"},
      {type: "monster-move", details: {occupant: 1, source: [3, 2], dest: [1, 2]}},
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "attack", die: 6}},
      {type: "move", details: {source: [2, 4], offset: [-1, -1], speed: 3}},
      {type: "attack", details: {attackers: [0], defender: 1}},
      {type: "pass"},
      {type: "monster-move", details: {occupant: 1, source: [1, 2], dest: [1, 1]}},
      {type: "attack", details: {attackers: [1], defender: 0}},
      {type: "allot-energy", details: {rolling: [4, 5, 6]}},
      {type: "assign-energy", details: {attribute: "speed", die: 4}},
      {type: "assign-energy", details: {attribute: "defense", die: 5}},
      {type: "assign-energy", details: {attribute: "attack", die: 6}},
      {type: "move", details: {source: [1, 3], offset: [0, -1], speed: 2}},
      {type: "attack", details: {attackers: [0], defender: 1}},
      {type: "heal"}
    ]),
    console.log);
});


