# Editing the Sparrow trailer

Run `python3 restore.py` from the repository root to recover `Sparrow-4K.mp4`. Keep this file as the reference. The restoration script verifies the film against the delivered master. The reader and gift preview use the same cut.

## Open the cut in an editor

1. Set a 3840 × 2160 timeline to exactly 24 fps with a start time of `00:00:00:00`. Use the same starting timecode for the media. The picture is 3840 × 1600 with 280 black pixels above and below.
2. Import the restored movie and the [CMX 3600 edit decision list](Sparrow.edl). Link the reel `SPARROW` to `Sparrow-4K.mp4`. The list divides the picture into 28 editable sections. It includes three boundaries inside longer shots.
3. Place the movie’s stereo audio at frame zero as one continuous track. The list contains picture edits only. Before trimming, check the flash at `00:00:38:18`, the rabbit at `00:00:41:08`, Janet at `00:01:10:16` and the title at `00:01:20:00`.
4. Duplicate the timeline before recutting. If your editor cannot import an EDL, place the full film at zero and use the start times below to split its video track.

The film runs 96 seconds, or 2,304 frames. Its first frame is zero and the last is 2,303. Timecodes below give minutes, seconds and frames. Each section ends at the start of the next.

| Start | Frame | Section | What to look for |
| --- | ---: | --- | --- |
| 00:00:00 | 0 | Clover | Open at leaf level. The greenhouse comes into view as the camera rises. |
| 00:07:05 | 173 | Greenhouse | The ducts and grow beds lose power together. |
| 00:10:16 | 256 | Manhattan | Timber drifts through the flooded harbor beneath the smoke. |
| 00:16:00 | 384 | New Mexico | Locate the domes in the desert before moving underground. |
| 00:21:08 | 512 | Shaft | Follow the elevator down. |
| 00:24:00 | 576 | Eagle | The ship appears above Earth. |
| 00:27:20 | 668 | Corridor | Stay in the corridor through the blackout. |
| 00:32:00 | 768 | Reactor | Let the machinery disappear as the accusation comes into focus. |
| 00:34:16 | 832 | Depot | Smoke breaks up the fire behind the plane. |
| 00:36:12 | 876 | Dust storm | Establish the convoy and the direction of the storm. |
| 00:38:08 | 920 | Roadside strike | The rear of the convoy lights up at frame 930. The stronger jolt arrives at 941. |
| 00:40:00 | 960 | Train | Chelsea’s line begins on the train at frame 975. |
| 00:41:08 | 992 | Rabbit | The same line carries over to the toy in her bunk. |
| 00:42:16 | 1024 | Four names | The shadow reveals Janet’s name. David’s reply starts in the dark at frame 1144. |
| 00:49:00 | 1176 | Launch pad | His promise finishes over the towers. Hold the pad in view. |
| 00:53:08 | 1280 | Ignition | See the exhaust at ground level before the ship rises. |
| 00:56:00 | 1344 | Liftoff | The rocket clears the gantry. |
| 00:58:16 | 1408 | Clouds | Pull back above the clouds. |
| 01:01:08 | 1472 | Porthole | Look back at the night side of Earth from inside. |
| 01:04:00 | 1536 | Departure | The Eagle leaves orbit. |
| 01:06:16 | 1600 | Opening | The light traces a circle. |
| 01:09:08 | 1664 | Whale | Return to the life left on Earth. |
| 01:10:16 | 1696 | Janet | Light crosses the name on the same stone. |
| 01:12:00 | 1728 | Lantern | Find that light beneath the Milky Way. |
| 01:13:08 | 1760 | Flock | Birds rise into daylight. |
| 01:14:16 | 1792 | Flight | Fall behind the Eagle as it approaches the opening. |
| 01:20:00 | 1920 | Sparrow | Hold the title, series and author credit. |
| 01:27:23 | 2111 | Emblem | Let the lettering fade until only the sparrow remains. |

## What to preserve in another cut

The convoy is still moving when it vanishes into the dust. Leave the result of the strike open. The family sequence draws on chapters 90 and 107, and the storm on chapter 113. Let the train, toy, names and promise play together. After launch, the light on Janet’s name brings the story back to the family before the final flight.

The titles and effects are part of the finished picture. This package supports recutting the film, rebuilding the website and making new social edits. The original 3D scenes, separate feature audio tracks and unpublished manuscript are outside the package. See [sources and credits](ORIGINS.md) before replacing the trailer. For the original social exports, use the [included social sources](../social-kit/README.md).
