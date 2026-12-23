/**
 * Lightweight, zero-latency Web Audio API sound effects for QMath.
 * Uses warm harmonic bell/marimba envelopes — pleasant & encouraging for Grade 5 learners.
 */

const STORAGE_KEY = "qmath_sound_enabled";

let sharedCtx: AudioContext | null = null;

function getAudioContext(): AudioContext | null {
  if (typeof window === "undefined") return null;
  const AudioCtx =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AudioCtx) return null;
  if (!sharedCtx) {
    sharedCtx = new AudioCtx();
  }
  if (sharedCtx.state === "suspended") {
    sharedCtx.resume().catch(() => {});
  }
  return sharedCtx;
}

export function isSoundEnabled(): boolean {
  if (typeof window === "undefined") return true;
  const raw = window.localStorage.getItem(STORAGE_KEY);
  return raw === null ? true : raw === "1";
}

export function setSoundEnabled(enabled: boolean): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(STORAGE_KEY, enabled ? "1" : "0");
}

function playTone(
  ctx: AudioContext,
  freq: number,
  startOffset: number,
  duration: number,
  type: OscillatorType = "sine",
  peakGain = 0.16
) {
  const now = ctx.currentTime + startOffset;
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();

  osc.type = type;
  osc.frequency.setValueAtTime(freq, now);

  gain.gain.setValueAtTime(0.0001, now);
  gain.gain.linearRampToValueAtTime(peakGain, now + 0.018);
  gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);

  osc.connect(gain);
  gain.connect(ctx.destination);

  osc.start(now);
  osc.stop(now + duration + 0.02);
}

/** Joyful ascending major chime when the student answers correctly. */
export function playCorrectSound(): void {
  if (!isSoundEnabled()) return;
  const ctx = getAudioContext();
  if (!ctx) return;

  // Bright marimba/bell triad C5 -> E5 -> G5 -> C6
  playTone(ctx, 523.25, 0.0, 0.18, "triangle", 0.15);
  playTone(ctx, 659.25, 0.08, 0.2, "triangle", 0.16);
  playTone(ctx, 783.99, 0.16, 0.24, "sine", 0.17);
  playTone(ctx, 1046.5, 0.24, 0.34, "sine", 0.16);
}

/** Soft, unmistakable descending two-note tone when the student answers incorrectly. */
export function playWrongSound(): void {
  if (!isSoundEnabled()) return;
  const ctx = getAudioContext();
  if (!ctx) return;

  // Gentle wooden descending minor feel: E4 -> C#4 -> B3
  playTone(ctx, 329.63, 0.0, 0.18, "triangle", 0.16);
  playTone(ctx, 277.18, 0.13, 0.22, "triangle", 0.15);
  playTone(ctx, 233.08, 0.26, 0.28, "sine", 0.14);
}

/** Warm celebratory fanfare when completing an entire lesson. */
export function playCelebrationSound(): void {
  if (!isSoundEnabled()) return;
  const ctx = getAudioContext();
  if (!ctx) return;

  const notes = [523.25, 659.25, 783.99, 1046.5, 1318.51];
  notes.forEach((freq, i) => {
    playTone(ctx, freq, i * 0.09, 0.36, i >= 3 ? "sine" : "triangle", 0.15);
  });
}
