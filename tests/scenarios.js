import _ from "../libs/atomic_/core.js";
import * as eff from "../libs/effects.js";
import * as o from "../ocd.js";

export function scenario(which) {
  switch (which) {
    case "A": { //for monster selection
      const rolled = [6, 6, 6];
      const dice = eff.roll(eff.rolling(...rolled));
      return _.chain(
        o.level(1, o.hero(), {dice}),
        o.teleport(0, [2, 2]),
        o.teleport(1, [2, 0]),
        o.teleport(2, [2, 4]),
        o.energizing(...rolled),
        o.act({type: "pass"})
      );
    }

    case "A1": {
      return _.chain(
        scenario("A"),
        o.act({type: "monster-select", details: {occupant: 1}})
      );
    }

    case "A1a": {
      return _.chain(
        scenario("A"),
        o.act(
          {type: "monster-select", details: {occupant: 1}},
          {type: "monster-move", details: {occupant: 1, source: [2, 0], dest: [0, 0]}}
        )
      );
    }

    case "A2": {
      return _.chain(
        scenario("A"),
        o.act({type: "monster-select", details: {occupant: 2}})
      );
    }

    case "B": { //for choosing from multiple defenders
      const dice = eff.roll(eff.rolling(4, 5, 6));
      return _.chain(
        o.level(2, o.hero(), {dice}),
        o.act(
          {type: "allot-energy", details: {rolling: [4, 5, 6]}},
          {type: "assign-energy", details: {attribute: "speed", die: 4}},
          {type: "assign-energy", details: {attribute: "attack", die: 5}},
          {type: "assign-energy", details: {attribute: "defense", die: 6}},
          {type: "move", details: {source: [4, 4], offset: [0, -1], speed: 2}},
          {type: "move", details: {source: [4, 3], offset: [-1, -1], speed: 3}},
          {type: "monster-select", details: {occupant: 1}},
          {type: "monster-move", details: {occupant: 1, source: [1, 0], dest: [1, 2]}},
          {type: "monster-move", details: {occupant: 2, source: [0, 2], dest: [1, 1]}},
          {type: "attack", details: {attackers: [1], defender: 0}},
          {type: "allot-energy", details: {rolling: [4,5,6]}},
          {type: "assign-energy", details: {attribute: "attack", die: 4}},
          {type: "assign-energy", details: {attribute: "defense", die: 5}},
          {type: "assign-energy", details: {attribute: "speed", die: 6}},
          {type: "move", details: {source: [3, 2], offset: [-1, -1], speed: 3}}
        )
      );
    }

    case "C": {
      const rolled = [6, 6, 6];
      const dice = eff.roll(eff.rolling(...rolled));
      return _.chain(
        o.level(1, o.hero(), {dice}),
        o.teleport(0, [3, 2]),
        o.teleport(1, [2, 1]),
        o.kill(2),
        o.energizing(...rolled),
        o.act({type: "pass"}),
        function(state){
          _.chain(state, o.track(1), console.log);
          return state;
        }
      );
    }

    case "D": {
      const rolled = [6, 6, 6];
      const dice = eff.roll(eff.rolling(...rolled));
      return _.chain(
        o.level(1, o.hero(), {dice}),
        o.teleport(0, [4, 2]),
        o.teleport(1, [3, 2]),
        o.teleport(2, [1, 1]),
        o.kill(2),
        o.energizing(...rolled),
        o.act({type: "pass"}),

        //o.act({type: "monster-move", details: {occupant: 2, source: [1, 1], dest: [3, 0]}}),
        function(state){
          _.chain(state, o.track(1), console.log);
          return state;
        }
      );
    }

    case "E": {
      const rolled = [6, 6, 6];
      const dice = eff.roll(eff.rolling(...rolled));
      return _.chain(
        o.level(1, o.hero(), {dice}),
        o.teleport(0, [4, 2]),
        o.teleport(1, [3, 2]),
        o.teleport(2, [2, 4]),
        o.energizing(...rolled),
        o.act({type: "pass"}),

        //o.act({type: "monster-move", details: {occupant: 2, source: [1, 1], dest: [3, 0]}}),
        function(state){
          _.chain(state, o.track(1), console.log);
          return state;
        }
      );
    }

    case "F": {
      const rolled = [6, 6, 6];
      const dice = eff.roll(eff.rolling(...rolled));
      return _.chain(
        o.level(2, o.hero(), {dice}),
        o.teleport(0, [2, 4]),
        o.teleport(1, [1, 2]),
        o.teleport(2, [0, 4]),
        o.energizing(...rolled),
        o.act({type: "pass"}),
        function(state){
          _.chain(state, o.track(1), console.log);
          return state;
        }
      );
    }

    case "G": {
      const rolled = [6, 6, 6];
      const dice = eff.roll(eff.rolling(...rolled));
      return _.chain(
        o.level(5, o.hero(), {dice}),
        o.teleport(0, [2, 2]),
        o.teleport(1, [1, 2]),
        o.teleport(2, [2, 1]),
        o.teleport(3, [3, 2]),
        o.energizing(...rolled),
        o.act({type: "pass"}),
        o.act({type: "monster-select", details: {occupant: 3}}),
        function(state){
          _.chain(state, o.track(3), console.log);
          return state;
        }
      );
    }

    case "H": {
      const rolled = [6, 6, 6];
      const dice = eff.roll(eff.rolling(...rolled));
      return _.chain(
        o.level(2, o.hero(), {dice}),
        o.teleport(1, [0, 4]),
        o.teleport(2, [1, 2]),
        o.teleport(0, [2, 4]),
        o.energizing(...rolled),
        o.act({type: "pass"}),
        o.act({type: "monster-move", details: {occupant: 1, source: [0, 4], dest: [0, 4]}}),
        function(state){
          _.chain(state, o.track(2), console.log);
          return state;
        }
      );
    }

  }
}
