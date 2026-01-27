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

### Lesson Learned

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
