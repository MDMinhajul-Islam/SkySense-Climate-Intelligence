# Video verification

Verified from generated artifacts on 8 December 2026.

## Outputs

- `SkySense_Climate_Intelligence_Final_Demo.mp4`: 118.00 seconds; 1920×1080; 30 FPS; H.264 video; AAC 48 kHz synthetic narration; burned English subtitles.
- `SkySense_Climate_Intelligence_No_Voice.mp4`: 118.00 seconds; 1920×1080; 30 FPS; H.264 video; no audio track; burned English subtitles.
- `SkySense_Climate_Intelligence_Thumbnail.jpg`: 1280×720, 61,198 bytes.

## Evidence verification

- Browser capture: 236 actual 1920×1080 frames from the local Streamlit dashboard and public GitHub evidence, sampled at 2 FPS over 118 seconds.
- Subtitles: 26 synchronized entries from 00:00:00.000 through 00:01:58.000.
- Narration: Windows synthetic text-to-speech; no developer voice imitation.
- Audio quality: narration is loudness-normalized to a -16 LUFS target with a -1.5 dB true-peak ceiling; final `volumedetect` measured -18.7 dB mean and -1.5 dB maximum sample level.
- One-day ensemble RMSE 2.656 °C and 20.1% reduction versus persistence were checked against `ensemble_comparison.csv`.
- LSTM RMSE 2.490 °C, matched-persistence RMSE 2.789 °C, and 10.7% reduction were checked against `deep_learning_metrics.json`.
- The LSTM narration explicitly states that it uses a separate 3,596-sequence population.
- No operational or long-term climate-change claim is made.

## Deployment status

The public Streamlit deployment was not available because OAuth authorization was not granted. The recording therefore uses the verified local dashboard, as permitted by the production brief. No live URL is shown or fabricated.

## Encoder details

Voiced video stream: `Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuvj420p(pc, bt470bg/unknown/unknown, progressive), 1920x1080 [SAR 1:1 DAR 16:9], 268 kb/s, 30 fps, 30 tbr, 15360 tbn (default)`

Voiced audio stream: `Stream #0:1[0x2](und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 167 kb/s (default)`

No-voice video stream: `Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuvj420p(pc, bt470bg/unknown/unknown, progressive), 1920x1080 [SAR 1:1 DAR 16:9], 268 kb/s, 30 fps, 30 tbr, 15360 tbn (default)`
