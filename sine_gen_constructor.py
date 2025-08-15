import copy
import scipy
import numpy as np
from scipy import signal

# sampling_rate = 48000  # TODO make this available from config
sampling_rate = {{config["config"]["sampling_rate"]}}
timestep = 0.01
sig_len = int(timestep * sampling_rate * 2)
counter = (
    np.arange(timestep * sampling_rate).astype(np.float64) / sampling_rate
)
counter_interleaved = np.array(list(zip(counter, counter))).flatten()

zeros = np.zeros(sig_len)

stereo_out = (True, False)  # left/right

keys_pressed = {}

# keyboard version
keyboard = True
keys_pressed_time = {}

amplitude = 1000


def square_plus_saw(t):
    return np.sum(np.array([scipy.signal.square(t), scipy.signal.sawtooth(t)]), axis=0)


signal_funcs = [
    np.sin, 
    scipy.signal.sawtooth, 
    scipy.signal.square, 
    square_plus_saw
]
signal_func_idx = 0
signal_func = signal_funcs[signal_func_idx]


class Synth():

    def __init__(self, wave, unison=None, detune=None):
        if unison or detune:
            self.set_unison_detune(wave, unison, detune)
        else:
            self.wave = wave

    def set_unison_detune(self, wave, unison, detune):
        detune_freqs = np.linspace(1. - detune, 1. + detune, unison)
        waves = np.zeros((unison, sig_len))

        def new_wave(t):
            for i in range(unison):
                waves[i, :] = wave(t * detune_freqs[i])
            return np.sum(waves, axis=0)

        self.wave = new_wave

unison = 13
detune = 0.6
synth = Synth(signal_func, unison, detune)

reset_synth = False

tmp = synth.wave(zeros)

# lowpass filter
low_pass_min = 60
low_pass_max = 5000
low_filter_params_list = []
for i in range(128):
    lp_val = (low_pass_max - low_pass_min) * (i / 127.0) + low_pass_min
    low_filter_params_list.append(
        signal.butter(3, lp_val, "low", fs=sampling_rate)
    )
low_filter_params = low_filter_params_list[64]
low_z = signal.lfilter_zi(*low_filter_params)
enable_lowpass = False

# highpass filter
high_pass_min = 60
high_pass_max = 5000
high_filter_params_list = []
for i in range(128):
    lp_val = (high_pass_max - high_pass_min) * (i / 127.0) + high_pass_min
    high_filter_params_list.append(
        signal.butter(3, lp_val, "high", fs=sampling_rate)
    )
high_filter_params = high_filter_params_list[64]
high_z = signal.lfilter_zi(*high_filter_params)
enable_highpass = False
