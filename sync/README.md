# The Sky Is Open — Astra sync pack

Selected Suno v6.1 Take 2: https://suno.com/song/7fc73665-8ca4-46a0-a301-655531a28846

Duration 263.200 s; 175 BPM; 4/4; D minor. Timing origin is start of the original recording, not the first beat. Audio is NOT included; put the downloaded original WAV in the local production workspace and verify its duration and alignment.

## Files

- `karaoke_words.json`: 62 lyric lines with word onset/end in integer milliseconds, derived from Suno's 351 alignment fragments. Use this to drive custom word-by-word highlighting or precise lyric-triggered animation. Retains overlapping and zero-duration source-derived timings rather than silently fabricating fixes. Review notes identify known trouble spots.
- `lyrics_draft.srt`: line-level YouTube subtitles. Readability padding of up to 350 ms added, overlaps clipped. The final two title repeats have provisional subtitle timing (last line starts 237.812 s); verify by listening.
- `beats.csv`: all 768 measured beats, rounded to 1 ms. First beat 175 ms, last 263148 ms. Do not replace these with a constant-tempo grid.
- `downbeats.csv`: 192 bar starts, subset of beats.csv.
- `analysis_sections.json`: Suno's measured structural segmentation, not a reliable semantic verse/chorus labeler.
- `director_cues.csv`: semantic editing anchors derived from lyric onsets and analysis boundaries, with nearest downbeat for reference. These are advisory, not mandatory cut points.

## QA rider

Listen to the actual selected master and check the cue alignment, especially the final repeated title (~232–240 s), where Suno's fragment alignment is internally inconsistent. Check word overlaps around Nancy Grace, Fornax, outlined / A planet, and bridge question marks. Verify actual chorus drops by ear; the nearest downbeat to a lyric onset is not necessarily the musical drop. No claim of listening verification is made. Preserve the full outro through 263.200 s. Keep captions and karaoke optional layers, with aesthetic choices up to the director; do not let them obscure astronomical imagery or the Phone Science invitation. Do not upload this pack to PhoneScience.
