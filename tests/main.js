//import { assert, assertEquals } from "jsr:@std/assert";
import _ from "../libs/atomic_/core.js";
import $ from "../libs/atomic_/shell.js";
import * as eff from "../libs/effects.js";
import * as o from "../ocd.js";
import {scenario} from "./scenarios.js";

Deno.test("path", function(){
  _.chain(
    scenario("A"),
    o.track(1),
    console.log);
});

false && Deno.test("Situate monsters for movement", function(){
  _.chain(scenario("A"), console.log);
});
