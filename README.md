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

Functional programming has completely changed how I write code, and I'd love to share what makes it so enjoyable. If you haven't experienced this approach yet, I hope this gives you a sense of the fun and clarity it can bring to development.

My process always starts with simulation. I focus on the core domain logic first—the heart of any software product. Everything begins in `main.js` with an atom seeded with some initial state:

```js
const $state = $.atom(init(1));
```

The exact form of that initial state doesn't matter much at the beginning; it evolves naturally as development progresses. The important thing is that everything needs a starting point before it can be manipulated.

From there, the atom updates step by step with swaps:

```js
$.swap($state, o.allotEnergy(eff.rolling(4, 5, 6)));
```

This means I need to write `allotEnergy` in [ocd.js](./ocd.js)—the functional core[^1]. The domain logic takes shape this way, growing organically as the story unfolds. Next comes `assignEnergy`:

```js
$.swap($state, o.assignEnergy("speed"));
$.swap($state, o.assignEnergy("attack"));
$.swap($state, o.assignEnergy("defense"));
```

And the pattern continues:

```js
$.swap($state, o.move({offset: [0, 1], speed: 2}))
$.swap($state, o.move({offset: [0, 1], speed: 2}))
$.swap($state, o.monsterMove({occupant: 2, source: [2, 4], dest: [3, 2]}));
$.swap($state, o.monsterMove({occupant: 1, source: [0, 3], dest: [2, 4]}));
$.swap($state, o.monsterAttack({attackers: [2], defender: 0}));
```

Throughout this process, I add just enough to the core to enable the next scene in the story. The scaffolding stays minimal, with each verb appearing exactly when needed. This approach means I'm productive from day one—making tangible progress right from the start, even while the overall design continues to take shape.

Sometimes, and usually much later, I bend the approach toward event sourcing. The idea is to create generic verbs and treat the original actions as data describing changes. It's a small pivot once you're used to it—a layer of indirection that adds a bit of complexity but brings its own benefits. Here's how that looks:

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

While swaps are happening, this line helps with monitoring:

```js
reg({ $state, o });
```

It projects every update to the console for immediate inspection. I think of this signal like a movie reel—each frame's data model tells the cumulative story, and each frame remains concrete and unchanging, just like a physical frame of film.

Once you discover that these verbs compose and pipeline, you can create compound, transaction-like statements. This means you can write whatever frame your story demands, leading to fully-coreographed moments like those in [scenarios.js](./tests/scenarios.js):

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

And here's a practical benefit: think about how hard undo/redo can be in traditional programming. In this functional approach, it's [a trivial few lines of code](https://github.com/mlanza/one-card-dungeon/commit/35633d02d0b1b30b4a8d1ffee5828ffd17ae0dea).

Functional programming separates you from the messy world of side effects. Concerns like time and sequencing become separate responsibilities, relegated to the orchestration layer. There's a certain kind of clarity and peace that comes when you learn to tease side effects out of your domain logic—and one I hope you get to experience.

### A Useful Lesson

Early in this project, the dungeon state *was* the interface. Before any UI existed, the game ran frame by frame in the console[^2], and the only way to understand what was happening was to read the data itself. So the model was shaped to be immediately legible: a grid that looked like a dungeon, with occupants living neatly inside it.

That approach worked—right up until it didn’t.

Late in the project, it became useful to keep dead occupants in the world state. The model, built around a grid with a single occupant per coordinate, didn’t allow two entities to share a space. Wanting to preserve the monster’s death location for UI reasons, the workaround was to move the coordinates onto the occupant itself. It functioned. It also felt like a patch—because it was.

The original assumption was simple: dead things would be removed. So the model never had to answer the question of coexistence. Avoiding a deeper refactor meant bending the data instead of letting it describe the world honestly.

In hindsight, the better approach would have been to model occupants and obstacles purely by coordinates from the start, independent of any grid-shaped representation. The grid is a *view*. It can always be derived. That derivation is trivial. The constraints it imposes are not.

The takeaway is straightforward. Don’t start by asking what’s easiest for humans to read. Start with what the system needs to express. If you want something pretty to look at later, write a signal that renders it. The model shouldn’t pay rent for the UI.

[^1]: Randomness is itself impure and needs to managed as an effect.  You can't tell a story with frames which aren't fixed.
[^2]: Play the game [from this link](https://mlanza.com/one-card-dungeon/?monitor=*) to reveal the console messages.

## Credits

* Game design by **Barny Skinner**
* Card art by **Marco Salogni**
* Dice art by [Vircon32](https://opengameart.org/content/pixel-art-dice-faces)

## License

[MIT](./LICENSE.md)
