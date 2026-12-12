# Ree_Raa

A browser-based tribute slideshow. `tribute.html` plays a set of photos in sequence with a
slow Ken Burns zoom and pan, a warm sepia grade, vignette, film grain and an occasional
projector flicker, opening and closing on a gold **Ree_Raa** title. It can save the whole
thing as a `.webm` video.

Everything runs in the browser. Nothing is uploaded anywhere.

## Play it

**Quickest way (any computer):**

1. Open `tribute.html` in Chrome, Edge or Firefox (double-click it).
2. Click **Choose photos…** (or drag photos onto the black screen). They play in filename order.
3. Press **Play** (or the space bar). **Fullscreen** (or `f`) for a full-screen showing.

Click a thumbnail or the progress bar to jump around.

**Auto-load a folder of photos:**

```sh
# put your photos in ./photos (this folder is ignored by git, so they are never committed)
python3 make_playlist.py          # writes photos/playlist.js
python3 -m http.server 8000       # then open http://localhost:8000/tribute.html
```

## Settings

| Setting | Default | What it does |
| --- | --- | --- |
| Title / Subtitle | `Ree_Raa` / empty | Gold title card at the start and end |
| Seconds per photo | 5 | How long each photo is on screen |
| Crossfade | 1.2 s | Overlap between photos |
| Sepia strength | 0.85 | 0 keeps the original colour, 1 is full sepia |
| Film grain | 0.14 | 0 turns grain and dust off |
| Resolution | 1080p | Export size (720p makes smaller files) |
| Music | none | Optional audio file, played along and mixed into the export |

With the 25 photos and the defaults the video is about 1 minute 44 seconds long.

Landscape photos fill the frame. Portrait and square photos sit centred on a soft,
blurred copy of themselves, so nothing important gets cropped.

## Export a .webm

1. Set things up as you like (title, timing, music, resolution).
2. Click **Export .webm**. The video restarts and records in real time, so it takes
   as long as the video itself. Keep the tab visible while it records: browsers slow down
   hidden tabs, which makes the recording stutter.
3. When it finishes, the file (`Ree_Raa_tribute.webm`) downloads automatically, and a
   download link also appears under the player. Click **Stop export** to end early.

Recording works in Chrome, Edge and Firefox. Safari can play the slideshow but cannot
export `.webm`.

Browser recordings do not store their total length, so some players show no duration or
cannot seek. If you have [ffmpeg](https://ffmpeg.org/), this fixes it, or converts to MP4
for phones and social media:

```sh
ffmpeg -i Ree_Raa_tribute.webm -c copy Ree_Raa_tribute_fixed.webm
ffmpeg -i Ree_Raa_tribute.webm -c:v libx264 -crf 18 -pix_fmt yuv420p Ree_Raa_tribute.mp4
```
