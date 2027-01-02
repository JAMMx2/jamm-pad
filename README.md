# JAMM Pad

A free drawing and comics app for anyone with a tablet, a phone or an old laptop. It runs in the web browser. No account, no ads, nothing to buy.

**[Open JAMM Pad](https://jammx2.github.io/jamm-pad/)**

![JAMM Pad with a sample ink drawing open](docs/draw.webp)

## What you can do

- **Draw with 24 brushes.** Pens, ink brushes, pencils, markers, airbrushes, spray paint, chalk and erasers. Apple Pencil and S Pen pressure works. With a finger or a plain stylus, slow strokes are heavy and fast strokes are light.
- **Build your own brushes.** Change grain, bristles, taper, scatter, pressure and more, watch the stroke update, then save the brush as a file and send it to a friend.
- **Make comics.** Start from a panel layout and your ink stays inside the panel. Add speech, thought, shout, whisper and caption bubbles, drag the tails, and tap one later to change the words.
- **Animate.** Add frames, see a ghost of the last one, play it, and save a GIF or a sprite sheet.
- **Work in layers** with 16 blend modes, opacity and undo.
- **Select and move** with a box, a lasso or a magic wand. Copy, cut, paste, size, turn and flip. Brushes stay inside a selection.
- **Draw over a background**, or put any picture or color behind your page or behind the whole app.

![The brush tuning panel](docs/brush.webp)

![Speech bubbles on the sample drawing](docs/bubbles.webp)

## Saving

- JAMM Pad saves by itself on your device while you draw. **New page** lists your last eight drawings.
- **Save, Save drawing** makes a `.jam` file with every layer and frame. Keep these. Clearing your browser wipes the automatic saves.
- **Save picture** makes a PNG you can post.

Drawings from the older JAMM Pad still open. They are listed under **New page**, and old `.jam` files open from **Save, Open a file**.

## Put it on your home screen

Open the link above, then:

- **iPad or iPhone:** in Safari, tap Share, then **Add to Home Screen**.
- **Android or Samsung:** open the browser menu, then **Add to Home screen** or **Install**.

After that it opens like an app and works with no internet.

## Keys

| Key | Does | Key | Does |
|---|---|---|---|
| B | Draw | M, Q, W | Box, lasso, wand |
| F | Fill | T | Text and bubbles |
| I | Pick a color | L, U, O | Line, box, oval |
| H | Move the page | [ and ] | Smaller, bigger brush |
| , and . | Last, next frame | Space | Play |
| Ctrl Z, Ctrl Y | Undo, redo | Ctrl C, X, V | Copy, cut, paste |

On a touch screen, two fingers zoom and move the page, a two-finger tap undoes, and a three-finger tap redoes. A game controller works too: left stick moves, A draws, B undoes.

## Privacy

Your art never leaves your device. There is no server, no tracking and no sign-up, and the page's own security policy blocks it from contacting any other site.

## Found a problem?

[Open an issue](https://github.com/JAMMx2/jamm-pad/issues) and say what device and browser you were on.

## For developers

The app is one file, [`index.html`](index.html). The brushes run on a small engine written in [Blood](https://github.com/anomalyco/blood) and compiled to WebAssembly. Its source is in [`engine/`](engine). The compiled file is inside `index.html`, so you only need Blood to change the brushes.

```
cd engine && blood build jamm.engine.root -o engine.wasm --cdylib --target wasm32-unknown-unknown
python3 tests/test_app.py
```

Built with Blood 0.0.30. Blood is early and changes often, so use that version.

Another program can draw too. From the page's console or a browser script:

```js
jamm.run([
  { do: "brush", use: "Brush pen", size: 30 },
  { do: "color", hex: "#1b181c" },
  { do: "stroke", points: [[120, 300, 0.2], [300, 240, 0.9], [520, 310, 0.1]] },
  { do: "text", kind: "speech", text: "We're late.", at: [700, 200] },
  { do: "frame", copy: true }
]);
```

The third number in a point is pressure, from 0 to 1.

## License and credits

The code is MIT, by Christopher Moore. Libre Franklin, Bangers and Comic Neue are under the SIL Open Font License and Syncopate is under Apache 2.0, with licenses in [`font-licenses/`](font-licenses). The dark water background image is not covered by the MIT license.

The sample drawing and backgrounds are public-domain prints, free to reuse: Tsukioka Yoshitoshi, *Horse and Rider*, *Illustration of a Large French Port Trading with Many Nations* and *Warrior Looks at Passing Steamship*, Kobayashi Kiyochika, *Fireworks at Ikenohata*, and Utagawa Yoshifusa, *Kiyomori's Visit to Nunobiki Waterfall*, from The Metropolitan Museum of Art. Tsukioka Yoshitoshi, *Fujiwara no Yasumasa Playing His Flute in the Moonlight*, from the Art Institute of Chicago.
