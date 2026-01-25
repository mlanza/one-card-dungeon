import _ from "./libs/atomic_/core.js";
import $ from "./libs/atomic_/shell.js";
import dom from "./libs/atomic_/dom.js";
import * as eff from "./libs/effects.js";
import { reg, cmd } from "./libs/cmd.js";
import * as o from "./ocd.js";

const die = dom.tag("li", {class: "die"});
const li = dom.tag("li");
const a = dom.tag("a");

const params = new URLSearchParams(location.search)
const options = params.get('options')?.split(",")
const monitored = !!_.chain(params.get('monitor')?.split(","), _.compact, _.blot);
const level = _.maybe(params.get("level"), _.blot, parseInt) || 1;
const abilities = _.chain(o.skills, _.reduce(function(memo, key){
  const value = _.maybe(params.get(key), _.blot, parseInt);
  return _.isNil(value) ? memo : _.assoc(memo, key, value);
}, {}, _), _.blot);
const hero = abilities ? o.hero(abilities) : o.hero();
const dice = _.repeatedly(eff.rolling(4, 5, 6));

dom.toggleClass(document.body, "abrupt", _.includes(options, "abrupt") || monitored);

const els = elements();
const $state = $.atom(o.level(level, hero, {dice}));

function elements(){
  const occupants = dom.sel1("#occupants");
  const dungeon = dom.sel1("#dungeon");
  const energy = dom.sel1("#energy");
  const source = dom.sel1("#source");
  const dests = dom.sel1("#dests");
  const level = dom.sel1("[data-what='level']");
  const phase = dom.sel1("[data-what='phase']");
  return {level, phase, dungeon, occupants, energy, source, dests};
}

function place(el, coord){
  const [row, col] = coord || [null, null];
  dom.attr(el, "data-row", row);
  dom.attr(el, "data-col", col);
}

function placeAll(el, dests){
  dom.html(el, null);
  _.chain(dests, $.each(function({which, dest}){
    const child = li(which)
    place(child, dest);
    dom.append(el, child);
  }, _))
}

function reconciledOccupants(els){
  return function(state){
    const lis = _.chain(els, dom.sel("li", _), _.mapIndexed(function(idx, el){
      return {idx, el};
    }, _), _.toArray);
    const wanted = o.positions(state);
    const size = _.max(_.count(lis), _.count(wanted));
    function sized(xs, n){
      return _.chain(_.concat(xs, _.repeat(n, {})), _.take(n, _));
    }
    return _.mapa(function({idx, el}, {id, coord, occupant}){
      const num = id ?? idx;
      return {num, el, coord, occupant};
    }, sized(lis, size), sized(wanted, size));
  }
}

$.sub($state, function(state){
  const {level, phase, occupants, energy, assigned, actions, choices, source, dests, permalink} = state;
  const hero = _.first(occupants);
  const forced = _.includes(options, "forcing") && _.count(actions) === 1 ? _.first(actions) : null;
  const {abilities} = hero;
  const allocated = _.mapa(function(el, face, skill){
    return {el, face, skill};
  }, dom.sel("li", els.energy), _.concat(energy, _.repeat(3, null)), _.concat(assigned, _.repeat(3, "unassigned")));
  place(els.source, source);
  placeAll(els.dests, dests)
  dom.attr(document.body, "data-phase", phase);
  $.each(function({el, face, skill}){
    dom.attr(el, "data-face", face);
    dom.attr(el, "data-skill", skill);
  }, allocated);
  const rolled = !!_.detect(function({face}){
    return face
  }, allocated);
  dom.attr(document.body, "data-rolled", rolled);
  dom.text(dom.sel1("#choices"), o.listChoices(choices));
  $.each(function(skill){
    const face = _.get(abilities, skill);
    dom.attr(dom.sel1(`#abilities [data-skill='${skill}']`), "data-face", face);
  }, o.skills);
  dom.attr(els.dungeon, "data-level", level);
  dom.html(els.level, a({href: permalink}, level));
  dom.text(els.phase, phase);

  _.chain(state, reconciledOccupants(els.occupants), $.each(function({num, el, coord, occupant}){
    if (occupant) {
      const {health} = occupant;
      const [row, col] = coord;
      const type = num == 0 ? "hero" : "monster";
      const tgt = el ?? die({"data-type": type});
      dom.attr(tgt, "data-num", num, "data-face", health, "data-health", health, "data-row", row, "data-col", col);
      if (!el) {
        dom.append(els.occupants, tgt);
      }
    } else {
      _.maybe(els.occupants, dom.sel1(`li[data-num='${num}']`, _), dom.remove);
    }
  }, _));
  if (forced && dom.hasClass(document.body, "ready")) {
    setTimeout(function(){
      $.swap($state, o.act(forced));
    }, 750);
  }
});

function keycombo(e){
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
  }, [], _), _.join("+", _), _.replace(_, "Arrow", ""), _.lowerCase)
}

$.on(document, "keydown", function(e){
  const combo = keycombo(e);
  const state = _.deref($state);
  const {choices, actions} = state;
  const choice = _.detectIndex(function(choice){
    const {key} = choice || {key: null};
    return key == combo;
  }, choices);
  choice && e.preventDefault();
  _.maybe(choice, _.get(actions, _), o.act, $.swap($state, _));
});

reg({ $state, o });
cmd();
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 6}}));
$.swap($state, o.act({type: "move", details: {source: [4, 0], offset: [0, 1], speed: 2}}));
$.swap($state, o.act({type: "move", details: {source: [4, 1], offset: [0, 1], speed: 2}}));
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
$.swap($state, o.act({type: "move", details: {source: [4, 4], offset: [-1, 0], speed: 2}}));
$.swap($state, o.act({type: "pass"}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 2, source: [0, 2], dest: [1, 3]}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [1, 0], dest: [2, 1]}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {source: [3, 4], offset: [-1, 0], speed: 2}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 2}}));
$.swap($state, o.act({type: "move", details: {source: [2, 4], offset: [1, 0], speed: 2}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 2, source: [1, 3], dest: [1, 4]}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [2, 1], dest: [3, 2]}}));
$.swap($state, o.act({type: "attack", details: {attackers: [2], defender: 0}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {source: [3, 4], offset: [-1, 0], speed: 2}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 2}}));
$.swap($state, o.act({type: "pass"}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [3, 2], dest: [1, 2]}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {source: [2, 4], offset: [-1, -1], speed: 3}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 1}}));
$.swap($state, o.act({type: "pass"}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [1, 2], dest: [1, 1]}}));
$.swap($state, o.act({type: "attack", details: {attackers: [1], defender: 0}}));
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 6}}));
$.swap($state, o.act({type: "move", details: {source: [1, 3], offset: [0, -1], speed: 2}}));
$.swap($state, o.act({type: "attack", details: {attackers: [0], defender: 1}}));
$.swap($state, o.act({type: "heal"}));

dom.addClass(document.body, "ready");
