/**
 * TimerLogic - deterministic, testable timer logic for 60-second tasks.
 * Methods: start(), pause(), reset(), getTimeLeft()
 */

type OnTick = (secondsLeft: number) => void;
type OnComplete = () => void;

export default class TimerLogic {
  private duration: number;
  private secondsLeft: number;
  private intervalId: any;
  private onTick: OnTick | null;
  private onComplete: OnComplete | null;
  private running: boolean;

  constructor(durationSeconds = 60, onTick?: OnTick, onComplete?: OnComplete) {
    this.duration = durationSeconds;
    this.secondsLeft = durationSeconds;
    this.intervalId = null;
    this.onTick = onTick || null;
    this.onComplete = onComplete || null;
    this.running = false;
  }

  start() {
    if (this.running) return;
    this.running = true;
    // 1-second resolution
    this.intervalId = setInterval(() => {
      this.secondsLeft = Math.max(0, this.secondsLeft - 1);
      this.onTick && this.onTick(this.secondsLeft);
      if (this.secondsLeft === 0) {
        this.stopInternal();
        this.onComplete && this.onComplete();
      }
    }, 1000);
    // call initial tick
    this.onTick && this.onTick(this.secondsLeft);
  }

  pause() {
    if (!this.running) return;
    clearInterval(this.intervalId);
    this.intervalId = null;
    this.running = false;
  }

  reset() {
    this.pause();
    this.secondsLeft = this.duration;
    this.onTick && this.onTick(this.secondsLeft);
  }

  getTimeLeft() {
    return this.secondsLeft;
  }

  private stopInternal() {
    clearInterval(this.intervalId);
    this.intervalId = null;
    this.running = false;
  }
}
