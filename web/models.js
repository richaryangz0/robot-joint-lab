// Pure algebra for the offline lessons. No browser, clock or hardware state.
"use strict";
const JointLab = (() => {
  const rad = Math.PI / 180;
  const phasePeak = 0.30;
  // Illustrative surface PMSM, motor shaft only. Flux linkage is per-phase peak.
  const exampleMotor = Object.freeze({ polePairs: 2, fluxWb: 0.020, resistanceOhm: 2 });

  function field(deg, swapBC = false) {
    const a = phasePeak * Math.cos(deg * rad);
    const b = phasePeak * Math.cos((deg + (swapBC ? 120 : -120)) * rad);
    const c = phasePeak * Math.cos((deg + (swapBC ? -120 : 120)) * rad);
    const x = a - (b + c) / 2;
    const y = (b - c) * Math.sqrt(3) / 2;
    return {
      currents: [a, b, c], x, y, sum: a + b + c,
      magnitude: Math.hypot(x, y),
      direction: (Math.atan2(y, x) / rad + 360) % 360
    };
  }

  // Point mass, massless rigid arm. Static torque in N·m and chord length in mm.
  function lever(lengthMm, massKg, errorDeg) {
    return {
      torque: massKg * 9.81 * lengthMm / 1000,
      offset: 2 * lengthMm * Math.sin(Math.abs(errorDeg) * rad / 2)
    };
  }

  // Amplitude-invariant Clarke and Park transforms for three wires (zero sequence = 0).
  // The positive q axis leads the rotor flux d axis by 90 electrical degrees.
  function abcToDq([a, b, c], electricalDeg) {
    const alpha = (2 * a - b - c) / 3, beta = (b - c) / Math.sqrt(3);
    const cos = Math.cos(electricalDeg * rad), sin = Math.sin(electricalDeg * rad);
    return { d: alpha * cos + beta * sin, q: beta * cos - alpha * sin };
  }

  function dqToAbc({ d, q }, electricalDeg) {
    const cos = Math.cos(electricalDeg * rad), sin = Math.sin(electricalDeg * rad);
    const alpha = d * cos - q * sin, beta = d * sin + q * cos;
    return [alpha, (-alpha + Math.sqrt(3) * beta) / 2, (-alpha - Math.sqrt(3) * beta) / 2];
  }

  function motorPoint(currents, mechanicalDeg, motor = exampleMotor) {
    if (!Array.isArray(currents) || currents.length !== 3 || !currents.every(Number.isFinite)
        || !Number.isFinite(mechanicalDeg) || !Number.isSafeInteger(motor.polePairs)
        || motor.polePairs < 1 || !Number.isFinite(motor.fluxWb) || motor.fluxWb < 0
        || !Number.isFinite(motor.resistanceOhm) || motor.resistanceOhm < 0) {
      throw new RangeError("Invalid current, angle or motor parameters");
    }
    const [a, b, c] = currents;
    if (Math.abs(a + b + c) > 1e-12 * Math.max(1, Math.abs(a), Math.abs(b), Math.abs(c))) {
      throw new RangeError("Expected three-wire currents with zero sum");
    }
    const electricalDeg = ((mechanicalDeg % 360) * motor.polePairs % 360 + 360) % 360;
    const { d, q } = abcToDq(currents, electricalDeg);
    return {
      electricalDeg, d, q,
      torqueNm: 1.5 * motor.polePairs * motor.fluxWb * q,
      copperW: motor.resistanceOhm * (a * a + b * b + c * c)
    };
  }

  return { field, lever, phasePeak, exampleMotor, abcToDq, dqToAbc, motorPoint };
})();

// Also allow the same functions to be tested outside a browser.
if (typeof module !== "undefined") module.exports = JointLab;
