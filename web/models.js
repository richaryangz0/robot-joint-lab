// Pure algebra for the offline lessons. No browser, clock or hardware state.
"use strict";
const JointLab = (() => {
  const rad = Math.PI / 180;
  const phasePeak = 0.30;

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
  return { field, lever };
})();

// Also allow the same functions to be tested outside a browser.
if (typeof module !== "undefined") module.exports = JointLab;
