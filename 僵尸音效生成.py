import numpy as np
from scipy.io.wavfile import write

# 采样率和时长
rate = 44100  
duration = 30  # 30秒
t = np.linspace(0, duration, int(rate * duration), endpoint=False)

# 五声音阶频率（C4, D4, E4, G4, A4）+ 高八度扩展
pentatonic_scale = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33]  # 添加 C5, D5

# 生成旋律（随机跳跃和节奏变化）
melody_freq = np.zeros_like(t)
base_beat_duration = 0.5  # 基础节拍 0.5 秒
samples_per_beat = int(rate * base_beat_duration)
beat_times = np.arange(0, duration, base_beat_duration)

for i, beat_start in enumerate(beat_times):
    # 随机选择音符
    note_idx = np.random.randint(0, len(pentatonic_scale))
    freq = pentatonic_scale[note_idx]
    
    # 随机延长或缩短音符持续时间（0.3 到 0.7 秒）
    beat_var = base_beat_duration * (0.6 + np.random.uniform(-0.3, 0.4))
    beat_samples = int(rate * beat_var)
    
    start_idx = int(beat_start * rate)
    end_idx = min(start_idx + beat_samples, len(t))
    
    # 偶尔加入休止符（10% 概率）
    if np.random.rand() < 0.1:
        melody_freq[start_idx:end_idx] = 0  # 静音
    else:
        melody_freq[start_idx:end_idx] = freq

# 主旋律波形（带幅度动态）
melody_wave = 0.35 * np.sin(2 * np.pi * melody_freq * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.1 * t))  # 动态幅度

# 次要和声（低频伴奏）
harmony_freq = melody_freq / 2  # 降一个八度
harmony_wave = 0.2 * np.sin(2 * np.pi * harmony_freq * t) * np.exp(-0.3 * t % 1)  # 衰减

# 低沉合成器音效（诡异氛围）
synth_wave = 0.4 * np.sin(2 * np.pi * 55 * t) + 0.3 * np.sin(2 * np.pi * 110 * t)

# 金属撞击声（随机触发，增强紧张感）
metal_hits = np.exp(-5 * t) * np.sin(2 * np.pi * 400 * t) * (np.random.rand(len(t)) > 0.995)

# 低音鼓点（不规则节奏）
bass_drum = 0.5 * np.sin(2 * np.pi * 60 * t) * (np.sin(2 * np.pi * 1.5 * t + np.random.rand()) > 0.85)

# 诡异回声（随机呢喃）
whisper = 0.15 * (np.random.rand(len(t)) - 0.5) * (np.random.rand(len(t)) > 0.99)

# 组合音轨
music_waveform = synth_wave + metal_hits + bass_drum + whisper + melody_wave + harmony_wave

# 归一化音频
music_waveform = np.int16(music_waveform / np.max(np.abs(music_waveform)) * 32767)

# 保存文件
audio_path = "/home/c/桌面/zombie_talisman_bgm_v2.wav"
write(audio_path, rate, music_waveform)

# 返回文件路径
print(f"Background music saved to: {audio_path}")
audio_path