if len(midi_out) > 0 and np.any(midi_out):
    print(midi_out, flush=True)
# if len(midi_sliders_out) > 0 and np.any(midi_sliders_out):
#     print(midi_sliders_out, flush=True)
for midi_event in midi_out:
    if midi_event[0] == 176:
        if midi_event[1] == 1: # volume
            amplitude = 1000. * midi_event[2] / 127.
        if midi_event[1] == 18: # unison
            unison = int(19. * midi_event[2] / 127.) + 1
            reset_synth = True
        if midi_event[1] == 20: # detune
            detune = 1. * midi_event[2] / 127.
            reset_synth = True
        if midi_event[1] == 17: # lpf
            lp_freq = int(5100. * midi_event[2] / 127.) + 400
        if midi_event[1] == 19: # hpf
            hp_freq = int(5100. * midi_event[2] / 127.) + 400
        elif midi_event[1] == 1: # modulation
            pass # TODO implement LFO
    elif midi_event[0] == 146:
        if midi_event[1] == 58:
            signal_func_idx += 1
            signal_func_idx %= 4
            signal_func = signal_funcs[signal_func_idx]
            reset_synth = True 
    elif midi_event[0] != 0:
        key = midi_event[1] - 8
        freq = 440. * np.power(2, (key-49)/12.)
        if midi_event[0] == 144:
            keys_pressed[key] = freq
        elif midi_event[0] == 128:
            if key in keys_pressed.keys():
                del keys_pressed[key]

if reset_synth:
    del synth
    synth = Synth(signal_func, unison, detune)
    reset_synth = False

if len(keys_pressed) == 0:
    res = zeros
else:
    freqs = keys_pressed.values()
    res = np.sum(
        [synth.wave(2 * np.pi * freq * counter_interleaved) for freq in freqs], axis=0
    )[:]

if not stereo_out[0]:
    for i in range(res.size):
        if i % 2 == 0:  # 0 for left
            res[i] = 0

if not stereo_out[1]:
    for i in range(res.size):
        if i % 2 == 1:  # 1 for right
            res[i] = 0

sine_wave[:] = (res * amplitude).astype(np.int16)
counter_interleaved += timestep
