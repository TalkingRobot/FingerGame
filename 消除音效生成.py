import numpy as np
import scipy.io.wavfile as wav

# 采样率
rate = 44100  
duration = 1.5  # 持续时间（秒）
t = np.linspace(0, duration, int(rate * duration), endpoint=False)

# 生成基本电子音（高频震荡）
base_freq = 1500  # 基础频率
mod_freq = 50  # 震荡频率
waveform = np.sin(2 * np.pi * base_freq * t) * np.exp(-3 * t)  # 指数衰减

# 添加金属噪声（高频失真）
metal_noise = np.random.uniform(-0.3, 0.3, size=t.shape)
waveform += metal_noise * np.exp(-2 * t)

# 添加电音蒸发效果（频率上升的扫频）
sweep_wave = np.sin(2 * np.pi * (200 + 3000 * t**2) * t) * np.exp(-4 * t)
waveform += sweep_wave

# 归一化到 16-bit PCM 范围
waveform = np.int16(waveform / np.max(np.abs(waveform)) * 32767)

# 保存音频文件
audio_path = "/home/c/桌面/metal_electro_evaporate.wav"
wav.write(audio_path, rate, waveform)

audio_path
