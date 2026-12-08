"""
Real-Time Gaze Replay Video Renderer for Prosaccade / Antisaccade (Gap & Overlap)
Reconstructs the exact jsPsych experiment stimuli from 001_antisaccade_gaze.xlsx triggers
and overlays real-time gaze cursor, fading saccade trail, trial HUD, and live horizontal trace.

Output: 001_antisaccade_gaze_replay.mp4 (1536x864 @ 30 fps, H.264 yuv420p)
"""

import subprocess
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

# =============================================================================
# 1. Configuration & Load Data
# =============================================================================
INPUT_XLSX = '001_antisaccade_gaze.xlsx'
METRICS_CSV = '001_antisaccade_trial_metrics.csv'
OUTPUT_MP4 = '001_antisaccade_gaze_replay.mp4'

W, H = 1536, 864
FPS = 30.0
CX, CY = W // 2, H // 2          # (768, 432)
LEFT_X = int(round(W * 0.20))    # 307
RIGHT_X = int(round(W * 0.80))   # 1229

BG_COLOR = (244, 245, 247)       # #f4f5f7
NPG_RED = (230, 75, 53)          # #E64B35
NPG_CYAN = (77, 187, 213)        # #4DBBD5
NPG_TEAL = (0, 160, 135)         # #00A087
NPG_NAVY = (60, 84, 136)         # #3C5488
NPG_SLATE = (132, 145, 180)      # #8491B4
DOT_RED = (220, 38, 38)          # #dc2626
TEXT_DARK = (31, 41, 55)         # #1f2937
TEXT_MUTED = (107, 114, 128)     # #6b7280

df = pd.read_excel(INPUT_XLSX, sheet_name='GazeData')
metrics_df = pd.read_csv(METRICS_CSV)

t_raw = df['timestamp'].values.astype(float)
x_raw = df['gaze_x'].values.astype(float)
y_raw = df['gaze_y'].values.astype(float)
trig_raw = df['trigger'].values.astype(int)

t_start_all = t_raw[0]
t_end_all = t_raw[-1]

TARGET_MAP = {
    201: ('Prosaccade', 'Gap', 'Left'),
    202: ('Prosaccade', 'Gap', 'Right'),
    203: ('Prosaccade', 'Overlap', 'Left'),
    204: ('Prosaccade', 'Overlap', 'Right'),
    211: ('Antisaccade', 'Gap', 'Left'),
    212: ('Antisaccade', 'Gap', 'Right'),
    213: ('Antisaccade', 'Overlap', 'Left'),
    214: ('Antisaccade', 'Overlap', 'Right'),
}

fix_idxs = np.where(trig_raw == 100)[0]
gap_idxs = np.where(trig_raw == 110)[0]
tgt_idxs = np.where(np.isin(trig_raw, list(TARGET_MAP.keys())))[0]
end_idxs = np.where(trig_raw == 250)[0]

# Build structured trial timeline
trials = []
for i, (fi, ti, ei) in enumerate(zip(fix_idxs, tgt_idxs, end_idxs)):
    code = int(trig_raw[ti])
    task, paradigm, side = TARGET_MAP[code]
    t_fix = t_raw[fi]
    t_tgt = t_raw[ti]
    t_end = t_raw[ei]
    t_iti_end = t_end + 700.0

    # Find gap onset if Gap paradigm
    t_gap = None
    if paradigm == 'Gap':
        cand = gap_idxs[(gap_idxs > fi) & (gap_idxs < ti)]
        t_gap = t_raw[cand[0]] if len(cand) > 0 else (t_fix + 900.0)

    mrow = metrics_df.iloc[i]
    trials.append({
        'num': i + 1,
        'block': 1 if task == 'Prosaccade' else 2,
        'task': task,
        'paradigm': paradigm,
        'side': side,
        'code': code,
        't_fix': t_fix,
        't_gap': t_gap,
        't_tgt': t_tgt,
        't_fix_off': t_gap if paradigm == 'Gap' else (t_tgt + 200.0),
        't_end': t_end,
        't_iti_end': t_iti_end,
        'outcome': str(mrow['outcome']),
        'srt_ms': float(mrow['srt_ms']) if pd.notna(mrow['srt_ms']) else np.nan,
        'correction_ms': float(mrow['correction_ms']) if pd.notna(mrow['correction_ms']) else np.nan,
        'baseline_x': float(mrow['baseline_x']),
    })

# =============================================================================
# 2. Load Fonts (Chinese + English crisp support on Windows)
# =============================================================================
def load_font(paths, size):
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()

FONT_BOLD_PATHS = [
    r'C:\Windows\Fonts\msyhbd.ttc',
    r'C:\Windows\Fonts\arialbd.ttf',
    r'C:\Windows\Fonts\simhei.ttf',
]
FONT_REG_PATHS = [
    r'C:\Windows\Fonts\msyh.ttc',
    r'C:\Windows\Fonts\arial.ttf',
]

f_title = load_font(FONT_BOLD_PATHS, 28)
f_sub = load_font(FONT_REG_PATHS, 20)
f_hud_b = load_font(FONT_BOLD_PATHS, 18)
f_hud = load_font(FONT_REG_PATHS, 17)
f_small_b = load_font(FONT_BOLD_PATHS, 14)
f_small = load_font(FONT_REG_PATHS, 13)

# =============================================================================
# 3. Uniform 30.00 FPS Timeline & Interpolated Gaze
# =============================================================================
total_dur_ms = t_end_all - t_start_all
n_frames = int(np.ceil((total_dur_ms / 1000.0) * FPS)) + 1
t_frames = t_start_all + np.arange(n_frames) * (1000.0 / FPS)

gx_frames = np.interp(t_frames, t_raw, x_raw)
gy_frames = np.interp(t_frames, t_raw, y_raw)

# =============================================================================
# 4. Helper Drawing Functions
# =============================================================================
def draw_rounded_pill(draw, box, fill, text, font, text_color=(255, 255, 255), radius=10):
    draw.rounded_rectangle(box, radius=radius, fill=fill)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (box[0] + box[2] - tw) / 2
    ty = (box[1] + box[3] - th) / 2 - 2
    draw.text((tx, ty), text, font=font, fill=text_color)

def get_trial_at_time(t_ms):
    for tr in trials:
        if tr['t_fix'] <= t_ms < tr['t_iti_end']:
            return tr
    return None

def draw_dashed_circle(draw, cx, cy, r, color, width=3, segments=16):
    for s in range(segments):
        if s % 2 == 0:
            a0 = s * (360.0 / segments)
            a1 = (s + 0.72) * (360.0 / segments)
            draw.arc([cx - r, cy - r, cx + r, cy + r], start=a0, end=a1, fill=color, width=width)

# =============================================================================
# 5. Stream Rendered Frames Directly to FFmpeg (H.264 MP4)
# =============================================================================
ffmpeg_cmd = [
    'ffmpeg', '-y',
    '-f', 'rawvideo',
    '-vcodec', 'rawvideo',
    '-s', f'{W}x{H}',
    '-pix_fmt', 'rgb24',
    '-r', f'{FPS:.2f}',
    '-i', '-',
    '-an',
    '-vcodec', 'libx264',
    '-preset', 'fast',
    '-crf', '18',
    '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart',
    OUTPUT_MP4
]

print(f'Rendering {n_frames} frames ({total_dur_ms/1000:.2f} s @ {FPS:.0f} fps) -> {OUTPUT_MP4} ...')
proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

TRAIL_LEN = 12  # ~400 ms fading comet trail
OSC_W, OSC_H = 390, 104
OSC_X0, OSC_Y0 = W - OSC_W - 22, H - OSC_H - 18
OSC_WIN_MS = 5000.0

for fi in range(n_frames):
    t_now = t_frames[fi]
    elapsed_s = (t_now - t_start_all) / 1000.0
    gx, gy = float(gx_frames[fi]), float(gy_frames[fi])

    # Base RGBA image for smooth alpha compositing
    img = Image.new('RGBA', (W, H), BG_COLOR + (255,))
    draw = ImageDraw.Draw(img, 'RGBA')

    tr = get_trial_at_time(t_now)

    # -------------------------------------------------------------------------
    # A. Experiment Stimulus Layer
    # -------------------------------------------------------------------------
    if tr is None:
        # Pre-Block 1 or Inter-Block Transition Card
        if t_now < trials[0]['t_fix']:
            card_title = 'Block 1 / 2 · Prosaccade Task'
            card_sub = 'Look directly AT the red dot as quickly and accurately as possible · Starting soon'
            badge_col = NPG_NAVY
        elif t_now < trials[16]['t_fix']:
            card_title = 'Block 2 / 2 · Antisaccade Task'
            card_sub = 'Rule change: Resist looking at the red dot — look to the mirror-opposite side!'
            badge_col = NPG_RED
        else:
            card_title = 'Experiment Complete (32 / 32 Trials)'
            card_sub = 'Participant 001 · All eye-tracking data saved'
            badge_col = NPG_TEAL

        cx0, cy0, cx1, cy1 = W // 2 - 410, H // 2 - 90, W // 2 + 410, H // 2 + 90
        draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=16, fill=(255, 255, 255, 235), outline=(220, 224, 230, 255), width=2)
        draw.rounded_rectangle([cx0, cy0, cx1, cy0 + 8], radius=4, fill=badge_col + (255,))
        tb = draw.textbbox((0, 0), card_title, font=f_title)
        draw.text(((W - (tb[2] - tb[0])) / 2, cy0 + 38), card_title, font=f_title, fill=TEXT_DARK)
        sb = draw.textbbox((0, 0), card_sub, font=f_sub)
        draw.text(((W - (sb[2] - sb[0])) / 2, cy0 + 98), card_sub, font=f_sub, fill=TEXT_MUTED)

        phase_text = 'Instruction'
        phase_col = NPG_SLATE
    else:
        # Determine active stimulus elements
        fix_on = (tr['t_fix'] <= t_now < tr['t_fix_off'])
        dot_on = (tr['t_tgt'] <= t_now < tr['t_end'])

        if fix_on and dot_on:
            phase_text = 'Overlap (+ & ●)'
            phase_col = NPG_NAVY
        elif fix_on:
            phase_text = 'Fixation (+)'
            phase_col = NPG_SLATE
        elif (tr['paradigm'] == 'Gap') and (tr['t_gap'] <= t_now < tr['t_tgt']):
            phase_text = 'Gap (200ms Blank)'
            phase_col = NPG_CYAN
        elif dot_on:
            phase_text = f"Target ({tr['side']})"
            phase_col = NPG_RED
        else:
            phase_text = 'ITI (Blank)'
            phase_col = (156, 163, 175)

        # Draw central fixation cross '+' (40x40 px, stroke 4 px)
        if fix_on:
            draw.rectangle([CX - 20, CY - 2, CX + 20, CY + 2], fill=(17, 17, 17, 255))
            draw.rectangle([CX - 2, CY - 20, CX + 2, CY + 20], fill=(17, 17, 17, 255))

        # Draw peripheral red dot (diameter 36 px) + subtle goal ring for Antisaccade
        if dot_on:
            dot_x = LEFT_X if tr['side'] == 'Left' else RIGHT_X
            goal_x = dot_x if tr['task'] == 'Prosaccade' else (RIGHT_X if tr['side'] == 'Left' else LEFT_X)

            if tr['task'] == 'Antisaccade':
                draw_dashed_circle(draw, goal_x, CY, 25, NPG_TEAL + (130,), width=3, segments=16)
                gb = draw.textbbox((0, 0), 'GOAL', font=f_small_b)
                draw.text((goal_x - (gb[2] - gb[0]) / 2, CY + 32), 'GOAL', font=f_small_b, fill=NPG_TEAL + (160,))

            # Subtle halo + crisp 36px red circle
            draw.ellipse([dot_x - 22, CY - 22, dot_x + 22, CY + 22], fill=DOT_RED + (35,))
            draw.ellipse([dot_x - 18, CY - 18, dot_x + 18, CY + 18], fill=DOT_RED + (255,))

    # -------------------------------------------------------------------------
    # B. Real-Time Gaze Trail & Cursor Layer
    # -------------------------------------------------------------------------
    # Dynamic cursor color: highlight Antisaccade error dip in vermilion red
    gaze_col = NPG_TEAL
    if tr is not None and tr['task'] == 'Antisaccade' and t_now >= tr['t_tgt']:
        stim_dir = -1.0 if tr['side'] == 'Left' else 1.0
        if (gx - tr['baseline_x']) * stim_dir >= 100.0:
            gaze_col = NPG_RED

    # Fading comet trail
    start_k = max(0, fi - TRAIL_LEN)
    for k in range(start_k, fi):
        frac = (k - start_k + 1) / float(TRAIL_LEN)
        alpha = int(20 + 170 * (frac ** 1.6))
        width = max(2, int(round(2 + 5 * frac)))
        p0 = (float(gx_frames[k]), float(gy_frames[k]))
        p1 = (float(gx_frames[k + 1]), float(gy_frames[k + 1]))
        draw.line([p0, p1], fill=gaze_col + (alpha,), width=width)

    # Outer translucent halo + inner dot + white ring
    draw.ellipse([gx - 24, gy - 24, gx + 24, gy + 24], fill=gaze_col + (55,), outline=gaze_col + (180,), width=2)
    draw.ellipse([gx - 8, gy - 8, gx + 8, gy + 8], fill=gaze_col + (245,), outline=(255, 255, 255, 255), width=2)

    # -------------------------------------------------------------------------
    # C. Top Scientific HUD Strip
    # -------------------------------------------------------------------------
    draw.rectangle([0, 0, W, 56], fill=(255, 255, 255, 232))
    draw.line([(0, 56), (W, 56)], fill=(226, 232, 240, 255), width=1)

    draw.text((22, 16), 'Subj 001', font=f_hud_b, fill=TEXT_DARK)

    if tr is not None:
        blk_txt = 'Block 1 · Prosaccade' if tr['block'] == 1 else 'Block 2 · Antisaccade'
        blk_col = NPG_NAVY if tr['block'] == 1 else NPG_RED
        draw_rounded_pill(draw, [120, 12, 385, 44], blk_col + (255,), blk_txt, f_small_b, radius=8)

        draw.text((402, 16), f"Trial {tr['num']:02d} / 32", font=f_hud_b, fill=TEXT_DARK)

        par_col = NPG_RED if tr['paradigm'] == 'Gap' else NPG_NAVY
        par_txt = 'GAP (200ms)' if tr['paradigm'] == 'Gap' else 'OVERLAP (200ms)'
        draw_rounded_pill(draw, [532, 12, 682, 44], par_col + (225,), par_txt, f_small_b, radius=8)

        draw_rounded_pill(draw, [696, 12, 855, 44], phase_col + (235,), phase_text, f_small_b, radius=8)

        # Show trial outcome badge once SRT is reached
        if not np.isnan(tr['srt_ms']) and (t_now >= tr['t_tgt'] + tr['srt_ms']):
            if tr['outcome'] == 'Correct':
                out_txt = f"Correct · SRT {tr['srt_ms']:.0f} ms"
                out_col = NPG_TEAL
            elif tr['outcome'] == 'Self-Corrected Error':
                if not np.isnan(tr['correction_ms']) and (t_now >= tr['t_tgt'] + tr['correction_ms']):
                    out_txt = f"Self-Corrected · {tr['srt_ms']:.0f}→{tr['correction_ms']:.0f} ms"
                    out_col = NPG_NAVY
                else:
                    out_txt = f"Error Dip · {tr['srt_ms']:.0f} ms"
                    out_col = NPG_RED
            else:
                out_txt = 'Anticipatory / Fix Break'
                out_col = NPG_SLATE
            draw_rounded_pill(draw, [872, 12, 1140, 44], out_col + (235,), out_txt, f_small_b, radius=8)
    else:
        draw_rounded_pill(draw, [120, 12, 340, 44], NPG_SLATE + (230,), 'Experiment Transition', f_small_b, radius=8)

    # Top-right clock & gaze coordinates
    info_right = f"t = {elapsed_s:5.2f} s   |   Gaze ({gx:6.1f}, {gy:5.1f})"
    rb = draw.textbbox((0, 0), info_right, font=f_hud)
    draw.text((W - (rb[2] - rb[0]) - 22, 16), info_right, font=f_hud, fill=TEXT_DARK)

    # -------------------------------------------------------------------------
    # D. Bottom-Right Live Horizontal Gaze Mini-Oscilloscope (5 s rolling window)
    # -------------------------------------------------------------------------
    draw.rounded_rectangle(
        [OSC_X0, OSC_Y0, OSC_X0 + OSC_W, OSC_Y0 + OSC_H],
        radius=10, fill=(255, 255, 255, 228), outline=(203, 213, 225, 255), width=1
    )
    draw.text((OSC_X0 + 10, OSC_Y0 + 6), 'Live Horizontal Gaze X (5 s)', font=f_small_b, fill=TEXT_DARK)

    px0, py0 = OSC_X0 + 10, OSC_Y0 + 26
    pw, ph = OSC_W - 20, OSC_H - 34

    # Reference lines (Left 20%, Center 50%, Right 80%)
    def x_to_oy(val_x):
        norm = np.clip((val_x - 150.0) / 1300.0, 0.0, 1.0)
        return py0 + ph * (1.0 - norm)

    y_mid = x_to_oy(CX)
    y_l = x_to_oy(LEFT_X)
    y_r = x_to_oy(RIGHT_X)
    draw.line([(px0, y_mid), (px0 + pw, y_mid)], fill=(148, 163, 184, 140), width=1)
    draw.line([(px0, y_l), (px0 + pw, y_l)], fill=NPG_TEAL + (80,), width=1)
    draw.line([(px0, y_r), (px0 + pw, y_r)], fill=NPG_RED + (80,), width=1)
    draw.text((px0 + 2, y_r - 12), 'R', font=f_small, fill=NPG_RED + (180,))
    draw.text((px0 + 2, y_l - 2), 'L', font=f_small, fill=NPG_TEAL + (180,))

    # Plot rolling 5 s trace
    t_win_start = t_now - OSC_WIN_MS
    m_osc = (t_raw >= t_win_start) & (t_raw <= t_now)
    ts_osc = t_raw[m_osc]
    xs_osc = x_raw[m_osc]
    tr_osc = trig_raw[m_osc]

    if len(ts_osc) >= 2:
        pts = []
        for tt, xx, tg in zip(ts_osc, xs_osc, tr_osc):
            ox = px0 + ((tt - t_win_start) / OSC_WIN_MS) * pw
            oy = x_to_oy(xx)
            pts.append((ox, oy))
            if tg in TARGET_MAP:
                draw.line([(ox, py0), (ox, py0 + ph)], fill=NPG_RED + (130,), width=1)
        draw.line(pts, fill=TEXT_DARK + (235,), width=2)
        draw.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3], fill=gaze_col + (255,))

    # Write raw RGB bytes to ffmpeg
    proc.stdin.write(img.convert('RGB').tobytes())

proc.stdin.close()
stderr_out = proc.stderr.read().decode('utf-8', errors='ignore')
ret = proc.wait()
if ret != 0:
    print('FFmpeg error:', stderr_out[-1000:])
    raise RuntimeError(f'FFmpeg exited with code {ret}')

print(f'Successfully generated {OUTPUT_MP4} ({n_frames} frames, {total_dur_ms/1000:.2f} s)!')
