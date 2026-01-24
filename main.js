import _ from "./libs/atomic_/core.js";
import $ from "./libs/atomic_/shell.js";
import dom from "./libs/atomic_/dom.js";
import * as eff from "./libs/effects.js";
import { reg, cmd } from "./libs/cmd.js";
import * as o from "./ocd.js";

const die = dom.tag("span", {class: "die"});

const params = new URLSearchParams(location.search)
const options = params.get('options')?.split(",")
const monitored = !!_.chain(params.get('monitor')?.split(","), _.compact, _.blot);

dom.toggleClass(document.body, "abrupt", _.includes(options, "abrupt") || monitored);
const occupants = dom.sel1("#occupants");
const dungeon = dom.sel1("#dungeon");
const level = dom.sel1("[data-what='level']");
const phase = dom.sel1("[data-what='phase']");

const els = {level, phase, dungeon, occupants};

const $state = $.atom(o.init());
$.sub($state, function(state){
  const {level, phase, occupants} = state;
  const hero = _.first(occupants);
  const {abilities} = hero;
  $.each(function(skill){
    const face = _.get(abilities, skill);
    dom.attr(dom.sel1(`#abilities [data-skill='${skill}']`), "data-face", face);
  }, o.skills);
  dom.attr(els.dungeon, "data-level", level);
  dom.text(els.level, level)
  dom.text(els.phase, phase);
  dom.html(els.occupants, null);
  _.chain(state, o.positions, $.each(function({id, occupant, coord}){
    const {health} = occupant;
    const [row, col] = coord;
    const type = id == 0 ? "hero" : "monster";
    health && dom.append(els.occupants, die({"data-type": type, "data-face": health, "data-row": row, "data-col": col}));
  }, _));
})
reg({ $state, o });
cmd();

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
$.swap($state, o.act({type: "pass"}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [2, 4], dest: [3, 2]}}));
$.swap($state, o.act({type: "attack", details: {attackers: [1], defender: 0}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 1}}));
$.swap($state, o.act({type: "upgrade", details: {skill: "range"}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {offset: [-1, 0], speed: 2}}));
$.swap($state, o.act({type: "pass"}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 2, source: [0, 2], dest: [1, 3]}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [1, 0], dest: [2, 1]}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {offset: [-1, 0], speed: 2}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 2}}));
$.swap($state, o.act({type: "move", details: {offset: [1, 0], speed: 2}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 2, source: [1, 3], dest: [1, 4]}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [2, 1], dest: [3, 2]}}));
$.swap($state, o.act({type: "attack", details: {attackers: [2], defender: 0}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {offset: [-1, 0], speed: 2}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 2}}));
$.swap($state, o.act({type: "pass"}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [3, 2], dest: [1, 2]}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {offset: [-1, -1], speed: 3}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 1}}));
$.swap($state, o.act({type: "pass"}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [1, 2], dest: [1, 1]}}));
$.swap($state, o.act({type: "attack", details: {attackers: [1], defender: 0}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {offset: [0, -1], speed: 2}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 1}}));
$.swap($state, o.act({type: "heal"}));

dom.addClass(document.body, "ready");
