# Making your own animated scene

Use this when no built-in scene shows the idea: securities and cash swapping, a message travelling through a network, a vault opening. Start by copying the nearer example:

- `scenes/swap.js`: 2D, two parties exchange shares and cash at the same moment.
- `scenes/rings3d.js`: 3D with three.js, two half-rings that lock or miss.

Keep scenes for real work in `private/scenes/`.

```json
{"type": "custom", "module": "private/scenes/vault.js", "title": "Where assets sleep",
 "items": ["door", "gold", "locked"], "data": {"client": "Client A"},
 "narration": ["The door opens. The gold goes in. And it is locked."]}
```

`items` are not drawn for you. Each one is matched to the phrase that mentions it, and `sc.when(0)`, `sc.when(1)`... give those moments in seconds. `data` is yours.

## 2D
```js
Kit.scene("vault", {                       // must be the file's name
  build(sc, s, body) {                     // make the HTML once
    const door = Kit.el(body, "div", "panel fit", s.data.client);
    Kit.enter(door, sc.when(0));           // comes in the way the style moves
  },
  after(sc, s, body) {                     // sizes are final: measure, draw lines, register movement
    const layer = Kit.wires(body);
    sc.act(t => { /* t = film time in seconds; set styles here */ });
  },
});
```

| Helper | Does |
|---|---|
| `Kit.el(parent, tag, className, text)`, `Kit.svg(parent, tag, attributes, text)` | Make an element |
| `Kit.enter(node, at, {x, y, z, s, r, o, wipe, dur, ease})`, `Kit.leave(...)` | Bring in or take out. Left out, the style decides |
| `Kit.seg(t, at, duration, ease)` | 0 before, 1 after, eased between. Eases: `linear out expo io back step` |
| `Kit.lerp(a, b, k)`, `Kit.clamp(v, lo, hi)`, `Kit.hash(n)` | Mix, limit, repeatable "random" |
| `Kit.wire(sc, layer, path, at, {color, dots, arrow})` | A line that draws itself, then carries dots |
| `Kit.count(sc, node, value, at, {unit, prefix})` | A number that counts up |
| `Kit.words(sc, node, text, at)` | Words arriving one by one |
| `Kit.box(node, body)` | Position and size: `x y w h cx cy r b` |
| `Kit.C`, `Kit.tall`, `Kit.D` | Colours (`accent accent2 warn ink soft card bg1 bg2`), is it a reel, all data |

Ready-made classes that every style already draws its own way: `panel`, `item`, `node`, `pill`, `leaf`, `ask`, `verdict`, `lab`, `sub`. Add `fit` to anything holding text so it takes part in the size check. Use `body.classList.add("space")` when you place things by hand.

## 3D
```js
const { THREE, stage, matter, mesh, tag, place, aim, add } = Kit.three;
add("vault", (sc, s, body) => {
  const world = stage();                   // lights, soft shadow, reflections
  const cube = mesh(world, new THREE.BoxGeometry(1, 1, 1), matter(Kit.C.accent), 0, .5, 0);
  const label = tag(body, "Client A", "10,000 shares");
  return { scene: world, draw(t) {
    aim(Math.sin(t * .1) * 2, 3, 12, 0, 1.5, 0);          // camera x y z, looking at x y z
    cube.position.y = .5 + (1 - Kit.seg(t, sc.when(0), .7)) * 5;
    place(body, label, 0, -.4, 1, Kit.seg(t, sc.when(0), .3)); // text stays sharp HTML
  } };
});
```
The file must contain the words `Kit.three`, which is how the kit knows to load three.js.

Keep the subject between y 0 and 4.5 and it clears the title and captions. Reels need the camera further back (`Kit.tall ? 17 : 14`). Move the camera slowly, one direction in each scene.

## Rules that keep a film correct
Frames are filmed out of order by several browsers at once, so:
1. Work everything out from `t`. Never add to a value from the last frame.
2. No `Date.now()`, `Math.random()`, `setTimeout`, `requestAnimationFrame`, CSS transitions or animations.
3. No web addresses: fonts, pictures and libraries must be files in this folder.
4. A picture can be embedded as a `data:` address in `data`. Check you may use it.

Then `python kit.py frames FILE` and look. The checker finds text that is cut off or overlapping. It cannot see 3D shapes, so check by eye that none sits behind text.
