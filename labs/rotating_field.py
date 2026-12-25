"""Offline, amplitude in amperes, electrical angle in degrees at the CLI."""

import argparse
import math


def phase_currents(angle_deg: float, peak: float = 0.30) -> tuple[float, float, float]:
    """Balanced abc currents at a specified electrical phase, not rotor angle."""
    if not math.isfinite(angle_deg) or not math.isfinite(peak) or peak < 0:
        raise ValueError("Angle must be finite and peak current finite and nonnegative.")
    phi = math.radians(angle_deg % 360)
    offset = 2 * math.pi / 3
    return peak * math.cos(phi), peak * math.cos(phi - offset), peak * math.cos(phi + offset)


def axis_sum(a: float, b: float, c: float) -> tuple[float, float]:
    """Raw projection on winding axes 0, +120, -120 degrees, before Clarke scaling."""
    return a - 0.5 * (b + c), math.sqrt(3) / 2 * (b - c)


def main() -> None:
    parser = argparse.ArgumentParser(description="Three-phase winding vector sum, 0.30 A peak")
    parser.add_argument("angles", nargs="*", type=float, default=[0, 30, 60, 90])
    parser.add_argument("--swap-bc", action="store_true", help="Exchange B/C waveforms only")
    args = parser.parse_args()
    print("Current [A], angle [electrical degrees], B/C exchanged:", args.swap_bc)
    print("    phi        ia        ib        ic        sx        sy       |s|   angle")
    for phi in args.angles:
        if not math.isfinite(phi):
            parser.error("Each angle must be finite.")
        a, b, c = phase_currents(phi)
        if args.swap_bc:
            b, c = c, b
        x, y = axis_sum(a, b, c)
        angle = math.degrees(math.atan2(y, x))
        print(f"{phi:7.1f}{a:10.5f}{b:10.5f}{c:10.5f}{x:10.5f}{y:10.5f}"
              f"{math.hypot(x, y):10.5f}{angle:8.1f}")


if __name__ == "__main__":
    main()
