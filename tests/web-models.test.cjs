// Optional developer checks. The HTML lab itself needs only a browser.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { field, lever } = require("../web/models.js");

function close(actual, expected) {
  assert.ok(Math.abs(actual - expected) < 1e-12, actual + " vs " + expected);
}

test("Forward and reversed sequences follow the ideal space vector", () => {
  for (const reversed of [false, true]) {
    for (let deg = 0; deg <= 360; deg++) {
      const f = field(deg, reversed);
      const phi = (reversed ? -deg : deg) * Math.PI / 180;
      close(f.sum, 0);
      close(f.x, 0.45 * Math.cos(phi));
      close(f.y, 0.45 * Math.sin(phi));
      close(f.magnitude, 0.45);
      // Compare on the unit circle so 0 and 360 degrees are equivalent.
      close(Math.cos(f.direction * Math.PI / 180), Math.cos(phi));
      close(Math.sin(f.direction * Math.PI / 180), Math.sin(phi));
    }
  }
});

test("Moment and endpoint displacement over all selectable combinations", () => {
  for (let mm = 100; mm <= 400; mm += 10) {
    for (let grams = 0; grams <= 3000; grams += 100) {
      for (let hundredths = 0; hundredths <= 50; hundredths++) {
        const { torque, offset } = lever(mm, grams / 1000, hundredths / 100);
        const theta = hundredths * Math.PI / 18000;
        close(torque, mm * grams * 9.81 / 1000000);
        close(offset, Math.hypot(mm * (Math.cos(theta) - 1), mm * Math.sin(theta)));
      }
    }
  }
});
