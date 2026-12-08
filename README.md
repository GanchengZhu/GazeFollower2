<div align="center">
  <img src="./gazefollower.png" alt="GazeFollower2 Logo" width="110" />
  <h1>GazeFollower2</h1>
  <p>
    <strong>High-Precision, Client-Side Webcam Eye Tracking SDK for Modern Browsers</strong>
  </p>
  <p>
    100% in-browser inference &middot; Zero specialized hardware &middot; Privacy-first &middot; WebGPU accelerated
  </p>

  <p>
    <a href="https://ganchengzhu.github.io/GazeFollower2/">
      <img src="https://img.shields.io/badge/Live%20Demo-Interactive-10B981?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Live Demo" />
    </a>
    <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/">
      <img src="https://img.shields.io/badge/Live%20Experiment-Antisaccade%20(jsPsych)-2563EB?style=for-the-badge&logo=javascript&logoColor=white" alt="Antisaccade Experiment" />
    </a>
    <a href="https://gazefollower.com">
      <img src="https://img.shields.io/badge/Website-gazefollower.com-0F172A?style=for-the-badge&logo=vercel&logoColor=white" alt="Official Website" />
    </a>
    <a href="https://www.npmjs.com/package/@gazefollower/web">
      <img src="https://img.shields.io/badge/npm-@gazefollower%2Fweb%20v2.4.0-CB3837?style=for-the-badge&logo=npm&logoColor=white" alt="npm package" />
    </a>
  </p>

  <p>
    <a href="#-live-demos--experiment-replay">Live Demos</a>
    &nbsp;&middot;&nbsp;
    <a href="#-key-features">Features</a>
    &nbsp;&middot;&nbsp;
    <a href="#-tips-for-best-tracking-accuracy">Accuracy Tips</a>
    &nbsp;&middot;&nbsp;
    <a href="#-quick-start">Quick Start</a>
    &nbsp;&middot;&nbsp;
    <a href="#-telemetry-output">Telemetry</a>
    &nbsp;&middot;&nbsp;
    <a href="#-links--support">Support</a>
  </p>
</div>

---

## 🎬 Live Demos & Experiment Replay

Try **GazeFollower2** directly in your browser—no installation required:

- **Interactive Eye-Tracking Demo**: [https://ganchengzhu.github.io/GazeFollower2/](https://ganchengzhu.github.io/GazeFollower2/)
- **Prosaccade & Antisaccade Psychology Experiment (Gap / Overlap &middot; jsPsych 7.3.4)**: [https://ganchengzhu.github.io/GazeFollower2/antisaccade/](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)

Below is a real webcam eye-tracking replay recorded from the live **Prosaccade & Antisaccade** experiment powered by **GazeFollower2 + jsPsych 7.3.4** (loaded directly via CDN with zero local model assets):

<p align="center">
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/replay.html" title="Watch full 94s HD MP4 replay">
    <img src="./antisaccade/001_antisaccade_gaze_replay_preview.gif" alt="Prosaccade and Antisaccade Real Webcam Eye-Tracking Replay" width="88%" />
  </a>
</p>

<p align="center">
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/replay.html"><b>▶ Watch Full 94s HD Replay (1536&times;864, 30 FPS)</b></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/"><b>🧪 Try the Live Experiment</b></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://ganchengzhu.github.io/GazeFollower2/antisaccade/001_antisaccade_gaze_replay.mp4"><b>⬇ Download MP4</b></a>
</p>

<details>
<summary><b>📊 View Sample Analysis Figures (Saccade Latency, Accuracy & Spatial QC)</b></summary>
<br />
<p align="center">
  <img src="./antisaccade/fig1_antisaccade_nature.png" alt="Prosaccade and Antisaccade Behavioral and Eye-Tracking Analysis" width="88%" />
</p>
<p align="center">
  <img src="./antisaccade/fig2_spatial_qc_nature.png" alt="Spatial Calibration and Gaze Trajectory Quality Control" width="88%" />
</p>
<p align="center">
  Full experiment source code, sample dataset (<code>001_antisaccade_gaze.xlsx</code>), and Python analysis/replay scripts are available in <a href="./antisaccade/"><code>./antisaccade/</code></a>.
</p>
</details>

---

## ✨ Key Features

| Capability | Description |
| :--- | :--- |
| **Zero Hardware Dependency** | Runs with any standard built-in or USB webcam via browser `getUserMedia`—no infrared eye tracker needed. |
| **WebGPU & WASM Acceleration** | Automatically leverages **WebGPU** in supported Chromium browsers for smooth 30–60 FPS tracking, with seamless WASM fallback. |
| **Zero-Config CDN Loading** | Single ES Module import automatically resolves runtime and vision dependencies—no manual `<script>` boilerplate. |
| **Flexible Calibration Modes** | Supports `5-point`, `9-point`, `13-point`, `20-point`, `28-point`, random grid, and continuous smooth pursuit calibration. |
| **Research-Grade Telemetry** | Real-time viewport coordinates, bilateral eye openness, iris size, blink detection, 3D head pose, face distance, and frame quality flags. |
| **jsPsych & PsychoJS Ready** | Drop-in integration for online cognitive psychology, neuroscience, and UX studies. |
| **Privacy First** | 100% client-side execution. Raw camera video frames never leave the participant's device. |

---

## 🎯 Tips for Best Tracking Accuracy

Webcam eye tracking quality depends heavily on browser acceleration, head stability, framing, and lighting. Follow these best practices to achieve optimal spatial accuracy and frame rate:

| Factor | Recommended Setup | Why It Matters |
| :--- | :--- | :--- |
| **Browser & GPU** | Latest **Google Chrome** or **Edge** with **WebGPU** enabled | Offloads neural inference to the GPU for higher FPS (30–60 FPS) and lower latency compared to CPU/WASM fallback. Check `chrome://gpu` to confirm WebGPU and hardware acceleration are active. |
| **Head Stability** | Keep your head **steady**; avoid large or sudden movements | Large head rotations (`yaw`, `pitch`, `roll`) or abrupt forward/backward shifts degrade calibration mapping. Move your eyes naturally rather than turning your head. |
| **Face-to-Frame Ratio** | Face height should cover **25%–45%** of the camera frame (~45–65 cm away) | **Too small (< 20%)** leaves too few pixels in the eye region for accurate iris estimation. **Too large (> 55%)** risks clipping your eyes near screen edges and increases perspective distortion. |
| **Lighting** | **Even, front-facing** ambient light | Avoid bright windows or lamps directly behind you (backlighting), harsh side shadows, or strong specular reflections on eyeglasses. |
| **Camera Placement** | Centered at the **top edge** of the monitor (720p / 1080p) | Keeps the optical axis aligned with the screen and minimizes extreme downward or sideways gaze angles. |
| **Calibration Hygiene** | Use **13-point** (or **9-point**) calibration and fixate cleanly | Look directly at the center of each target when clicking. Recalibrate whenever you change posture, screen distance, or room lighting. |

> **Tip for Researchers (v2.4.0):** Use the built-in `data.headPose`, `data.faceDistanceRatio`, `data.qualityScore`, and `data.qualityIssues` fields to display real-time participant posture prompts or filter low-quality trials automatically.

---

## ⚡ Quick Start

### Option 1: Direct CDN (ES Module)

```html
<script type="module">
  import GazeFollower2 from 'https://cdn.jsdelivr.net/npm/@gazefollower/web@2.4.0/dist/gazefollower2.min.js';

  async function main() {
    await GazeFollower2.register({
      project_key: 'YOUR_PROJECT_KEY',
      participant_id: 'sub-001',
    });

    GazeFollower2.setTrackingArea({
      x: window.innerWidth * 0.1,
      y: window.innerHeight * 0.1,
      width: window.innerWidth * 0.8,
      height: window.innerHeight * 0.8,
    });

    GazeFollower2.setGazeListener((data, timestamp) => {
      if (!data) return;
      console.log({
        x: Number(data.x.toFixed(1)),
        y: Number(data.y.toFixed(1)),
        valid: data.valid,
        qualityScore: data.qualityScore,
        isBlinking: data.isBlinking,
        headPose: data.headPose,
        faceDistanceRatio: data.faceDistanceRatio,
      });
    });

    await GazeFollower2.begin();
    GazeFollower2.startCalibration('13-point', 'click');
  }

  main();
</script>
```

### Option 2: npm

```bash
npm install @gazefollower/web@2.4.0
```

```js
import GazeFollower2 from '@gazefollower/web';
```

---

## 📡 Telemetry Output

Each callback invocation delivers a structured gaze sample:

| Field | Type | Description |
| :--- | :--- | :--- |
| `x`, `y` | `number` | Estimated gaze coordinates in viewport pixels |
| `valid` | `boolean` | Overall validity flag for the current sample |
| `qualityScore` | `number` | Normalized frame tracking quality score |
| `qualityIssues` | `string[]` | Diagnostic warnings (e.g., excessive head pose, poor framing, blink) |
| `isBlinking` | `boolean` | Real-time blink detection state |
| `leftOpenness`, `rightOpenness` | `number` | Bilateral eye openness metrics |
| `leftIrisSize`, `rightIrisSize` | `number` | Bilateral iris size estimates |
| `headPose` | `{ yaw, pitch, roll }` | Estimated 3D head orientation |
| `faceDistanceRatio` | `number` | Relative face scale indicator in the camera frame |

---

## 🔗 Links & Support

- **Interactive Live Demo**: [https://ganchengzhu.github.io/GazeFollower2/](https://ganchengzhu.github.io/GazeFollower2/)
- **Prosaccade & Antisaccade Experiment**: [https://ganchengzhu.github.io/GazeFollower2/antisaccade/](https://ganchengzhu.github.io/GazeFollower2/antisaccade/)
- **Official Website & Console**: [https://gazefollower.com](https://gazefollower.com)
- **npm Package**: [`@gazefollower/web`](https://www.npmjs.com/package/@gazefollower/web)
- **Support Email**: [support@gazefollower.com](mailto:support@gazefollower.com)
