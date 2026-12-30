# Views of model internals

`interp.js` draws token highlights, top-activating examples, heatmaps over layers and tokens, lens readouts and attribution graphs. The comments in it give each view's options, and `interp.html` shows them all on made-up data.

In the notebook, name the view in a figure's JSON ([format.md](format.md)) and the build adds the code. On any other page, start from the `style:functional-design` kit, and paste `interp.css` after its `base.css` and `interp.js` after its `charts.js`.

Expect to need views nobody has designed yet. Prototype a new one on real data, and add it to `interp.js` only once it has proved useful. These principles matter more than the list of existing views, and add to functional-design's rules for colour that encodes values:

- Name the unit (token, feature, head, layer), because it decides the layout.
- Over text, tint the background lightly behind ink-coloured words so the text stays readable.
- Set tokens shown as units in monospace with `IV.tok()` or `.tok`, keeping a leading space without a visible mark for it. Keep running text in the body font.
- Keep the raw data one step away from every mark.
