import _ from "./libs/atomic_/core.js";
import $ from "./libs/atomic_/shell.js";
import dom from "./libs/atomic_/dom.js";
import { reg } from "./libs/cmd.js";
import * as o from "./ocd.js";
import * as eff from "./libs/effects.js";
import * as s from "./tests/scenarios.js";

const die = dom.tag("li", {class: "die"});
const li = dom.tag("li");
const a = dom.tag("a");

function elements(){
  const occupants = dom.sel1("#occupants");
  const dungeon = dom.sel1("#dungeon");
  const energy = dom.sel1("#energy");
  const source = dom.sel1("#source");
  const dests = dom.sel1("#dests");
  const sceptre = dom.sel1("#sceptre");
  const level = dom.sel1("[data-what='level']");
  const phase = dom.sel1("[data-what='phase']");
  const speed = dom.sel1("[data-what='speed']");
  const attack = dom.sel1("[data-what='attack']");
  return {level, phase, speed, attack, dungeon, occupants, energy, source, dests, sceptre};
}

function config(){
  const params = new URLSearchParams(location.search)
  const options = params.get('options')?.split(",")
  const monitored = !!_.chain(params.get('monitor')?.split(","), _.compact, _.blot);
  const level = _.maybe(params.get("level"), _.blot, parseInt) || 1;
  const seed = _.maybe(params.get("seed"), _.blot, parseInt);
  const scenario = params.get("scenario");
  const skin = params.get("skin") === "orig" ? "orig" : params.get("skin") === "alt" ? "alt" : "delve";  // card skin: delve (Sandy/Slate PNGs) by default, alt (previous replacement PNGs) via ?skin=alt, orig (original webp art) via ?skin=orig
  const abilities = _.chain(o.skills, _.reduce(function(memo, key){
    const value = _.maybe(params.get(key), _.blot, parseInt);
    return _.isNil(value) ? memo : _.assoc(memo, key, value);
  }, {}, _), _.blot);
  const hero = abilities ? o.hero(abilities) : o.hero();
  const dice = eff.roll(eff.die(6, seed));
  const init = scenario ? s.scenario(scenario) : o.level(level, hero, {dice});
  return {init, monitored, options, skin};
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
      const health = _.maybe(el, dom.attr(_, "data-health"), parseInt);
      return {num, el, coord, health, occupant};
    }, sized(lis, size), sized(wanted, size));
  }
}

const {options, monitored, level, skin, init} = config();
const els = elements();
const $state = _.chain(init, _.journal, $.atom);

$.sub($state, _.map(_.deref), function(state){
  const {level, phase, status, occupants, energy, assigned, actions, choices, sources, dests, permalink, sceptre} = state;
  const hero = _.first(occupants);
  const forced = _.includes(options, "forcing") && _.count(actions) === 1 ? _.first(actions) : null;
  const {abilities, speed, attack} = hero;
  const allocated = _.mapa(function(el, face, skill){
    return {el, face, skill};
  }, dom.sel("li", els.energy), _.concat(energy, _.repeat(3, null)), _.concat(assigned, _.repeat(3, "unassigned")));
  placeAll(els.dests, dests)
  dom.attr(els.sceptre, "data-row", _.get(sceptre, 0), "data-col", _.get(sceptre, 1));
  dom.attr(document.body, "data-sources", _.maybe(sources, _.join(" ", _)));
  dom.attr(document.body, "data-status", status);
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
  dom.attr(els.dungeon, "data-skin", skin);
  dom.html(els.level, a({href: permalink}, level));
  dom.text(els.phase, phase);
  dom.text(els.speed, speed);
  dom.text(els.attack, attack);
  _.chain(state, reconciledOccupants(els.occupants), $.each(function({num, el, coord, health, occupant}){
    if (occupant) {
      const [row, col] = coord;
      const type = num == 0 ? "hero" : "monster";
      const tgt = el ?? die({"data-type": type});
      dom.attr(tgt, "data-num", num, "data-face", occupant.health, "data-health", occupant.health, "data-row", row, "data-col", col);
      dom.toggleClass(tgt, "attacked", occupant.health < health);
      if (!el) {
        dom.text(tgt, num);
        dom.append(els.occupants, tgt);
      }
    } else {
      _.maybe(els.occupants, dom.sel1(`li[data-num='${num}']`, _), dom.remove);
    }
  }, _));
  if (forced && dom.hasClass(document.body, "ready")) {
    setTimeout(function(){
      $.swap($state, _.fmap(_, o.act(forced)));
    }, 750);
  }
});

$.on(document, "keydown", function(e){
  const combo = o.keycombo(e);
  const {choices, actions} = _.chain($state, _.deref, _.deref);
  const choice = _.detectIndex(function(choice){
    const {key} = choice || {key: null};
    return key == combo;
  }, choices);
  choice && e.preventDefault();
  const nav = {
    "ctrl+z": _.undo,
    "ctrl+y": _.redo
  };
  _.maybe(combo,
    _.get(nav, _),
    $.swap($state, _)) ||
    _.maybe(choice,
      _.get(actions, _),
      o.act,
      f => $.swap($state, _.fmap(_, f)));
});

reg({ $state, o });

dom.toggleClass(document.body, "abrupt", _.includes(options, "abrupt") || monitored);
dom.addClass(document.body, "ready");
