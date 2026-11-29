# Agro Artificial Intelligence

Slides for the Integrationsseminar, as a web page.

| file | what it is |
|---|---|
| `deck.js` | the slides, one `rung({...})` per slide, in order. Edit here. |
| `index.html` | the engine: layout, ladder, footer, clip playback, print |
| `media/` | the clips (`.mp4`) and their print stills (`.jpg`, same name) |
| `tools/` | scripts that made our own clips (egg masks, milking hand, ...) |
| `SOURCES.md` | where every clip comes from and under what licence |
| `agrar.bib` | literature for the rungs |

## Edit a slide

Open `deck.js`, change a field, save, reload the page. The reload stays on the
slide you were on. A slide looks like this:

```js
rung({
  scale:  "6 cm",
  title:  "Egg",
  sub:    "Quality check",
  cap: `
    Cracked or intact

    A second paragraph
  `,
  clip:   "egg_quality.mp4",
  credit: "Footage: ZC-DINO-ER, github.com/tomorn112. Masks added with SAM 2.1.",
});
```

`cap` is the margin note, a text block between backticks: a blank line starts a
new paragraph, two blank lines make a wider gap, no quotes or commas inside;
`*word*` is the one red word (pick one seen in the picture), `**Lead.**` a white
lead-in, `$p_{99}$` inline maths. `eq` is a display equation (or a list of them)
written as LaTeX between m` and `, for example m`\hat y = \theta_0 + \theta_1 x`;
it is set in Pagella (`fonts/`), the free Palatino that `mathpazo` uses in the
beamer decks, so the maths looks like the other lecture slides. The reader in
`index.html` knows Greek, `_` `^`, `\sum_i`, `\argmin_\theta`, `\frac`, `\text`,
`\red`; an unknown command prints its name on the slide. The order of the calls
is the order of the slides. Put `//` in front of a
slide's lines to park it. The field list is at the top of `deck.js`. If the page
shows "deck.js has an error", the Chrome console (Alt+Cmd+J) names the line,
usually a missing comma or quote.

## Add a clip

```sh
ffmpeg -i source.mp4 -vf "scale=960:-2" -c:v libx264 -crf 30 -preset slow \
  -pix_fmt yuv420p -an -movflags +faststart media/<name>.mp4
ffmpeg -ss 5 -i media/<name>.mp4 -vframes 1 -q:v 4 media/<name>.jpg
```

Then `clip: "<name>.mp4"` in `deck.js`, and a row in `SOURCES.md`. No cropping:
CSS `object-fit:cover` fills the strip, so the clip keeps its own framing. The
`.jpg` is not optional: a `<video>` with no still prints as a black rectangle.

Clips come from the project's own published output, with four exceptions: Egg is
real footage with masks we added (`tools/mask_eggs.py`), Machine is our own hand
rendered from its CAD and simulation (`tools/milk_hand.py`), Farm is a mockup
chat with example numbers (`tools/farm_llm_clip.py`), and Orbit is our RPM render
above a root photo with our own mask (`tools/rpm_root_clip.py`).

## Present it

Open `index.html` in Chrome and press `f` for full screen.

- right arrow, down, space, click, `n` advance
- left arrow, up, `p` go back
- `Home` / `End` jump to the ends
- `#7` in the URL opens straight on that slide, counting from `#0`

The clip on the current slide plays and loops for one minute (`CLIP_MS`), then
stops on its current frame; going back to the slide plays it again. Clips on
other slides are paused.

## Export the PDF

From this folder:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --hide-scrollbars --no-pdf-header-footer \
  --virtual-time-budget=9000 \
  --print-to-pdf=agro_artificial_intelligence.pdf \
  "file://$PWD/index.html"
```

One page per slide, 16:9 to the pixel. Clips flatten to their still and the
regression plot prints finished.

Three things in the print stylesheet are load-bearing and were each found the
hard way:

- **`transform:none !important` on the stage.** `fit()` sets an inline
  `transform:scale()` so the deck fits the window. An inline style beats a
  stylesheet, so without `!important` the export inherits whatever the headless
  window happened to be: an 800x600 window printed every slide at half size,
  centred in white.
- **The page is sized in px, not mm.** `@page{size:1600px 900px}` means nothing
  is rescaled on the way out. Sizing it `160mm 90mm` and shrinking the slide
  with `zoom` was tried first and lost a fight with Chrome's own print scaling.
  The resulting sheet is 423x238mm, which is odd on paper but exactly 16:9, and
  any printer scales it to the sheet anyway.
- **Every clip needs a poster.** A `<video>` with no poster prints as a black
  rectangle, so the handout would carry a hole where the clip is.

The ladder, the watermark and the footer are built into each slide rather than
once around the stage, because in print each slide is its own page and furniture
living on the stage would print once and be missing from every page after it.

## Why HTML and not beamer

The clips. A PDF can only animate through JavaScript that Chrome, Preview and
the VS Code viewer all refuse to run, so GIFs in the beamer deck never moved on
this machine. Here a clip is a `<video>` and plays everywhere, including on a
student's phone, and it is far smaller: the sheep clip was 7.1 MB as a 5 s GIF
at 560 px and 966 KB as a 9.5 s MP4 at 960 px.

The look is the tuftedark beamer theme ported by hand: same palette, same Source
Sans, same geometry (the 160x90mm page becomes a 1600x900 stage). It does not
share `beamerthemetuftedark.sty`; if the theme's palette or type changes, it
changes in `index.html` too, by hand.
