# Phase 01A — Source Material Inventory

**Inventory date:** 2026-12-09 (Asia/Bangkok)  
**Root:** `F:\MTVideo\Input Reference`  
**Method:** recursive, read-only listing; FFprobe 9.1 metadata inspection of audio/video; image dimensions from Windows image metadata; SHA-256 duplicate check across all files. No file was moved, renamed, deleted, rewritten, played in Filmora, or used for generation. Images and footage were not visually quality-reviewed in this inventory.

**Repository follow-up:** the read-only lineage and preservation strategy for the existing renderer repository are recorded in [`REPOSITORY_RECONCILIATION_REVIEW.md`](REPOSITORY_RECONCILIATION_REVIEW.md). The source inventory and proposed canonical asset list below remain unchanged and await human approval.

## Summary

The relocated folder now contains the expected six-minute audio source, full-length vocal/backing tracks, written lyrics, a provisional cue sheet, candidate image references, and a large set of short generated clips. It also contains one 2:58 720p PixVerse MP4. The inventory has **64 files totalling 639,002,693 bytes (609.4 MiB)**:

| Type | Count | Notes |
|---|---:|---|
| PNG | 32 | Image candidates; mostly 1671/1672×941, with square and portrait exceptions |
| JPG | 1 | 1920×1080 thumbnail candidate |
| MP4 | 19 | 18 Hailuo-named clips plus one PixVerse 720p video |
| WAV | 8 | One likely full-mix master, two full-length stem candidates, five short extracts |
| TXT | 1 | Full written lyrics |
| JSON | 1 | Version 0.1 draft cue sheet |
| Markdown | 2 | Cue sheet and an unrelated video-editing research clipping |

**No Filmora project file was found.** The recursive tree contains no `.wfp`, `.wfpb`, `.wfpbak`, `.xml`, `.fcpxml`, `.edl`, `.prproj`, `.drp`, `.aep`, or similar timeline/project file. Accordingly, there is no Filmora project whose media links can be checked or repaired. The two SRTs referenced by the cue sheet were later located in `D:\Documents\Wondershare\Wondershare Filmora\Srts` (read-only; outside the project input tree). They were not copied or changed. The cue sheet stores only their basenames, so a consumer must resolve them against that directory or another approved source folder.

**Working-copy policy:** Warren clarified that Filmora-related files are distributed across D:, G: and the F: processing drive. F:\MTVideo is the project working area on the fast M.2 drive. D: and G: are separate Filmora locations; their contents remain pristine. When a file from those locations is needed in the project, make a copy into the F: working area and never move the original. This inventory did not copy any SRT or other source.

## 1. Proposed canonical asset list for approval

“Proposed canonical” means the best current source candidate by filename, duration and technical metadata. It does **not** establish that the mix, stems, lyrics, pictures, performances, or rights are final. Human approval is needed before treating any picture or generated clip as accepted production media.

| Role | Proposed asset | Assessment / required confirmation |
|---|---|---|
| Original master soundtrack | `Outside the Program\Outside the Programme.wav` | **Provisional master candidate.** Six minutes 00.280 seconds, 48 kHz, stereo, 16-bit PCM. Its name and full-track length make it the strongest source candidate. Confirm it is the approved final mix; preserve it unchanged and use it as final soundtrack. SHA-256: `C9FF215B7915B9855B988C0F76B2F1065FA1D7AB747F4059DDB5163891AE56B4`. |
| Lead-vocal stem | `Outside the Program\Outside the Programme (Vocals).wav` | **Provisional full-length stem.** Same six-minute duration, sample rate, channel count, bit depth and byte size as the backing stem. Confirm alignment, intended role, and whether bleed/layers are expected; no listening or sample-alignment test was done. SHA-256: `A738C2FDDB5FEC3846CAEBC026E6D30A34BA23455AD1F28F6A1975153FA92B10`. |
| Backing-vocal stem | `Outside the Program\Outside the Programme (Backing Vocals).wav` | **Provisional full-length stem.** Same technical format and duration as the lead-vocal stem. Confirm alignment and contents by listening; filename does not prove isolated speakers. SHA-256: `96A85ED7027BF3DCAB030D81B54A5C1241815299D7155AA1EBD9C5B5A5A90816`. |
| Written lyrics | `Outside the Program\Lyrics.txt` | **Provisional lyric master.** The cue JSON’s embedded original lyric text is identical after whitespace normalization. The cue notes warn that performed words may differ from the written lyrics; listen and approve the authoritative sung wording, especially the outro. SHA-256: `9C253CF9B3415EF63841BEF44A7DEE5E300D8DE0C249AE82D34E29CBBF4DEE6C`. |
| Timing/cue reference | `Outside the Program\Outside-the-Programme-cue-sheet-v0.1.json` and `.md` | **Draft only; do not use as approved cut timing.** It contains 44 provisional cue groups, 100 primary captions and 42 backing captions. The named SRTs are available in the Filmora `Srts` folder recorded below, with matching counts (100/42), but are not inside the project input folder. The cue files explicitly say stem sync, beats, word boundaries and cuts are unverified; their note that no audio was supplied is stale. Reconcile the draft against the now-present WAVs before treating timing as canonical. JSON SHA-256: `2D7EBDD9BAD80A86AE635AD319B504D156F78EBB86FFD4BF86B338E8A33EF7DF`; Markdown SHA-256: `31BD670FF92D4B30AF09E8F873F49BC66720A5C9C417144D0244BBB96DFE4657`. |
| Image-reference pool | The 32 PNGs listed in §4 | **Candidate pool, not all approved.** Filenames imply a concert/performance sequence, portraits, crowd, orchestra and alternate worlds. Select canonical lead/cast/world references by visual review. The `01_hero_closeup*` and `08_programme_world_anchor*` variants need selection; names alone do not show continuity or suitability. Exact duplicated PNGs are listed in §5; retain originals pending a human choice. |
| Generated-footage pool | The 18 Hailuo-named MP4s in §3 | **Candidate footage, not approved shots.** They are all H.264 at 1344×768/24 fps and include AAC audio. Some names claim lyric-accurate lip sync; metadata cannot verify that claim. Review picture, identity, motion, lip sync, scene continuity and audio before selection. Mute/discard embedded AAC in the final assembly unless a deliberate exception is approved; the supplied original mix remains the soundtrack. |
| Longer generated/reference video | `PixVerse_Miniapp_720P.mp4` | **Reference or partial edit only.** 1280×720/24 fps, 178 seconds, with its own AAC audio. It is 2:58 and therefore shorter than the 6:00.28 source mix. Do not infer that it is a complete master or use its soundtrack in place of the WAV. Confirm its provenance and intended status. |
| Thumbnail | `Outside the Program-Thumbnail.jpg` | 1920×1080 JPG; candidate thumbnail only, not production footage. Human approval of its content/use is pending. |

### Suggested holdout / non-canonical candidates

- `005-Participation-is-optional.wav` and `005-Participation-is-optional-FullMix.wav` are both five-second, 48 kHz stereo PCM16 files of equal size, but their SHA-256 hashes differ. They are distinct audio versions, not duplicates. Do not select either as the master or a final cue until their exact content and relation to the full mix are confirmed.
- `006-Ensemble-Vocals.wav` is an 11.91-second extract. `Verse1-001-Vocals.wav` (3.45 seconds) and `Verse1-002-Vocals.wav` (3.783 seconds) are short extracts. They are not substitutes for the full-length stems; whether they are useful generation inputs remains unreviewed.
- `Screenshot 2026-12-08 222204.png` was inventoried as a 1920×1080 image but not visually inspected, so its role is unknown.
- `Neon Orange Cyber Idol Portrait.png`, `Neon Rock Trio Selfie.png`, `Friendly Maker Workshop Portrait-4.png`, and `Silver-haired man on a cafe veranda-1.png` may represent alternate character/world directions. Do not merge them into the concert film's canonical cast without visual/creative approval.
- `So AI just BROKE Video Editing...[…].md` is a research clipping, not source media.

## 2. Audio and lyric inventory

All eight WAVs are uncompressed PCM, 48 kHz, stereo, 16-bit. FFprobe reports the three full-length WAVs at exactly 360.280 seconds. The names strongly indicate master/stem roles, but no listening, stem alignment, phase, bleed, or mix reconstruction check was made.

| Relative path | Duration | Bytes | SHA-256 | Proposed role |
|---|---:|---:|---|---|
| `Outside the Program\Outside the Programme.wav` | 360.280 s | 69,187,578 | `C9FF215B7915B9855B988C0F76B2F1065FA1D7AB747F4059DDB5163891AE56B4` | Provisional original master |
| `Outside the Program\Outside the Programme (Vocals).wav` | 360.280 s | 69,173,932 | `A738C2FDDB5FEC3846CAEBC026E6D30A34BA23455AD1F28F6A1975153FA92B10` | Provisional lead-vocal stem |
| `Outside the Program\Outside the Programme (Backing Vocals).wav` | 360.280 s | 69,173,932 | `96A85ED7027BF3DCAB030D81B54A5C1241815299D7155AA1EBD9C5B5A5A90816` | Provisional backing-vocal stem |
| `Outside the Program\005-Participation-is-optional.wav` | 5.000 s | 960,172 | `987C1486F709E4368DD6E48D94F6A9CCCCCF8FFEE81CC3210657BCB981BD6606` | Short distinct version; exact relation unresolved |
| `Outside the Program\005-Participation-is-optional-FullMix.wav` | 5.000 s | 960,172 | `B9D565FBC0001FFD7C6A060299B6E1874B4C495BAB73907C529FFF07B15AF4E4` | Short distinct version; exact relation unresolved |
| `Outside the Program\006-Ensemble-Vocals.wav` | 11.910 s | 2,286,892 | `2EE6AE08ECDD8306A2A3D6C744A96857E446682294A7D57AA42F73354226BDCA` | Short ensemble-vocal extract |
| `Outside the Program\Verse1-001-Vocals.wav` | 3.450 s | 662,572 | `4BF54DCD89BCEA0132A19DF7EAAC1708337C3EE2ADFE8652D27A20A9137F3760` | Short verse vocal extract |
| `Outside the Program\Verse1-002-Vocals.wav` | 3.783 s | 726,572 | `B711CDD5F23BC1D5A0AA818F26BACB4BAE8AF699AC656EF306A39058C2D210EB` | Short verse vocal extract |

`Lyrics.txt` is present (3,787 bytes). The cue-sheet draft embeds the same lyrics after whitespace normalization, so there is no substantive text mismatch detected between those two copies. The cue sheet nevertheless records a known uncertainty: the last spoken “Working as intended.” and final orchestral impact are not timed in the caption sources and should be checked against the actual recording. Its `review_after` marker is 342.850 seconds; the master runs to 360.280 seconds, leaving the final 17.430 seconds for review.

## 3. Generated-footage inventory

All 18 Hailuo-named files are H.264 video, **1344×768 at 24 fps**, with AAC stereo 32 kHz audio. The observed container bitrates range from about 13.1 to 27.8 Mb/s; AAC streams are around 192 kb/s. The dimensions exceed 1280×720, but the 7:4 frame is not exactly 16:9; final framing will need a crop/pad decision. The filenames describe the intended action, not verified content or successful lip-sync. Durations are from FFprobe; nominal frame counts computed from duration×24 are 158 frames for 6.583 s entries, 124 for 5.167 s entries, and 294 for 12.250 s.

| Relative path | Duration |
|---|---:|
| `hailuo-03_Camera_movement_Slow_forward_dolly_towards_centre_stage._No_singing-0.mp4` | 6.583 s |
| `hailuo-03_Singers_at_a_rock_concert_with_camera_pan_and_zoom-0.mp4` | 10.125 s |
| `Outside the Program\hailuo-03_12-second_continuous_musical_performance_with_two_camera_angles._0_6_seconds_Ref-0.mp4` | 12.250 s |
| `Outside the Program\hailuo-03_Camera_drift_across_the_crowd_toward_the_stage.-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_camera_pans_around_the_singer_and_zooms_out_high-energy_performance-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_camera_pans_around_the_singer_and_zooms_out-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_camera_pans_behind_the_singer_with_rapid_rhythmic_body_movement-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_camera_pans_behind_the_singer-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_Rear_elevated_shot_behind_the_lead_singer_as_he_dances_energetically_at_the_fron-0.mp4` | 5.167 s |
| `Outside the Program\hailuo-03_Screen_flickers_alive_scan_lines_move_camera_gently_pushes_forward.-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_Singer_points_at_the_audience_as_the_camera_pans-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_Slow_cinematic_push-in_from_the_back_of_the_audience.-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_Subtle_motion_in_the_displays_floating_overlays_slow_pan.-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_Sweeping_cinematic_camera_arc_across_the_stadium_stage_gradually_pulling_back_to-0.mp4` | 5.167 s |
| `Outside the Program\hailuo-03_The_lead_singer_energetically_performs_the_supplied_lyrics_with_accurate_lip_syn-0.mp4` | 5.167 s |
| `Outside the Program\hailuo-03_The_man_looks_directly_into_the_camera_and_delivers_the_supplied_spoken_audio_wi-0.mp4` | 6.583 s |
| `Outside the Program\hailuo-03_The_singer_performs_the_supplied_lyrics_with_precise_lip-sync_energetic_rhythmic-0.mp4` | 5.167 s |
| `Outside the Program\hailuo-031_Singer_points_at_the_audience_as_the_camera_pans-0.mp4` | 6.583 s |

The remaining video is `PixVerse_Miniapp_720P.mp4`: 178.000 seconds; H.264 High profile, 1280×720, 24 fps; AAC stereo at 44.1 kHz; 48,631,508 bytes. It is the only exact 16:9 video at the preferred minimum resolution, but its runtime covers less than half the full song and it has an embedded audio track. Treat it as an existing preview/reference until its provenance and intended edit status are confirmed.

## 4. Image and document inventory

### PNGs at `Input Reference\` (17 files)

| File | Dimensions |
|---|---:|
| `01_hero_closeup_light cap.png` | 1254×1254 |
| `01_hero_closeup-1.png` | 1254×1254 |
| `01_hero_closeup.png` | 1671×941 |
| `02_medium_front.png` | 1671×941 |
| `03_full_body_center_stage.png` | 1672×941 |
| `04_wide_master_stage.png` | 1672×941 |
| `05_backing_singers.png` | 1672×941 |
| `06_orchestra.png` | 1671×941 |
| `07_rear_stage_crowd.png` | 1671×941 |
| `08_programme_world_anchor.png` | 1672×941 |
| `08_programme_world_anchor1.png` | 1672×941 |
| `08_programme_world_anchor2.png` | 1672×941 |
| `09_full_cast_reference.png` | 1672×941 |
| `Golden Rings, Endless Applause.png` | 1672×941 |
| `Neon Orange Cyber Idol Portrait.png` | 1254×1254 |
| `Neon Rock Trio Selfie.png` | 1672×941 |
| `Screenshot 2026-12-08 222204.png` | 1920×1080 |

### PNGs at `Input Reference\Outside the Program\` (15 files)

| File | Dimensions |
|---|---:|
| `ChatGPT Image Nov 29, 2026, 10_32_00 PM-1.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 10_32_02 PM-2.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 10_32_03 PM-3.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 10_32_05 PM-4.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 10_32_06 PM-5.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 10_32_08 PM-6.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 11_08_49 PM-1.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 11_08_50 PM-2.png` | 1672×941 |
| `ChatGPT Image Nov 29, 2026, 11_12_46 PM.png` | 1672×941 |
| `Cinematic Concert Connection.png` | 1672×941 |
| `Cinematic Concert Portrait with Microphone.png` | 1672×941 |
| `Epic Orchestral Stadium Performance.png` | 1672×941 |
| `Friendly Maker Workshop Portrait-4.png` | 1254×1254 |
| `Silver-haired man on a cafe veranda-1.png` | 941×1672 |
| `Triumphant Arena Concert Performance.png` | 1672×941 |

The other image/document assets are `Input Reference\Outside the Program-Thumbnail.jpg` (1920×1080); `Input Reference\Outside the Program\Lyrics.txt`; `Input Reference\Outside the Program\Outside-the-Programme-cue-sheet-v0.1.json`; `Input Reference\Outside the Program\Outside-the-Programme-cue-sheet-v0.1.md`; and `Input Reference\So AI just BROKE Video Editing... Let's talk about it.2026-12-09T17_14_21+07_002026-12-08T20_33_20-08_00[[Matthew Berman]].md`. The JPG is a thumbnail candidate. Image names suggest several competing creative directions, so the pool is not approved as a single coherent set.

## 5. Duplicates, alternatives, and reference health

### Exact duplicate scan

SHA-256 comparison across all 64 files found **one exact duplicate pair**:

- `Outside the Program\ChatGPT Image Nov 29, 2026, 11_08_49 PM-1.png`
- `Outside the Program\ChatGPT Image Nov 29, 2026, 11_12_46 PM.png`

Both are 2,586,404 bytes and hash to `9B51C2BDFF977ADB4C9004648F9AC0F10AD25751D4224F6E0D7D36925FA1636B`. Preserve both until approval; this inventory made no cleanup changes. No other exact duplicate file content was found.

### Distinct alternate versions / near-similar names

- The five-second `005-Participation-is-optional*` pair has matching size and stream format but different hashes. Treat them as alternate versions pending audio review.
- `hailuo-03_camera_pans_around_the_singer_and_zooms_out_high-energy_performance-0.mp4` and `...zooms_out-0.mp4` are same-length prompt variants, not byte duplicates.
- `hailuo-03_Singer_points_at_the_audience_as_the_camera_pans-0.mp4` and `hailuo-031_Singer_points_at_the_audience_as_the_camera_pans-0.mp4` are distinct same-length variants.
- `hailuo-03_camera_pans_behind_the_singer-0.mp4` and the `...with_rapid_rhythmic_body_movement...` variant also appear to be alternatives based on names; no visual equivalence check was made.
- The `01_hero_closeup*` and `08_programme_world_anchor*` images are named variants but are not exact duplicates. Choose only after visual comparison.

### Cue sheet and Filmora references

- The cue JSON `source_files` lists `Lyrics.txt`, `9.Youhavebeenident.srt`, and `10.Participationise.srt`. `Lyrics.txt` exists at the expected subfolder-relative location. The two SRTs were located read-only at `D:\Documents\Wondershare\Wondershare Filmora\Srts\9.Youhavebeenident.srt` and `D:\Documents\Wondershare\Wondershare Filmora\Srts\10.Participationise.srt`; both basenames and counts match the cue sheet (100 primary; 42 backing). They are absent from the recursive `Input Reference` tree, but are not missing from the inspected machine path. SHA-256: `369EC182E62CFCD69B2D0FA4F82C76F96ADD7BD4C443BCAB4D54CA5BB8D75762` (primary, 6,219 bytes); `8933F4799E034AE0E3F537DB2B75BDF804BA824F0D5CDCD1162ADE8762CA4B98` (backing, 2,271 bytes). Their first/last caption ranges are 00:00:05.150–00:05:42.850 and 00:00:16.160–00:05:32.160 respectively. No copy into the project was made.
- The cue JSON/Markdown says no WAV files were provided and that Filmora showed approximately six minutes. That note is stale relative to this folder: three full-length WAVs are now present and independently measure 360.280 seconds. The cue file remains v0.1 and expressly says timing/stem sync are unverified; do not silently promote its timing to production truth.
- Cue JSON marks the closing spoken phrase “Working as intended.” and final orchestral impact as unresolved (`start`/`end` null; review after 342.850 seconds). The two located SRTs also contain no “Working as intended.” caption; the primary SRT ends at 05:42.850. Confirm whether and when the line and final impact occur in the actual master.
- There is no Filmora project or interchange file in the asset tree, so media relinking, path validity, timeline frame rate, track ordering, edits, transitions and the project’s selected audio cannot be assessed without the original project file. No project was launched or repaired.
- The embedded audio tracks in MP4s are separate from the six-minute candidate WAV master. The production requirement is to preserve the approved original master; these preview/generated AAC tracks should not silently replace or be mixed into it.

## 6. Provisional production parameters

These are user-specified working requirements, not measured deliverables:

- Final frame: **1920×1080, 16:9**.
- Generated video preference: **at least 720p**. PixVerse is exactly 1280×720/16:9. Hailuo outputs are 1344×768/24 fps (more than 720 pixels high, slightly narrower aspect than 16:9); confirm crop/pad treatment during visual review.
- Preserve the original master soundtrack. Proposed source is the six-minute WAV above, subject to confirmation.
- **Leonardo** is available with approximately **30,000 tokens**; user reports a demonstrated lip-sync generation price of **180 tokens per six-second clip**. At that rate, 166 complete clips (996 seconds / 16 minutes 36 seconds of nominal output) fit before the 30,000-token allowance is exhausted. A six-minute song would require 60 successful six-second clips (10,800 tokens) only under the unrealistic assumption that every generated second is usable and no retries or other Leonardo operations consume tokens. This is arithmetic from the supplied rate, not a token-balance or service check. No Leonardo call was made.
- Prefer local generation where quality and resource needs allow; hosted generation remains possible. No quality judgment was made here.
- Filmora remains available for final human inspection/corrections. No Filmora launch or project repair occurred.

## 7. Human review questions

1. Confirm `Outside the Programme.wav` as the exact final master, and confirm that the two six-minute stems are the aligned intended vocal/backing pair.
2. Approve `Lyrics.txt` as the written lyric reference; listen against the master for performance variations and the final spoken line/orchestral tail.
3. The SRTs are available at their D: source path. For a production that needs them inside its job folder, copy them to the F: working area and preserve the D: originals, per the working-copy policy above.
4. Which one of the close-up/reference variants is the canonical lead, and which images belong to this concert film rather than alternate concepts?
5. Which Hailuo clips pass human review for image quality, character identity and lip sync? Should the 178-second PixVerse MP4 be retained only as an edit/reference, or is it an earlier partial cut whose project/source media should be located?
6. Can the original Filmora project (`.wfp` or other interchange form) be supplied if checking its actual edit, audio selection and broken media paths is required? The present folder has no such file.
7. Is the Leonardo budget intended for lip sync alone or also other generation? Approximately 30,000 tokens at 180 per six-second lip-sync call is a ceiling calculation, not a suggested allocation.

## Completion boundary

This phase completes the read-only inventory and proposes canonical candidates for human approval. No assets were accepted as final picture, no media links were repaired, and no production was started.
