# One Card Dungeon

A browser-based implementation of [One Card Dungeon](https://boardgamegeek.com/boardgame/319263/one-card-dungeon), built to demonstrate the **functional core, imperative shell** pattern employed by [Atomic](https://github.com/mlanza/atomic).

![One Card Dungeon](./media/banner.webp)

Read [the rules](./OCD_rules_ENG.pdf)

Review [purchase options](https://boardgamegeek.com/boardgame/319263/one-card-dungeon/marketplace/stores).

## Design Notes

* Keyboard-driven UI. Desktop browser assumed.
  The layout is not responsive.

* Unadvertised **undo/redo** via CTRL+Z and CTRL+Y.
  Play nice.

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

## Credits

* Game design by **Barny Skinner**
* Card art by **Marco Salogni**
* Dice art by [Vircon32](https://opengameart.org/content/pixel-art-dice-faces)

## License

[MIT](./LICENSE.md)
