# Second cut

The second edit is the publication cut. The repository includes its [release artwork and captions](../deliver-v2/), [source manifest](../provenance/manifest.json), [master stream metadata](../provenance/probe.json) and [30 measured cues](../provenance/timing.csv). Video masters, raw media and work files stay on the production machine.

## Editorial choices

The introductory holds change with the phrases. The beat at 16.989 s brings in the photograph of Nancy Grace Roman talking to Robert C. Cameron. The next cut follows the vocal pickup at 22.559 s instead of jumping early on the downbeat at 22.131 s. The Hubble split is fully legible immediately. Two still frames from NASA footage of Roman integration and Ashley Wilhelm’s inspection follow with “For instruments” and “human hands.” The first continuous camera movement starts with “mirror” at 32.897 s. The bass attack follows at roughly 32.93 s.

The first chorus opens on the kick, then the Galactic Center mosaic fills the screen on “Three.” The camera changes pace as “galaxy” arrives. The spiral reaches its widest view eight bars into the instrumental. The dive back through the disk accelerates toward Carina. “Newborn suns” moves the view into Carina’s light, while “history outlined” pulls back from Fornax A to show its shells.

The microlensing illustration now peaks on “bright.” A repeated field becomes a two-night comparison, then a light curve on “pattern.” The next “open” takes the view from individual galaxies into the cosmic web. The bridge starts with the first sung question and uses the same historical data as PhoneScienceTest run #1.

The last instrumental moves through Roman’s Orion Nebula, a fictional ringed planet and a short eclipse. The eclipse closes during the drum break. “Open” reveals a three-dimensional stellar cluster, then the drums bring back Earth. The camera pulls away on “wider” and descends on “deeper.” The child arrives on “see” and both parents appear on the last “open.”

The ringed planet, eclipse and stellar cluster are original illustrations. The digits in the chorus refer to the Galactic Center observation. The end sequence uses the same composited stills as the first edit.

## Local production

Run from the project root. A fresh clone supports verification of the published files with `python provenance/check.py` using only Python 3.11 or later. Rendering also requires every source listed under `media/` and `audio/` in the manifest. It provides download links for the public materials. The five individual generated stills and the supplied logo are identified by hash only. There is no automatic download step.

The production used Windows, Python 3.13.4, NumPy 2.1.3, SciPy 1.15.1, ModernGL 5.12.0, Pillow 11.1.0, OpenCV 5.0.0.93 and FFmpeg 8.0 with NVIDIA acceleration on an RTX 4050. The titles use Windows fonts including Constantia, Segoe UI and Century Gothic. The original one-time launch correction used PyAV 17.1.0. The current renderer incorporates the correction directly.

With the inputs present, these commands regenerate the local working data and outputs. They overwrite the corresponding local outputs. The supplied [sync notes](../sync/README.md) describe the provisional alignment. The [final captions](../deliver-v2/The%20Sky%20Is%20Open.en.srt) incorporate the sustained title phrases and backing vocals heard during review.

```powershell
New-Item -ItemType Directory -Force -Path qa/v2,deliver
python sound.py
$env:WIDTH = '3840'
python v2/encode.py
python v2/verify.py
python v2/cuts.py
python v2/view.py
```

The checks decode the video, compare every PCM sample with the source WAV and write review sheets and per-frame metrics. The timing report at `qa/v2/timing.csv` compares local frame differences with the intended beat or lyric. A cut can be measured to the nearest frame. Dissolves and camera moves need a visual check. Even when timing matches, encoder and driver differences can change the file hash.

The MOV contains the original PCM audio. The smaller MP4 viewing copy uses AAC. Both have 30 frames per second and the same time origin. Use the separate English SRT and the YouTube description in the new delivery folder.
