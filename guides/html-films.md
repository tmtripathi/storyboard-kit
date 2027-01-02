# HTML films: one file, and MP4 export

Work on a film as an HTML page, where words and movement can be changed and checked at once.

## Always deliver one HTML file
**Every finished film is handed over as a single `.html` file with everything inside it.** It is small, sharp at
any screen size (an MP4 is compressed, most at low resolution) and needs no server, internet or other files.

    python kit.py pack FOLDER

writes `FOLDER/export/<title>.html` and checks it on its own in a browser. `export` and `render` make it too.
Do this without being asked, fix anything it reports, and give the user that file. Keep editing the folder,
not the packed file, and pack again after a change. To pack well: load files by relative address from inside
the film's folder, and name each recording or picture in full in the code (not built from pieces).

The MP4 is still the one for phones and messaging apps, which often will not run an HTML file.

## Export
| Command | Does |
|---|---|
| `python kit.py pack FOLDER` | Puts the whole film into one `.html` file |
| `python kit.py studio FOLDER` | Opens the film with an **Export MP4** button on it |
| `python kit.py export FOLDER` | Makes the MP4 without opening anything. `--draft` is quicker and smaller |

`FOLDER` holds `index.html` (or give an `.html` file). Two files appear in `FOLDER/export/`: a 1080p
video, and a `-share` copy at 720p for WhatsApp, kept under 60 MB. Every frame is drawn one at a time,
so a four-minute film takes several minutes. Put these two files beside a film for the user:

`studio.cmd`

    @echo off
    python "PATH-TO-KIT\kit.py" studio "%~dp0."

`export.cmd`

    @echo off
    python "PATH-TO-KIT\kit.py" export "%~dp0."
    pause

## Making a film that can be exported
Pages the kit builds from a storyboard work already. A hand-made film must define:

```js
window.KitFilm = {
  width: 1920, height: 1080,
  // Called once. Stop the film's own clock, hide its controls, and report what it is.
  prepare() { return { duration: 267, audio: [{ src: "audio/line1.mp3", at: 0.6 }], missing: 0 }; },
  // Draw the picture as it is t seconds from the start. Called for t = 0, 1/30, 2/30 and so on.
  frame(t) { /* ... */ },
};
```

The picture must depend only on `t`: no `Date.now()`, timers, CSS animations or transitions. `audio` lists
each recording and the second it starts. Add `<script src="export-button.js"></script>` (a copy of
`engine/web/export-button.js`) so the button is there even when the page is opened from disk.
