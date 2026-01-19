import _ from "./libs/atomic_/core.js";
import $ from "./libs/atomic_/shell.js";
import * as eff from "./libs/effects.js";
import { reg, cmd } from "./libs/cmd.js";
import * as o from "./ocd.js";

const $state = $.atom(o.init());
$.sub($state, _.comp(console.log, o.render));
reg({ $state, o });

$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 6}}));
$.swap($state, o.act({type: "move", details: {offset: [0, 1], speed: 2}}));
$.swap($state, o.act({type: "move", details: {offset: [0, 1], speed: 2}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 2, source: [2, 4], dest: [3, 2]}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [0, 3], dest: [2, 4]}}));
$.swap($state, o.act({type: "attack", details: {attackers: [2], defender: 0}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 2}}));

cmd();
