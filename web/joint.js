"use strict";

// Joint 0.1. No DOM, wall clock, network or hardware I/O. Internal units are SI.
const VirtualJoint = (() => {
  const lab = typeof module !== "undefined" ? require("./models.js") : JointLab;
  const { polePairs, fluxWb, resistanceOhm } = lab.exampleMotor;
  const kt = 1.5 * polePairs * fluxWb; // N·m per A of signed q-axis current (peak convention)
  const currentLimit = lab.phasePeak;
  const rad = Math.PI / 180;
  const spec = Object.freeze({
    lengthM: 0.10, linkKg: 0.040, rotorKgM2: 1e-5, damping: 0.006,
    gravity: 9.81, kp: 0.18, kd: 0.023, kt, currentLimit, resistanceOhm
  });

  function configure({ ratio = 6, loadG = 50, targetDeg = 90 } = {}) {
    if (![1, 6, 10].includes(ratio) || !Number.isFinite(loadG) || loadG < 0 || loadG > 160 ||
        !Number.isFinite(targetDeg) || targetDeg < 0 || targetDeg > 90) {
      throw new RangeError("Unsupported ratio, payload or angle");
    }
    const payload = loadG / 1000, target = targetDeg * rad;
    const inertia = (payload + spec.linkKg / 3) * spec.lengthM ** 2 + ratio ** 2 * spec.rotorKgM2;
    const gravityNm = (payload + spec.linkKg / 2) * spec.gravity * spec.lengthM;
    return Object.freeze({
      ratio, loadG, targetDeg, target, inertia, gravityNm,
      requiredNm: gravityNm * Math.sin(target), limitNm: ratio * kt * currentLimit
    });
  }

  // Ideal instantaneous torque source. External solvers own position and velocity.
  function drive(c, requestNm, enabled = true) {
    if (!Number.isFinite(requestNm) || typeof enabled !== "boolean") throw new RangeError("Bad command");
    const torqueNm = enabled ? Math.max(-c.limitNm, Math.min(requestNm, c.limitNm)) : 0;
    const iq = torqueNm / (c.ratio * kt);
    return {
      torqueNm, iq, copperW: 1.5 * resistanceOhm * iq ** 2,
      limited: enabled && Math.abs(requestNm) > c.limitNm
    };
  }

  // Angle measured counterclockwise from hanging down. Perfect sensing and known gravity.
  function feedback(c, angle, speed, target = c.target) {
    const gravity = c.gravityNm * Math.sin(angle);
    const requestNm = target === null ? 0 : gravity + spec.kp * (target - angle) - spec.kd * speed;
    const out = drive(c, requestNm, target !== null);
    const acceleration = (out.torqueNm - gravity - spec.damping * speed) / c.inertia;
    return { ...out, requestNm, acceleration };
  }

  // Standalone arm only. Do not run this integrator inside a separate physics engine.
  function step(c, angle, speed, h, target = c.target) {
    if (!(h > 0 && h <= 0.002)) throw new RangeError("Step must be in (0, 0.002] s");
    const a1 = feedback(c, angle, speed, target).acceleration;
    const v2 = speed + a1 * h / 2;
    const a2 = feedback(c, angle + speed * h / 2, v2, target).acceleration;
    const v3 = speed + a2 * h / 2;
    const a3 = feedback(c, angle + v2 * h / 2, v3, target).acceleration;
    const v4 = speed + a3 * h;
    const a4 = feedback(c, angle + v3 * h, v4, target).acceleration;
    return {
      angle: angle + (speed + 2 * v2 + 2 * v3 + v4) * h / 6,
      speed: speed + (a1 + 2 * a2 + 2 * a3 + a4) * h / 6
    };
  }

  // The caller supplies monotonically increasing local time, not remote timestamps.
  const idle = Object.freeze({ mode: "idle", target: null, lastMs: null });
  const timeoutMs = 100;
  function supervise(s, nowMs, event) {
    if (!Number.isFinite(nowMs) || nowMs < 0 || nowMs < s.lastMs) throw new RangeError("Invalid time");
    if (s.mode === "active" && nowMs - s.lastMs >= timeoutMs) {
      return { ...idle, mode: "timeout" }; // expiry wins over a command at the same instant
    }
    if (!event) return s;
    if (s.mode === "timeout" || s.mode === "range") return event.type === "reset" ? idle : s;
    if (event.type === "stop") return idle;
    if (event.type !== (s.mode === "idle" ? "arm" : "position")) return s;
    if (!Number.isFinite(event.deg) || event.deg < 0 || event.deg > 90) return { ...idle, mode: "range" };
    return { mode: "active", target: event.deg * rad, lastMs: nowMs };
  }

  // Deterministic 4 s move. Events are already decoded, not CAN bus frames.
  function run(options = {}, stepMs = 1) {
    if (![0.5, 1, 2].includes(stepMs)) throw new RangeError("Unsupported step");
    const scenario = options.scenario ?? "normal";
    if (!["normal", "gap", "bad"].includes(scenario)) throw new RangeError("Unsupported scenario");
    const c = configure(options);
    let angle = 0, speed = 0, lastBadMs = -stepMs;
    let state = idle;
    const frames = [];
    for (let ms = 0; ms <= 4000; ms += stepMs) {
      if (ms) ({ angle, speed } = step(c, angle, speed, stepMs / 1000, state.target));
      const gap = scenario === "gap" && ms > 1000 && ms < 2000;
      const event = ms % 20 === 0 && !gap ? {
        type: ms === 0 ? "arm" : "position",
        deg: scenario === "bad" && ms === 1000 ? 120 : c.targetDeg
      } : null;
      state = supervise(state, ms, event);
      if (state.mode !== "active" || Math.abs(angle - c.target) > rad || Math.abs(speed) > 2 * rad) lastBadMs = ms;
      if (ms % 10 === 0) {
        frames.push({ ms, angleDeg: angle / rad, speedDps: speed / rad,
          mode: state.mode, commandDeg: event?.deg ?? null, ...feedback(c, angle, speed, state.target) });
      }
    }
    const feasible = c.requiredNm <= c.limitNm;
    const settledMs = feasible && lastBadMs < 3700 ? lastBadMs + stepMs : null;
    return { c, frames, feasible, settledMs, scenario };
  }

  return { spec, configure, drive, feedback, step, run, idle, supervise, timeoutMs };
})();
if (typeof module !== "undefined") module.exports = VirtualJoint;
