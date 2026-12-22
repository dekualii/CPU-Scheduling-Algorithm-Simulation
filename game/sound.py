import array
import math
import pygame

SAMPLE_RATE = 44100


def _envelope(t, duration, attack=0.006, release=0.03):
    if t < attack and attack > 0:
        return 0.5 * (1.0 - math.cos(math.pi * (t / attack)))
    remaining = duration - t
    if remaining < release and release > 0:
        return 0.5 * (1.0 - math.cos(math.pi * (max(0.0, remaining) / release)))
    return 1.0


def _tone_sample(freq, t, wave="sine"):
    phase = 2.0 * math.pi * freq * t
    if wave == "warm":
        return math.sin(phase) * 0.82 + math.sin(phase * 2.0) * 0.14 + math.sin(phase * 3.0) * 0.04
    if wave == "soft_tri":
        return (2.0 / math.pi) * math.asin(math.sin(phase)) * 0.55 + math.sin(phase) * 0.45
    return math.sin(phase)


def _render_notes(notes, total_duration=None, master_volume=0.22):
    """Render a list of note tuples into 16-bit signed stereo PCM bytes.

    Each note tuple: (start_s, dur_s, freq_start, freq_end, gain, wave, decay)
    """
    if total_duration is None:
        total_duration = max(start + dur for start, dur, *_ in notes) + 0.02

    num_samples = max(1, int(total_duration * SAMPLE_RATE))
    buf = [0.0] * num_samples

    for start, dur, f0, f1, gain, wave, decay in notes:
        i_start = max(0, int(start * SAMPLE_RATE))
        i_end = min(num_samples, int((start + dur) * SAMPLE_RATE))
        phase = 0.0
        for i in range(i_start, i_end):
            local_t = (i - i_start) / SAMPLE_RATE
            frac = local_t / max(1e-6, dur)
            freq = f0 + (f1 - f0) * frac
            phase += 2.0 * math.pi * freq / SAMPLE_RATE
            if wave == "warm":
                val = (
                    math.sin(phase) * 0.82
                    + math.sin(phase * 2.0) * 0.14
                    + math.sin(phase * 3.0) * 0.04
                )
            elif wave == "soft_tri":
                val = math.sin(phase) * 0.65 + math.sin(phase * 2.0) * 0.22 + math.sin(phase * 3.0) * 0.06
            else:
                val = math.sin(phase)
            env = _envelope(local_t, dur, attack=min(0.005, dur * 0.2), release=min(0.045, dur * 0.45))
            damp = math.exp(-decay * local_t)
            buf[i] += val * env * damp * gain

    # Build stereo int16 PCM array with gentle limiting
    pcm = array.array("h")
    max_val = 32767.0
    for s in buf:
        sample = max(-0.98, min(0.98, math.tanh(s * master_volume * 1.4)))
        v = int(sample * max_val)
        pcm.append(v)
        pcm.append(v)

    return pcm.tobytes()


class SoundManager:
    """Lightweight procedural UI sound manager with graceful headless fallback."""

    def __init__(self):
        self._sounds = {}
        self._initialized = False
        self._available = False
        self._muted = False

    @property
    def muted(self):
        return self._muted

    @property
    def available(self):
        return self._available

    def init(self):
        if self._initialized:
            return self._available
        self._initialized = True

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            self._build_library()
            self._available = True
        except pygame.error:
            self._available = False

        return self._available

    def _build_library(self):
        specs = {
            # Crisp soft tap for general UI buttons
            "click": (
                [(0.0, 0.042, 620.0, 420.0, 0.72, "sine", 26.0)],
                0.20,
            ),
            # Gentle positive selection tone for cards / tabs
            "select": (
                [
                    (0.0, 0.052, 523.25, 523.25, 0.55, "warm", 18.0),
                    (0.032, 0.072, 659.25, 659.25, 0.45, "sine", 16.0),
                ],
                0.20,
            ),
            # Ultra-subtle tick for +/- steppers and timeline scrubbing
            "toggle": (
                [(0.0, 0.030, 760.0, 680.0, 0.55, "sine", 34.0)],
                0.16,
            ),
            # Warm ascending launch cue when starting / resuming simulation
            "start": (
                [
                    (0.0, 0.095, 523.25, 523.25, 0.48, "warm", 12.0),
                    (0.052, 0.110, 659.25, 659.25, 0.45, "warm", 11.0),
                    (0.104, 0.160, 783.99, 783.99, 0.42, "sine", 9.0),
                ],
                0.22,
            ),
            # Soft settling descending cue when pausing
            "pause": (
                [
                    (0.0, 0.080, 659.25, 659.25, 0.45, "warm", 14.0),
                    (0.050, 0.110, 523.25, 493.88, 0.42, "sine", 12.0),
                ],
                0.19,
            ),
            # Subtle CPU dispatch / context-switch tick
            "dispatch": (
                [
                    (0.0, 0.048, 440.0, 523.25, 0.46, "sine", 22.0),
                ],
                0.15,
            ),
            # Light chime when an individual process completes
            "process_done": (
                [
                    (0.0, 0.095, 783.99, 783.99, 0.42, "warm", 13.0),
                    (0.038, 0.115, 1046.50, 1046.50, 0.30, "sine", 12.0),
                ],
                0.16,
            ),
            # Refined warm chord when the entire simulation completes
            "complete": (
                [
                    (0.0, 0.36, 523.25, 523.25, 0.42, "warm", 5.5),
                    (0.06, 0.38, 659.25, 659.25, 0.38, "warm", 5.2),
                    (0.12, 0.42, 783.99, 783.99, 0.36, "warm", 4.8),
                    (0.18, 0.48, 987.77, 987.77, 0.28, "sine", 4.6),
                ],
                0.24,
            ),
            # Clean double-note confirmation when adding a process
            "add": (
                [
                    (0.0, 0.062, 587.33, 587.33, 0.50, "warm", 18.0),
                    (0.048, 0.095, 880.0, 880.0, 0.44, "sine", 14.0),
                ],
                0.20,
            ),
            # Soft low tap when removing / clearing
            "remove": (
                [(0.0, 0.068, 340.0, 220.0, 0.58, "warm", 20.0)],
                0.18,
            ),
            # Polite understated thud on validation error
            "error": (
                [
                    (0.0, 0.090, 220.0, 185.0, 0.62, "soft_tri", 14.0),
                    (0.065, 0.110, 175.0, 155.0, 0.45, "sine", 13.0),
                ],
                0.20,
            ),
        }

        for name, (notes, volume) in specs.items():
            pcm = _render_notes(notes, master_volume=volume)
            self._sounds[name] = pygame.mixer.Sound(buffer=pcm)

    def play(self, name):
        if self._muted or not self._available:
            return
        snd = self._sounds.get(name)
        if snd is not None:
            try:
                snd.play()
            except pygame.error:
                pass

    def toggle_mute(self):
        self._muted = not self._muted
        if not self._muted:
            self.play("toggle")
        return self._muted

    def set_muted(self, muted):
        self._muted = bool(muted)


# Shared application-wide sound manager
sound = SoundManager()
