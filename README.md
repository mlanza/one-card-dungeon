# One Card Dungeon

A browser-based implementation of [One Card Dungeon](https://boardgamegeek.com/boardgame/319263/one-card-dungeon), built to demonstrate the **functional core, imperative shell** pattern employed by [Atomic](https://github.com/mlanza/atomic).

![One Card Dungeon](./media/banner.webp)

Read [the rules](./OCD_rules_ENG.pdf)

Review [purchase options](https://boardgamegeek.com/boardgame/319263/one-card-dungeon/marketplace/stores).

## Design Notes

* Keyboard-driven UI. Desktop browser assumed.
  The layout is not responsive.

* Built-in **undo/redo** via CTRL+Z and CTRL+Y.
  Play nice.

* Employ pseudo-random number generator via (e.g. `?seed=67`).
  Useful to hand several human players the same sequence of luck.

* Character class variants are not implemented.
  Maybe one day.

* Includes the **Game Save Pad** mechanic.
  Click the level link to get a permalink and resume from the start of the furthest level reached.

* The domain logic is written as a **pure functional core**, with orchestration layered on afterward.

* It exists for educational purposes to demonstrate the approach.

* Roughly 90% hand-written.
  The remaining 10% was delegated to an agent.

* The most serious challenge, even with AI assistance, was devising a clean and intelligible line of sight algorithm.
  That bit remains… debatable.

* Monster movement was a bit finicky too.

### Notes on a Functional Bias

FP has been a game changer for how I write code. I'm eager to evangelize to whoever has not experienced how it makes programming fun.

I start with simulation. It means I'm focused on the core domain logic, what is effectively the most important part of any software product.  All of software begins in `main.js` with an atom seeded with some initial, usually configured state.

```js
const $state = $.atom(init(1));
```

It doesn't much matter what helper initially forms that initial state, it will often evolve as things develop.  It just acknowledges that all things need to spring into existence before they can be manipulated.

The atom gets updated line by line with swaps:

```js
$.swap($state, o.allotEnergy(eff.rolling(4, 5, 6)));
```
That requires writing `allotEnergy`  in [ocd.js](./ocd.js), the functional core.  This is how the domain logic is first conceived.  Then it grows organically, to allow the story to develop.  Next comes `assignEnergy`.

```js
$.swap($state, o.assignEnergy("speed"));
$.swap($state, o.assignEnergy("attack"));
$.swap($state, o.assignEnergy("defense"));
```

And so on:

```js
$.swap($state, o.move({offset: [0, 1], speed: 2}))
$.swap($state, o.move({offset: [0, 1], speed: 2}))
$.swap($state, o.monsterMove({occupant: 2, source: [2, 4], dest: [3, 2]}));
$.swap($state, o.monsterMove({occupant: 1, source: [0, 3], dest: [2, 4]}));
$.swap($state, o.monsterAttack({attackers: [2], defender: 0}));
```

All the while, just enough is added to the core to allows the next scene in the performance to come into being.  In this way, the scaffolding is minimal.  The verbs materialize just in time for the tale to be told.

What this all means is I'm fruitful immediately: session one.  That's not to say I won't haven't given some thought to design, but I feel progress being made right out of the gate.

I sometimes later pivot away from exposing the commands driving transitions to using something more akin to event sourcing.  I've used lots of varitions, but the idea remains.  Instead of telling the story directly with verbs, I create generic verbs and reorient the original verbs as data describing the changes.  Once you're used to it, it's a small pivot to make, a layer of indirection which for a little added complexity has its own unique benefits.  It's not necessary, but often useful.  It's a small evolution of the prior form:

```js
$.swap($state, o.act({type: "allot-energy", details: {rolling: [4,5,6]}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "speed", die: 4}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "attack", die: 5}}));
$.swap($state, o.act({type: "assign-energy", details: {attribute: "defense", die: 6}}));
$.swap($state, o.act({type: "move", details: {source: [4, 0], offset: [0, 1], speed: 2}}));
$.swap($state, o.act({type: "move", details: {source: [4, 1], offset: [0, 1], speed: 2}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 2, source: [2, 4], dest: [3, 2]}}));
$.swap($state, o.act({type: "monster-move", details: {occupant: 1, source: [0, 3], dest: [2, 4]}}));
$.swap($state, o.act({type: "attack", details: {attackers: [2], defender: 0}}));
```

All the while these swaps are happending the register monitoring offered by this line

```js
reg({ $state, o });
```

means that every single swap projects an update to the console for your immediate inspection. I liken that signal to a movie reel because each frame's data model tells the same cumulative story.  And each is concrete and unchanging, like a physical frame in that reel.

Once you realize that these verbs both compose and pipeline you find you can form your data in compound, transaction-like statements.  This means you write whatever frame your reel demands.

Are you seeing this? Cheap tests similar to the what appears in [scenarios.js](./tests/scenarios.js).

```js
const state = _.chain(
  init(),
  o.allotEnergy(eff.rolling(4, 5, 6)),
  o.assignEnergy("speed"),
  o.assignEnergy("attack"),
  o.assignEnergy("defense"),
  o.move({offset: [0, 1], speed: 2}),
  o.move({offset: [0, 1], speed: 2}),
  o.monsterMove({occupant: 2, source: [2, 4], dest: [3, 2]}),
  o.monsterMove({occupant: 1, source: [0, 3], dest: [2, 4]}),
  o.monsterAttack({attackers: [2], defender: 0}));
```

Going further.  How hard is it to write undo/redo outside the functional paradigm?  In the land of purity this is [a trivial few lines of code](https://github.com/mlanza/one-card-dungeon/commit/35633d02d0b1b30b4a8d1ffee5828ffd17ae0dea).

FP segregates you from all of the messy harms of the side-effecting world.  Things like time and sequencing are separate concern and now relegated to the orchestration layer.

I could go on and on.  There a certain kind of Nirvana you miss out on when you've not learned to tease side effects out of your domain logic.

### A Useful Lesson

Early in this project, the dungeon state *was* the interface. Before any UI existed, the game ran frame by frame in the console[^1], and the only way to understand what was happening was to read the data itself. So the model was shaped to be immediately legible: a grid that looked like a dungeon, with occupants living neatly inside it.

That approach worked—right up until it didn’t.

Late in the project, it became useful to keep dead occupants in the world state. The model, built around a grid with a single occupant per coordinate, didn’t allow two entities to share a space. Wanting to preserve the monster’s death location for UI reasons, the workaround was to move the coordinates onto the occupant itself. It functioned. It also felt like a patch—because it was.

The original assumption was simple: dead things would be removed. So the model never had to answer the question of coexistence. Avoiding a deeper refactor meant bending the data instead of letting it describe the world honestly.

In hindsight, the better approach would have been to model occupants and obstacles purely by coordinates from the start, independent of any grid-shaped representation. The grid is a *view*. It can always be derived. That derivation is trivial. The constraints it imposes are not.

The takeaway is straightforward. Don’t start by asking what’s easiest for humans to read. Start with what the system needs to express. If you want something pretty to look at later, write a signal that renders it. The model shouldn’t pay rent for the UI.

[^1]: Play the game [from this link](https://mlanza.com/one-card-dungeon/?monitor=*) to reveal the console messages.

## Credits

* Game design by **Barny Skinner**
* Card art by **Marco Salogni**
* Dice art by [Vircon32](https://opengameart.org/content/pixel-art-dice-faces)

## License

[MIT](./LICENSE.md)
