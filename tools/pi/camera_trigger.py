#!/usr/bin/env python3
"""Survey camera service for the Pi (Zero 2 W, 4 or 5) + Camera Module 3. Also the CAM-1 bench test.

UNTESTED ON HARDWARE: written in M1.9 from the Picamera2 and ArduPilot docs; the bench test below is
how it gets proven. Run on the Pi:

    python3 camera_trigger.py --out /media/ssd/flight01            # flight: wait for FC triggers
    python3 camera_trigger.py --out /tmp/bench --bench 120 --rate 1.1  # bench: self-trigger, report

What it does
------------
* Locks the lens: autofocus off, lens at infinity (LensPosition 0.0 dioptres). On the Camera Module 3
  that is the voice-coil motor's unpowered rest position against its end stop, the most stable place
  for it. If the in-flight vibration test still shows focus breathing, glue the lens (docs).
* Fixed short shutter (default 1/2000 s), gain left to auto-exposure, so blur stays < 0.5 px.
* Full resolution 4608 x 2592 stills, JPEG at quality 92 (``--dng`` also saves raw on a Pi 5).
* Waits for the flight controller's trigger on a GPIO (ArduPilot: CAM1_TYPE = 2 Relay or 1 Servo,
  CAM1_TRIGG_DIST = photo spacing in metres, so photos come by distance, not by time).
* Logs, per photo: the trigger edge time, the sensor's exposure-start timestamp (SensorTimestamp
  metadata: start of the first row), the exposure time and the frame duration, all on CLOCK_MONOTONIC.
  latency = exposure middle - trigger edge, so each photo's position can be taken from the ArduPilot
  log at TRIG time + its own latency (and the rolling-shutter readout is known for ODM).
* Pulses a feedback GPIO to the FC after each capture (CAM1_FEEDBAK_PIN, CAM1_FEEDBAK_POL = 1): the FC
  logs a CAM message per photo actually taken, so missed triggers show up in the log. The pulse comes
  after the exposure; the true exposure time is TRIG time + the logged latency, not the CAM time.

Bench test (CAM-1): ``--bench N --rate R`` self-triggers N photos at R Hz and prints the sustained
rate, dropped frames, latency mean / spread, SoC temperature and throttling flags. Pass if it holds
>= 1.43 x the plan rate (0.55 Hz portrait, ~1.0 Hz landscape) with no drops, in a closed pod at 32 C.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import subprocess
import threading
import time
from pathlib import Path

TRIGGER_GPIO = 17  # from the FC trigger output (3.3 V logic; use a divider/opto if the FC gives 5 V)
FEEDBACK_GPIO = 27  # to the FC feedback pin


def now_ns() -> int:
    return time.clock_gettime_ns(time.CLOCK_MONOTONIC)


def soc_temp_c() -> float:
    try:
        return int(Path("/sys/class/thermal/thermal_zone0/temp").read_text()) / 1000
    except OSError:
        return float("nan")


def throttled() -> str:
    try:
        return subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return "n/a"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--out", required=True)
    p.add_argument("--shutter-us", type=int, default=500)
    p.add_argument("--quality", type=int, default=92)
    p.add_argument("--dng", action="store_true", help="also save raw DNG (Pi 4/5 only: needs RAM and a fast disk)")
    p.add_argument("--bench", type=int, default=0, help="self-trigger this many photos and report (CAM-1)")
    p.add_argument("--rate", type=float, default=1.0, help="bench trigger rate, Hz")
    a = p.parse_args()

    from gpiozero import Button, DigitalOutputDevice  # Raspberry Pi OS ships both
    from libcamera import controls
    from picamera2 import Picamera2

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cam = Picamera2()
    cfg = cam.create_still_configuration(main={"size": (4608, 2592)}, raw={} if a.dng else None, buffer_count=2)
    cam.configure(cfg)
    cam.set_controls({
        "AfMode": controls.AfModeEnum.Manual, "LensPosition": 0.0,  # focus locked at infinity
        # a fixed ExposureTime with AnalogueGain left free: auto-exposure then works on the gain only
        "ExposureTime": a.shutter_us,
    })
    cam.options["quality"] = a.quality
    cam.start()
    time.sleep(1.0)

    feedback = DigitalOutputDevice(FEEDBACK_GPIO)
    pending: list[int] = []
    cv = threading.Condition()

    def on_trigger():
        with cv:
            pending.append(now_ns())
            cv.notify()

    trig = Button(TRIGGER_GPIO, pull_up=False, bounce_time=None)
    trig.when_pressed = on_trigger

    log_path = out / "camera_log.csv"
    rows = []
    with open(log_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seq", "trigger_ns", "sensor_ts_ns", "exposure_us", "frame_us", "gain", "latency_ms",
                    "saved_ms", "soc_c", "queued"])
        seq = 0
        t_next = now_ns()
        while True:
            if a.bench:
                if seq >= a.bench:
                    break
                while now_ns() < t_next:
                    time.sleep(0.0005)
                on_trigger()
                t_next += int(1e9 / a.rate)
            with cv:
                while not pending:
                    cv.wait()
                t_trig = pending.pop(0)
                queued = len(pending)
            req = cam.capture_request()
            try:
                md = req.get_metadata()
                name = out / f"IMG_{seq:05d}"
                req.save("main", f"{name}.jpg")
                if a.dng:
                    req.save_dng(f"{name}.dng")
            finally:
                req.release()
            feedback.on()
            time.sleep(0.002)
            feedback.off()
            t_saved = now_ns()
            ts = md.get("SensorTimestamp", 0)
            exp = md.get("ExposureTime", 0)
            mid = ts + exp * 500  # exposure middle of the first row, ns
            row = [seq, t_trig, ts, exp, md.get("FrameDuration", 0), round(md.get("AnalogueGain", 0), 2),
                   round((mid - t_trig) / 1e6, 2), round((t_saved - t_trig) / 1e6, 1), soc_temp_c(), queued]
            w.writerow(row)
            f.flush()
            rows.append(row)
            seq += 1

    if a.bench:
        lat = [r[6] for r in rows]
        saved = [r[7] for r in rows]
        period = (rows[-1][1] - rows[0][1]) / 1e9 / max(1, len(rows) - 1)
        print(f"{len(rows)} photos at {1/period:.2f} Hz asked; trigger->exposure-middle latency "
              f"{statistics.mean(lat):.1f} ms mean, {statistics.pstdev(lat):.1f} ms std, "
              f"{min(lat):.1f}-{max(lat):.1f} ms; trigger->saved {statistics.mean(saved):.0f} ms mean, "
              f"{max(saved):.0f} ms max; max queue {max(r[9] for r in rows)}; SoC {max(r[8] for r in rows):.0f} C; "
              f"throttled: {throttled()}")
        print("PASS" if max(r[9] for r in rows) == 0 and max(saved) < 1000 / a.rate else
              "FAIL: the camera fell behind the trigger rate")
    cam.stop()


if __name__ == "__main__":
    main()
