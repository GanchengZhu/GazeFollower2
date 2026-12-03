# Prosaccade & Antisaccade Eye-Tracking Experiment (Gap / Overlap)

> Built with **GazeFollower2 Web SDK v2.4.0** + **jsPsych 7.3.4** — 100% browser-based webcam eye tracking with automatic 8-column `.xlsx` gaze recording, trigger markers, and Python analysis/replay pipeline.

---

## 🚀 Live Experiment Page

[![Run Live Experiment](https://img.shields.io/badge/Run%20Live%20Experiment-Prosaccade%20%26%20Antisaccade-2563EB?style=for-the-badge&logo=googlechrome&logoColor=white)](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)
[![Main SDK Demo](https://img.shields.io/badge/Main%20Demo-GazeFollower2-00B050?style=for-the-badge)](https://ganchengzhu.github.io/GazeFollower2/)

> **👉 Open Live Experiment Directly**: **[https://ganchengzhu.github.io/GazeFollower2/antisaccade/](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)**

---

## 🎬 Gaze Replay Video (`001_antisaccade_gaze_replay.mp4`)

<p align="center">
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/replay.html" title="Click to watch full 94s HD MP4 replay">
    <img src="./001_antisaccade_gaze_replay_preview.gif" alt="Prosaccade & Antisaccade Eye-Tracking Replay" width="92%" />
  </a>
</p>

<p align="center">
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/replay.html"><b>▶ Watch Full 94s HD Video Player</b></a>
  &nbsp;|&nbsp;
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/001_antisaccade_gaze_replay.mp4"><b>⬇ Direct MP4</b></a>
</p>

---

## 📊 Sample Results & Spatial Quality Control

<p align="center">
  <img src="./fig1_antisaccade_nature.png" alt="Prosaccade & Antisaccade Gap/Overlap Results" width="92%" />
</p>
<p align="center">
  <img src="./fig2_spatial_qc_nature.png" alt="Spatial Quality Control" width="92%" />
</p>

---

## Paradigm & Architecture

- **Conditions**: 2 (Task: **Prosaccade** vs. **Antisaccade**) × 2 (Timing: **Gap 200 ms** vs. **Overlap 200 ms**) × 2 (Side: Left vs. Right).
- **Zero Local Binaries**: Loads `@gazefollower/web@2.4.0` directly from jsDelivr CDN (no local `dist/` or `models/` needed).
- **Calibration**: Fullscreen 13-point click calibration before formal blocks.
- **8-Column Gaze Export (`.xlsx`)**:
  `timestamp`, `gaze_x`, `gaze_y`, `left_openness`, `right_openness`, `left_iris`, `right_iris`, `trigger`

## Files Included

| File | Description |
| :--- | :--- |
| `index.html` | Complete self-contained jsPsych 7.3.4 + GazeFollower2 v2.4.0 experiment page |
| `001_antisaccade_gaze_replay.mp4` | Real webcam eye-tracking trial replay video |
| `001_antisaccade_gaze.xlsx` | Sample 8-column continuous gaze recording |
| `001_antisaccade_trial_metrics.csv` | Extracted trial-level saccade latency & accuracy metrics |
| `analyze_antisaccade.py` | Python analysis & publication-grade figure generation script |
| `render_gaze_replay_video.py` | Python gaze trajectory replay video renderer |
| `fig1_antisaccade_nature.png` / `.pdf` | Saccade latency, direction error rate & gap-effect analysis figure |
| `fig2_spatial_qc_nature.png` / `.pdf` | Spatial fixation & target landing QC figure |
| `start_debug.bat` / `start_debug.command` | One-click local HTTP debug server launchers for Windows & macOS |

## Local Debugging (Optional)

- **Windows**: Double-click `start_debug.bat`
- **macOS**: Double-click `start_debug.command`
