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

* Includes the **Game Save Pad** mechanic.
  Click the level link to get a permalink and resume from the start of the furthest level reached.

* The domain logic is written as a **pure functional core**, with orchestration layered on afterward.

* It exists for educational purposes to demonstrate the approach.

* Roughly 90% hand-written.
  The remaining 10% was delegated to an agent.

* The most serious challenge, even with AI assistance, was devising a clean and intelligible line of sight algorithm.
  That bit remains… debatable.

* Monster movement was a bit finicky too. And it gets handled even if the only choice is to stay.  In practice, skipping the choice was confusing.

### Conjuring Realities

Functional programming has given me a way to build software that feels less like writing instructions and more like learning to conjure realities. I'd love to share what this looks like in practice, and why it brings such clarity to development.

My process always starts with simulation. I focus on the core domain logic first—the heart of any software product. Everything begins in `main.js` with an atom seeded with some initial state[^1]:

```js
const $state = $.atom(init(1));
```

This isn't just initialization; it's the moment of creation, the first frame in our movie reel. From here, [main.js](./main.js) becomes the conductor, but all the real magic happens in [ocd.js](./ocd.js)—the pure functional core where the domain logic lives. This two-file separation means side effects are quarantined in `main.js` while `ocd.js` remains pristine, focused solely on transforming data. What I'm really building here is a spellbook—each verb is an incantation that can conjure specific moments of the game into existence.

From there, the atom updates step by step with swaps:

```js
$.swap($state, o.allotEnergy(eff.rolling(4, 5, 6)));
```

Each swap is adding a new verb to our spellbook[^2]. I'm building a vocabulary that can shape this little universe, one incantation at a time. The domain logic takes shape organically as the story unfolds. Next comes `assignEnergy`:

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

Throughout this process, I add just enough to the core to enable the next scene in the story. The scaffolding stays minimal, with each verb appearing exactly when needed. This approach means I'm productive from day one—making tangible progress right from the start, even while the overall design continues to take shape. Notice what this means: I can [conjure](https://mlanza.com/one-card-dungeon/?scenario=A) [literally](https://mlanza.com/one-card-dungeon/?scenario=B) [any](https://mlanza.com/one-card-dungeon/?scenario=C) [valid](https://mlanza.com/one-card-dungeon/?scenario=D) [game](https://mlanza.com/one-card-dungeon/?scenario=E) [state](https://mlanza.com/one-card-dungeon/?scenario=F) just by describing its history. Want to see what happens when three monsters surround the player? [Conjure it into being](https://mlanza.com/one-card-dungeon/?scenario=G)!

Sometimes, and usually much later, I bend the approach toward event sourcing. The idea is to create generic verbs and treat the original actions as data describing changes. This is exactly how databases achieve immortality—through write-ahead logs that capture every discrete change. We're doing the same thing for our application state. It's a small pivot once you're used to it—a layer of indirection that adds a bit of complexity but brings its own benefits. Here's what that might look like:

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

This is where the real magic happens. I can introspect these realities down to the atom level, watching how the material is shaped every step of the way. Effectually, since I understand my data model and what I'm aiming to do, I am comparing frames to identify the very moment things turn wrong. This makes locating the faulty logic a breeze. I look to the verbs in scope and locate the one responsible for the misstep.

These verbs compose and pipeline and can be used to write compound, transaction-like statements. They're a vocabulary for capturing moments in time and a perfect foundation for incrementally developing user stories or for specifying tests:

```js
const state = _.chain(
  init(1),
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

This is what makes this approach so liberating. I'm not just coding—I'm writing the laws of physics for my own little universe[^3], with the power to summon any configuration I can describe. Because I can conjure moments into existence, I can readily replay any particular clip in my reel. This transparency is unmatched in less structured environments where side effects and transitions are intertwined and unmanaged.

Take undo/redo as an example. Due to the nature of this approach, it costs just [a few lines of code](https://github.com/mlanza/one-card-dungeon/commit/35633d02d0b1b30b4a8d1ffee5828ffd17ae0dea).

Functional programming separates you from the messy world of side effects. In this architecture, concerns like time and sequencing live in `main.js` while `ocd.js` remains pure, focused solely on the domain logic. There's a certain kind of clarity and liberation that comes when you learn to tease side effects out of your domain logic—and one I hope you get to experience.

### A Useful Lesson

Early in this project, the dungeon state *was* the interface. Before any UI existed, the game ran frame by frame in the console[^4], and the only way to understand what was happening was to read the data itself. So the model was shaped to be immediately legible: a grid that looked like a dungeon, with occupants living neatly inside it.

That approach worked—right up until it didn’t.

Late in the project, it became useful to keep dead occupants in the world state. The model, built around a grid with a single occupant per coordinate, didn’t allow two entities to share a space. Wanting to preserve the monster’s death location for UI reasons, the workaround was to move the coordinates onto the occupant itself. It functioned. It also felt like a patch—because it was.

The original assumption was simple: dead things would be removed. So the model never had to answer the question of coexistence. Avoiding a deeper refactor meant bending the data instead of letting it describe the world honestly.

In hindsight, the better approach would have been to model occupants and obstacles purely by coordinates from the start, independent of any grid-shaped representation. The grid is a *view*. It can always be derived. That derivation is trivial. The constraints it imposes are not.

The takeaway is straightforward. Don’t start by asking what’s easiest for humans to read. Start with what the system needs to express. If you want something pretty to look at later, write a signal that renders it. The model shouldn’t pay rent for the UI.

[^1]: We're skipping the details of the function providing the initial world state.  It's a moving target and one that evolves during development.
[^2]: Randomness is itself impure and needs to managed as an effect.  You can't tell a predetermined story without determinism.
[^3]: I demo the approach with games to keep things fun. I use the same principles professionally in shop code I'm not privileged to share.
[^4]: Play the game [from this link](https://mlanza.com/one-card-dungeon/?monitor=*) to reveal the console messages.

## Credits

* Published by [Little Rocket Games](https://www.littlerocketgames.com)
* Designed by **Barny Skinner**
* Illustrated by **Marco Salogni**
* Dice by [Vircon32](https://opengameart.org/content/pixel-art-dice-faces)

## License

[MIT](./LICENSE.md)
