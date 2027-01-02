"""Reproducible SDL drawing measurement. Optional --clip records one live swing."""

import argparse
import os
from pathlib import Path
from statistics import median, quantiles
import subprocess
import tempfile
from time import perf_counter, sleep


def run(root, clip=False):
    audio_path = root / "mix.raw"
    os.environ.update(
        DDL_SAVE_DIR=str(root / "saves"),
        SDL_VIDEODRIVER="dummy",
        SDL_AUDIODRIVER="disk" if clip else "dummy",
        SDL_DISKAUDIOFILE=str(audio_path),
    )
    import pygame as p
    from game import Game
    from data.teams import getrankedteams
    from engine.rules import Pitch

    g = Game()
    teams = getrankedteams()
    g.gamedata = dict(mode="QUICK", userteam=teams[0], cputeam=teams[1], innings=3, difficulty=1)
    g.start()
    a = g.currentscreen.gameplay
    a.m.rng.seed(12)
    a.throw()
    a.pitch = Pitch("FASTBALL", 27, -36, 96, 1.0)
    a.aim.update(19, -20)

    if not clip:
        for stage in ("PITCH", "FIELD"):
            samples = []
            if stage == "FIELD":
                a.motion = 0.09
                a.clock = 1.007
                a.resolve()
                a.finish_time = 0
                assert a.state == stage
            else:
                a.state = stage
            for i in range(660):
                a.clock = (i % 60) / 60 * (1 if stage == "PITCH" else a.duration)
                start = perf_counter()
                g.draw()
                if i >= 60:
                    samples.append((perf_counter() - start) * 1000)
            p95 = quantiles(samples, n=100)[94]
            print(
                f"{stage} 600 draws at 1280x720, dummy display {g.window.get_size()}, median {median(samples):.2f} ms, p95 {p95:.2f} ms, {sum(s > 1000 / 60 for s in samples)} above 16.67 ms"
            )
        p.quit()
        return

    # Render first. Run the identical input sequence against SDL's sample
    # clock afterwards so encoder backpressure cannot move the bat crack.
    assert p.mixer.get_init() == (44100, -16, 2)
    a.state = "READY"

    def inputs(frame):
        if frame == 22:
            a.state = "WINDUP"
            a.clock = 0
        if a.state == "PITCH" and a.clock >= 0.91 and not a.motion:
            a.act()

    command = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x720",
        "-r",
        "60",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "21",
        "-pix_fmt",
        "yuv420p",
        str(root / "frames.mp4"),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for frame in range(240):
            inputs(frame)
            g.draw()
            encoder.stdin.write(p.image.tobytes(g.screen, "RGB"))
            g.update(1 / 60)
    assert encoder.returncode == 0
    result = a.m.history.copy()
    g.start()
    a = g.currentscreen.gameplay
    a.m.rng.seed(12)
    a.throw()
    a.pitch = Pitch("FASTBALL", 27, -36, 96, 1.0)
    a.aim.update(19, -20)
    a.state = "READY"
    sleep(0.4)
    offset = audio_path.stat().st_size / 176400
    start = perf_counter()
    for frame in range(240):
        while audio_path.stat().st_size / 176400 - offset < frame / 60:
            if perf_counter() - start > 12:
                raise RuntimeError("SDL disk audio clock stopped")
            sleep(0.002)
        inputs(frame)
        g.update(1 / 60)
    assert a.m.history == result
    p.quit()
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            str(root / "frames.mp4"),
            "-f",
            "s16le",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-ss",
            str(offset),
            "-i",
            str(audio_path),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-af",
            "apad",
            "-shortest",
            "-movflags",
            "+faststart",
            str(root / "swing.mp4"),
        ],
        check=True,
    )
    print(root / "swing.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--clip", action="store_true", help="Needs ffmpeg and the SDL disk audio driver."
    )
    args = parser.parse_args()
    run(Path(tempfile.mkdtemp()), args.clip)
