# GazeFollower2 (Web SDK v2.4.1)

> **High-Precision Client-Side Webcam Eye Tracking for Modern Browsers**
> 轻量、高精度、纯浏览器端运行的网页摄像头眼动追踪 SDK — 视频帧 100% 本地处理，绝不上传云端

---

## 🚀 Live Demos (Try Instantly in Your Browser)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-GazeFollower2%20Interactive-00B050?style=for-the-badge&logo=googlechrome&logoColor=white)](https://ganchengzhu.github.io/GazeFollower2/)
[![Antisaccade Experiment](https://img.shields.io/badge/Live%20Experiment-Prosaccade%20%26%20Antisaccade%20(jsPsych)-2563EB?style=for-the-badge&logo=javascript&logoColor=white)](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)
[![Website](https://img.shields.io/badge/Official%20Site-gazefollower.com-0F172A?style=for-the-badge)](https://gazefollower.com)

> **👉 Interactive Eye-Tracking Live Demo**: **[https://ganchengzhu.github.io/GazeFollower2/](https://ganchengzhu.github.io/GazeFollower2/)**
>
> **👉 Prosaccade & Antisaccade Psychology Experiment (Gap / Overlap · jsPsych 7.3.4)**: **[https://ganchengzhu.github.io/GazeFollower2/antisaccade/](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)**

---

## 🎬 Real Experiment Replay: Prosaccade & Antisaccade (Gap / Overlap)

Below is a real webcam eye-tracking replay recorded from the **[Prosaccade & Antisaccade Live Experiment](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)** built with **GazeFollower2 v2.3.6 + jsPsych 7.3.4** (zero local `dist/` or `models/` required — loaded directly via CDN):

<p align="center">
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/replay.html" title="Click to watch full 94s HD MP4 replay">
    <img src="./antisaccade/001_antisaccade_gaze_replay_preview.gif" alt="Prosaccade & Antisaccade Real Webcam Eye-Tracking Replay (Click for Full 94s HD Video)" width="90%" />
  </a>
</p>

<p align="center">
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/replay.html"><b>▶ Watch Full 94s HD Video Player (1536×864, 30 FPS)</b></a>
  &nbsp;|&nbsp;
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/"><b>🧪 Try the Live Experiment Yourself</b></a>
  &nbsp;|&nbsp;
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/001_antisaccade_gaze_replay.mp4"><b>⬇ Direct MP4</b></a>
</p>

<details>
<summary>📊 View Sample Analysis Figures (Saccade Latency, Accuracy & Spatial QC)</summary>

<p align="center">
  <img src="./antisaccade/fig1_antisaccade_nature.png" alt="Prosaccade & Antisaccade Gap/Overlap Behavioral & Eye-Tracking Analysis" width="90%" />
</p>
<p align="center">
  <img src="./antisaccade/fig2_spatial_qc_nature.png" alt="Spatial Calibration & Gaze Trajectory Quality Control" width="90%" />
</p>

See full experiment source code, sample dataset (`001_antisaccade_gaze.xlsx`), and Python analysis/replay scripts in [`./antisaccade/`](./antisaccade/).

</details>

---

## Overview

**GazeFollower2** brings real-time webcam eye tracking directly to standard desktop and mobile browsers without requiring specialized infrared hardware. All video frames are processed locally on the user's device.

- **Zero Hardware Dependency**: Works with standard built-in or USB webcams via browser `getUserMedia`.
- **Built-in Whole-Head Preview Guide (v2.4.1)**: Draws an intuitive framing oval & shoulder cue on the camera preview that glows emerald (`#00B050`) when the participant enters the optimal viewing distance (`faceDistanceRatio ∈ [0.316, 0.400]`). Controllable via `showFaceGuide(bool)` and `getFaceGuideState()`.
- **Zero-Config Multi-CDN Loading (v2.4.1)**: Zero static external imports — dynamically fails over across China & Global CDNs (`jsdmirror` / `npmmirror` / `jsDelivr` / `unpkg`) for ONNX Runtime Web, MediaPipe Vision, Wasm GazeVault, and models.
- **Flexible Calibration**: Supports 5-point, 9-point, 13-point, 20-point, 28-point, random grid, and continuous smooth pursuit calibration modes.
- **Rich Gaze Telemetry, Head Pose & Quality Metadata**: Outputs viewport gaze coordinates (`x`, `y`), bilateral eye openness (`leftOpenness`, `rightOpenness`), iris size (`leftIrisSize`, `rightIrisSize`), blink flag (`isBlinking`), 3D head pose (`headPose: { yaw, pitch, roll }`), face distance (`faceDistanceRatio`), and research-grade quality metrics (`valid`, `qualityScore`, `qualityIssues`).
- **jsPsych & PsychoJS Ready**: Drop-in ES Module integration for online cognitive and behavioral experiments.
- **Privacy First**: Raw camera video streams never leave the browser.

---

## Quick Start

```html
<script type="module">
  import GazeFollower2 from 'https://cdn.jsdelivr.net/npm/@gazefollower2/web@2.4.1/dist/gazefollower2.min.js';

  async function main() {
    await GazeFollower2.register({
      project_key: 'YOUR_PROJECT_KEY',
      participant_id: 'sub-001'
    });

    GazeFollower2.setTrackingArea({
      x: window.innerWidth * 0.1,
      y: window.innerHeight * 0.1,
      width: window.innerWidth * 0.8,
      height: window.innerHeight * 0.8
    });

    GazeFollower2.setGazeListener((data, timestamp) => {
      if (data) {
        console.log(
          `x=${data.x.toFixed(1)}, y=${data.y.toFixed(1)}, ` +
          `valid=${data.valid}, q=${data.qualityScore}, blink=${data.isBlinking}, ` +
          `headPose=${JSON.stringify(data.headPose)}`
        );
      }
    });

    await GazeFollower2.begin();
    GazeFollower2.startCalibration('13-point', 'click');
  }

  main();
</script>
```

---

## Links & Support

- **Live Interactive Demo**: [https://ganchengzhu.github.io/GazeFollower2/](https://ganchengzhu.github.io/GazeFollower2/)
- **Live Prosaccade & Antisaccade Experiment**: [https://ganchengzhu.github.io/GazeFollower2/antisaccade/](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)
- **Official Website & Console**: [https://gazefollower.com](https://gazefollower.com)
- **npm Package**: `npm install @gazefollower2/web@2.4.1`
- **Support**: `support@gazefollower.com`
