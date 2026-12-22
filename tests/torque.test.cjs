const { test } = require("node:test");
const assert = require("node:assert/strict");
const { field, abcToDq, dqToAbc, motorPoint, exampleMotor } = require("../web/models.js");

const rad = Math.PI / 180;
function close(actual, expected, tolerance = 1e-12) {
  assert.ok(Math.abs(actual - expected) < tolerance, actual + " vs " + expected);
}

test("abc to dq preserves peak amplitude, zero-sequence-free inverse and three-phase power", () => {
  const v = [1.2, -0.4, -0.8];
  for (const i of [[0.3, -0.15, -0.15], [-0.53, 0.12, 0.41], [0, 0, 0]]) {
    for (let theta = -360; theta <= 360; theta++) {
      const amps = abcToDq(i, theta), volts = abcToDq(v, theta);
      dqToAbc(amps, theta).forEach((value, k) => close(value, i[k]));
      close(i.reduce((sum, value, k) => sum + value * v[k], 0),
        1.5 * (amps.d * volts.d + amps.q * volts.q));
    }
  }
  const { d, q } = abcToDq([0.3, -0.15, -0.15], 90);
  close(d, 0);
  close(q, -0.3);
});

test("Hold a fixed current vector and turn a four-pole rotor by hand", () => {
  const i = [0, 0.15 * Math.sqrt(3), -0.15 * Math.sqrt(3)];
  for (const [angle, torque] of [[0, 18], [30, 9], [45, 0], [90, -18], [135, 0],
    [180, 18], [360, 18], [-45, 0]]) {
    const p = motorPoint(i, angle);
    close(p.torqueNm * 1000, torque);
    close(p.copperW, 0.27);
  }
  close(motorPoint(i, -45).electricalDeg, 270);
  close(motorPoint(i, 45).d, 0.3);
  close(motorPoint(i, 135).d, -0.3);
});

test("All 129,960 integer angle pairs agree with the closed-form sine and copper loss", () => {
  for (let phi = 0; phi < 360; phi++) {
    const { currents } = field(phi);
    for (let m = 0; m <= 360; m++) {
      const p = motorPoint(currents, m);
      close(p.torqueNm, 0.018 * Math.sin((phi - 2 * m) * rad));
      close(p.copperW, 0.270);
    }
  }
});

test("Torque agrees with the mechanical derivative of three-phase magnetic coenergy", () => {
  // Independent of the dq implementation. Keep phase currents fixed during differentiation.
  const axes = [0, 2 * Math.PI / 3, -2 * Math.PI / 3];
  const h = 1e-5; // mechanical radians
  for (const polePairs of [1, 2, 7]) {
    const motor = { polePairs, fluxWb: 0.031, resistanceOhm: 0.8 };
    for (const i of [[0, 0.25, -0.25], [-0.17, 0.09, 0.08], [0.31, -0.31, 0]]) {
      const coenergy = theta => motor.fluxWb * i.reduce((sum, amp, k) =>
        sum + amp * Math.cos(polePairs * theta - axes[k]), 0);
      for (let m = -180; m <= 360; m++) {
        const diff = (coenergy(m * rad + h) - coenergy(m * rad - h)) / (2 * h);
        close(motorPoint(i, m, motor).torqueNm, diff, 1e-9);
      }
    }
  }
});

test("Zero current, zero magnet flux, zero resistance and invalid operating points", () => {
  const i = [1, -1, 0];
  const zero = motorPoint([0, 0, 0], 12.5);
  close(zero.torqueNm, 0);
  close(zero.copperW, 0);
  const noFlux = motorPoint(i, 30, { ...exampleMotor, fluxWb: 0 });
  close(noFlux.torqueNm, 0);
  close(noFlux.copperW, 4);
  close(motorPoint(i, 30, { ...exampleMotor, resistanceOhm: 0 }).copperW, 0);
  for (const invalid of [[1, 1, 1], [NaN, 1, -1], [0, 0], [0, 0, 0, 0]]) {
    assert.throws(() => motorPoint(invalid, 0), RangeError);
  }
  assert.throws(() => motorPoint(i, Infinity), RangeError);
  for (const bad of [{ polePairs: 0 }, { polePairs: 1.2 }, { fluxWb: -1 }, { resistanceOhm: -0.1 }]) {
    assert.throws(() => motorPoint(i, 0, { ...exampleMotor, ...bad }), RangeError);
  }
});
