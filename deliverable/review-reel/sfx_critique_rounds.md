# Critique, round 1

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.00s |
| sync | 9.8 | 42/43 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 96 cues for 96 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 8.2 | 11.1 weighted events per 10 s, longest silence 3.1 s; 5 runs of typing/ticks count once (27 sounds) |
| variety | 1.6 | 49 source recordings, 7 families in 54 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 16.8 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 9.8 | final -14.0 LUFS is 1.2 dB UNDER the original (-12.8); where the original sounds the film is -1.2 dB: the ducking, the level match or the ceiling took it |
| balance | 7.0 | median event peak -14 dB vs the original around it, big sounds -14 dB (whole-track gap +12 LU) (27 event(s) on speech left to the speech axis) |
| audibility | 5.2 | 33 of 96 sounds sit more than 30 dB under the film's own sound in the mix (median -27 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 1.0 | 12 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 0.2 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 96 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 30 takes of the same recording family 'whoosh' (0.02s, 0.40s, 2.90s, 4.62s, 5.95s, 8.12s, 8.95s, 9.62s, 10.34s, 11.20s, 11.86s, 13.10s, 16.58s, 16.70s, 17.10s, 20.95s, 20.98s, 22.46s, 23.10s, 23.50s, 26.64s, 27.95s, 29.50s, 30.50s, 32.12s, 32.75s, 38.30s, 39.60s, 44.30s, 46.60s); mix in other sounds
2. low end: 'hit x0.75' at 0.00s piles onto the bass already there (-23 dB); lower it 16 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'hit x0.60' at 0.94s piles onto the bass already there (-34 dB); lower it 17 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.00s  'hit x0.75': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.    2.90s  'wipe': brought 6 dB down to the perceived level of its role. Listen for: a sound brought down that far can get lost: does it still carry its moment?
  3.   10.12s  the busiest two seconds (13 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.   15.62s  'riser x0.60': its peak sits +84 ms from the moment; its attack was moved 350 ms so that it lands on the moment. Listen for: does it feel early or late against the picture? / does the lead-in still read as part of the sound?
  5.   31.90s  'hit x0.95': the highest peak of the film (-4 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 2

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.00s |
| sync | 9.8 | 40/41 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 88 cues for 96 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.5 | 10.3 weighted events per 10 s, longest silence 3.1 s; 5 runs of typing/ticks count once (27 sounds) |
| variety | 1.6 | 41 source recordings, 7 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 16.7 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 9.8 | final -14.0 LUFS is 1.2 dB UNDER the original (-12.8); where the original sounds the film is -1.2 dB: the ducking, the level match or the ceiling took it |
| balance | 7.0 | median event peak -14 dB vs the original around it, big sounds -15 dB (whole-track gap +13 LU) (23 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 6 of 88 sounds sit more than 30 dB under the film's own sound in the mix (median -20 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 1.0 | 11 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 0.4 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 88 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 23 takes of the same recording family 'whoosh' (0.02s, 1.64s, 4.62s, 5.95s, 8.95s, 9.62s, 10.34s, 11.20s, 11.86s, 13.10s, 17.10s, 20.95s, 22.46s, 23.10s, 23.50s, 30.50s, 32.12s, 32.75s, 37.25s, 38.30s, 39.60s, 44.30s, 49.12s); mix in other sounds
2. low end: 'hit x0.75' at 0.00s piles onto the bass already there (-23 dB); lower it 6 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'hit x0.60' at 0.94s piles onto the bass already there (-34 dB); lower it 14 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 4 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.00s  'hit x0.75': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.    4.62s  'wipe': brought 6 dB down to the perceived level of its role; also 'hit x0.85' at 3.68s: the highest peak of the film (-5 dBFS before the master). Listen for: a sound brought down that far can get lost: does it still carry its moment? / is it big without hurting on headphones, and does the music under it pump?
  3.   10.12s  the busiest two seconds (13 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.   15.62s  'riser x0.60': its peak sits +33 ms from the moment; its attack was moved 350 ms so that it lands on the moment. Listen for: does it feel early or late against the picture? / does the lead-in still read as part of the sound?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 3

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.00s |
| sync | 9.8 | 41/42 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 88 cues for 96 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.5 | 10.3 weighted events per 10 s, longest silence 3.1 s; 5 runs of typing/ticks count once (27 sounds) |
| variety | 1.0 | 40 source recordings, 7 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 12.9 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 9.8 | final -14.0 LUFS is 1.2 dB UNDER the original (-12.8); where the original sounds the film is -1.2 dB: the ducking, the level match or the ceiling took it |
| balance | 7.0 | median event peak -15 dB vs the original around it, big sounds -16 dB (whole-track gap +14 LU) (23 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 6 of 88 sounds sit more than 30 dB under the film's own sound in the mix (median -20 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 1.0 | 8 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 0.5 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 88 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 23 takes of the same recording family 'whoosh' (0.02s, 1.64s, 4.62s, 5.95s, 8.95s, 9.62s, 10.34s, 11.20s, 11.86s, 13.10s, 17.10s, 20.95s, 22.46s, 23.10s, 23.50s, 30.50s, 32.12s, 32.75s, 37.25s, 38.30s, 39.60s, 44.30s, 49.12s); mix in other sounds
2. low end: 'hit x0.75' at 0.00s piles onto the bass already there (-33 dB); lower it 9 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'hit x0.60' at 0.94s piles onto the bass already there (-34 dB); lower it 10 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 4 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.00s  'hit x0.75': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.    4.62s  'wipe': brought 6 dB down to the perceived level of its role; also 'hit x0.85' at 3.68s: the highest peak of the film (-5 dBFS before the master). Listen for: a sound brought down that far can get lost: does it still carry its moment? / is it big without hurting on headphones, and does the music under it pump?
  3.   10.12s  the busiest two seconds (13 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.   15.62s  'riser x0.60': its peak sits +33 ms from the moment; its attack was moved 350 ms so that it lands on the moment. Listen for: does it feel early or late against the picture? / does the lead-in still read as part of the sound?
  (--listen-out FILE.wav cuts them into one file of the film's own sound)

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 4

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.00s |
| sync | 9.8 | 39/40 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 88 cues for 96 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.5 | 10.3 weighted events per 10 s, longest silence 3.1 s; 5 runs of typing/ticks count once (27 sounds) |
| variety | 1.0 | 43 source recordings, 7 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 9.9 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 9.8 | final -14.0 LUFS is 1.2 dB UNDER the original (-12.8); where the original sounds the film is -1.2 dB: the ducking, the level match or the ceiling took it |
| balance | 7.0 | median event peak -15 dB vs the original around it, big sounds -15 dB (whole-track gap +12 LU) (23 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 6 of 88 sounds sit more than 30 dB under the film's own sound in the mix (median -20 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 1.0 | 7 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 0.6 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 88 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 23 takes of the same recording family 'whoosh' (0.02s, 1.64s, 4.62s, 5.95s, 8.95s, 9.62s, 10.34s, 11.20s, 11.86s, 13.10s, 17.10s, 20.95s, 22.46s, 23.10s, 23.50s, 30.50s, 32.12s, 32.75s, 37.25s, 38.30s, 39.60s, 44.30s, 49.12s); mix in other sounds
2. low end: 'hit x0.75' at 0.00s piles onto the bass already there (-33 dB); lower it 5 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'hit x0.60' at 0.94s piles onto the bass already there (-34 dB); lower it 8 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 4 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.00s  'hit x0.75': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.    4.62s  'wipe': brought 6 dB down to the perceived level of its role; also 'hit x0.85' at 3.68s: the highest peak of the film (-5 dBFS before the master). Listen for: a sound brought down that far can get lost: does it still carry its moment? / is it big without hurting on headphones, and does the music under it pump?
  3.   10.12s  the busiest two seconds (13 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.   15.62s  'riser x0.60': its peak sits +33 ms from the moment; its attack was moved 350 ms so that it lands on the moment. Listen for: does it feel early or late against the picture? / does the lead-in still read as part of the sound?
  -> /tmp/claude-0/s/196359302746/scratchpad/result/listen_moments.wav: the 4 in this order, 3 s each

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 5

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.00s |
| sync | 9.8 | 39/40 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 88 cues for 96 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.5 | 10.3 weighted events per 10 s, longest silence 3.1 s; 5 runs of typing/ticks count once (27 sounds) |
| variety | 1.0 | 43 source recordings, 7 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 9.8 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 9.8 | final -14.0 LUFS is 1.2 dB UNDER the original (-12.8); where the original sounds the film is -1.2 dB: the ducking, the level match or the ceiling took it |
| balance | 7.0 | median event peak -15 dB vs the original around it, big sounds -15 dB (whole-track gap +13 LU) (23 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 6 of 88 sounds sit more than 30 dB under the film's own sound in the mix (median -21 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 2.5 | 5 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 0.6 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 88 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 23 takes of the same recording family 'whoosh' (0.02s, 1.64s, 4.62s, 5.95s, 8.95s, 9.62s, 10.34s, 11.20s, 11.86s, 13.10s, 17.10s, 20.95s, 22.46s, 23.10s, 23.50s, 30.50s, 32.12s, 32.75s, 37.25s, 38.30s, 39.60s, 44.30s, 49.12s); mix in other sounds
2. low end: 'hit x0.85' at 3.68s piles onto the bass already there (-28 dB); lower it 2 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'hit x0.90' at 16.20s piles onto the bass already there (-27 dB); lower it 9 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 4 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.00s  'hit x0.75': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.    4.62s  'wipe': brought 6 dB down to the perceived level of its role; also 'hit x0.85' at 3.68s: the highest peak of the film (-5 dBFS before the master). Listen for: a sound brought down that far can get lost: does it still carry its moment? / is it big without hurting on headphones, and does the music under it pump?
  3.   10.12s  the busiest two seconds (13 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.   15.62s  'riser x0.60': its peak sits +33 ms from the moment; its attack was moved 350 ms so that it lands on the moment. Listen for: does it feel early or late against the picture? / does the lead-in still read as part of the sound?
  -> /tmp/claude-0/s/196359302746/scratchpad/result/listen_moments.wav: the 4 in this order, 3 s each

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 6

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.00s |
| sync | 10.0 | 40/40 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 88 cues for 96 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.5 | 10.3 weighted events per 10 s, longest silence 3.1 s; 5 runs of typing/ticks count once (27 sounds) |
| variety | 1.0 | 43 source recordings, 7 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 9.8 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 9.8 | final -14.0 LUFS is 1.2 dB UNDER the original (-12.8); where the original sounds the film is -1.2 dB: the ducking, the level match or the ceiling took it |
| balance | 7.0 | median event peak -15 dB vs the original around it, big sounds -15 dB (whole-track gap +13 LU) (23 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 6 of 88 sounds sit more than 30 dB under the film's own sound in the mix (median -21 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 4.0 | 4 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 0.6 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 88 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 23 takes of the same recording family 'whoosh' (0.02s, 1.64s, 4.62s, 5.95s, 8.95s, 9.62s, 10.34s, 11.20s, 11.86s, 13.10s, 17.10s, 20.95s, 22.46s, 23.10s, 23.50s, 30.50s, 32.12s, 32.75s, 37.25s, 38.30s, 39.60s, 44.30s, 49.12s); mix in other sounds
2. low end: 'hit x0.90' at 16.20s piles onto the bass already there (-27 dB); lower it 9 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer
3. low end: 'hit x0.95' at 31.90s piles onto the bass already there (-30 dB); lower it 12 dB, highpass >= 140 Hz (the check measures 30-140 Hz: 90 Hz is not enough), or drop its sub layer

Listen to these 5 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.00s  'hit x0.75': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.    4.62s  'wipe': brought 6 dB down to the perceived level of its role. Listen for: a sound brought down that far can get lost: does it still carry its moment?
  3.   10.12s  the busiest two seconds (13 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.   15.62s  'riser x0.60': its attack was moved 350 ms so that it lands on the moment; the quietest by perceived loudness among the sounds that are not ticks. Listen for: does the lead-in still read as part of the sound? / can it be heard at all?
  5.   31.90s  'hit x0.95': the highest peak of the film (-6 dBFS before the master). Listen for: is it big without hurting on headphones, and does the music under it pump?
  -> /tmp/claude-0/s/196359302746/scratchpad/result/listen_moments.wav: the 5 in this order, 3 s each

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).

---

# Critique, round 7

| axis | score | basis |
|---|---|---|
| hook | 10.0 | first sound at 0.00s |
| sync | 10.0 | 40/40 sounds on their frame (peaks, arrivals, or first onsets for clicks) |
| coverage | n/a | 88 cues for 96 declared events (the list is the reference; runs and clusters are thinned on purpose) |
| pacing | 9.5 | 10.3 weighted events per 10 s, longest silence 3.1 s; 5 runs of typing/ticks count once (27 sounds) |
| variety | 1.0 | 36 source recordings, 7 families in 46 sounds (runs and interface sounds not counted) |
| hierarchy | 10.0 | 9.8 dB between the loud and the quiet sounds |
| headroom | 10.0 | true peak -1.7 dBTP |
| loudness | 9.8 | final -14.0 LUFS is 1.2 dB UNDER the original (-12.8); where the original sounds the film is -1.2 dB: the ducking, the level match or the ceiling took it |
| balance | 7.0 | median event peak -15 dB vs the original around it, big sounds -16 dB (whole-track gap +14 LU) (23 event(s) on speech left to the speech axis) |
| audibility | 9.0 | 6 of 88 sounds sit more than 30 dB under the film's own sound in the mix (median -21 dB, after the ducking) |
| speech | 10.0 | 0 sound(s) in 0 moment(s) are within 3 dB of the voice or above it (0 above) even after ducking |
| low_end | 7.0 | 2 heavy sound(s) on top of existing bass |
| mono | 10.0 | the SFX track loses 0.6 dB when folded to mono (0 = the channels agree, 3 = unrelated, 6+ = parts cancel); 0 of 88 sounds lose more than 6 dB; the film loses 0.0 LU in mono against 0.0 LU for the original (+0.0 added) |

**FIX**: lowest axis 1.0 (every axis must reach 8; ok to show)

Three worst problems, fix only these, re-render, run again:
1. variety: 23 takes of the same recording family 'whoosh' (0.02s, 1.64s, 4.62s, 5.95s, 8.95s, 9.62s, 10.34s, 11.20s, 11.86s, 13.10s, 17.10s, 20.95s, 22.46s, 23.10s, 23.50s, 30.50s, 32.12s, 32.75s, 37.25s, 38.30s, 39.60s, 44.30s, 49.12s); mix in other sounds
2. variety: hit_3005_hp.wav is the source of 9 sounds (0.00s, 0.94s, 3.68s, 15.10s, 19.55s, 26.62s, 32.05s, 37.60s, 46.97s); a slice or a pitch step does not make it another sound
3. variety: hit_1143_hp.wav is the source of 3 sounds (16.20s, 31.90s, 42.45s); a slice or a pitch step does not make it another sound

Listen to these 4 moments, on headphones and then once on a phone speaker. This script cannot hear: they are the places where the numbers above are least certain, and none of them says that it sounds good:
  1.    0.00s  'hit x0.75': the first sound of the film: the hook. Listen for: does it land with the picture at once, and is it clearly there under the music or the voice?
  2.    4.62s  'wipe': brought 6 dB down to the perceived level of its role; also 'hit x0.85' at 3.68s: the highest peak of the film (-7 dBFS before the master). Listen for: a sound brought down that far can get lost: does it still carry its moment? / is it big without hurting on headphones, and does the music under it pump?
  3.   10.12s  the busiest two seconds (13 sounds). Listen for: is every sound still distinct, or does it turn to mud?
  4.   15.62s  'riser x0.60': its attack was moved 350 ms so that it lands on the moment; the quietest by perceived loudness among the sounds that are not ticks. Listen for: does the lead-in still read as part of the sound? / can it be heard at all?
  -> /tmp/claude-0/s/196359302746/scratchpad/result/listen_moments.wav: the 4 in this order, 3 s each

Still to judge by eye on review.png: character fit (each sound suits its picture), cleanliness (no mud in the low end under music/voice, nothing masks speech), taste (designed, not sprayed on).