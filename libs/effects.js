import _ from "./atomic_/core.js";

export function rolling(...dice){
  let rolls = _.cycle(dice);
  return function(){
    const roll = _.first(rolls);
    rolls = _.rest(rolls);
    return roll;
  }
}

export function die(sides = 6, seed = null){
  const luck = seed ? _.chance(seed) : Math;
  const {random} = luck;
  return function(){
    return _.randInt(random, sides) + 1;
  }
}

export function roll(die, n = 3){
  let rolls = _.repeatedly(die);
  return function(){
    rolls = _.chain(rolls, _.drop(n, _)); //set up roll
    return _.chain(rolls, _.take(n, _), _.toArray);
  }
}
