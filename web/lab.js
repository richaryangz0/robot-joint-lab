"use strict";

const $ = id => document.getElementById(id);
const radian = Math.PI / 180;
const colors = ["var(--a)", "var(--b)", "var(--c)"];
function fixed(n, digits = 3) {
  return (Math.abs(n) < 0.5 * 10 ** -digits ? 0 : n).toFixed(digits);
}
function show(id, value, unit) {
  // Values here come from numeric controls and constant units only.
  $(id).innerHTML = `${value} <small>${unit}</small>`;
}
function progress(control) {
  const ratio = (control.valueAsNumber - control.min) / (control.max - control.min);
  control.style.setProperty("--fill", 100 * ratio + "%");
}
function line(x, y, x2, y2, color, width = 1, dash = "none") {
  return `<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}" stroke-dasharray="${dash}"/>`;
}
function text(x, y, value, size = 14, color = "var(--sub)", align = "middle") {
  return `<text x="${x}" y="${y}" font-size="${size}" fill="${color}" text-anchor="${align}">${value}</text>`;
}
function arrow(x, y, angle, length, color, weight) {
  if (Math.abs(length) < 0.01) return "";
  const n = Math.abs(length), head = Math.min(13, 0.48 * n);
  const rotation = -angle + (length < 0 ? 180 : 0);
  return `<g transform="translate(${x} ${y}) rotate(${rotation})">
    ${line(0, 0, n - head + 0.6, 0, color, weight)}
    <path fill="${color}" d="M${n} 0l-${head} -${head * 0.52}v${head * 1.04}Z"/>
  </g>`;
}

// The horizontal axis is the positive A winding axis. SVG y points down.
function setUpPhasor() {
  let parts = `<circle r="133" fill="#fff" stroke="#a2babc" stroke-width="1.2"/>
    <circle r="89" stroke="#dce6e6" fill="none"/><circle r="44" stroke="#dce6e6" fill="none"/>`;
  for (let d = 0; d < 360; d += 5) {
    const major = d % 30 === 0;
    parts += `<g transform="rotate(${d})">${line(139, 0, major ? 148 : 143, 0, major ? "#729495" : "#b8cacc", major ? 1.8 : 1)}</g>`;
  }
  for (const d of [0, 90, 180, 270]) {
    parts += text(Math.cos(d * radian) * 170, 5 - Math.sin(d * radian) * 164, d + "°", 14);
  }
  parts += line(0, -133, 0, 133, "#dbe5e6");
  [0, 120, -120].forEach((deg, i) => {
    const dx = Math.cos(deg * radian), dy = -Math.sin(deg * radian);
    parts += line(-133 * dx, -133 * dy, 133 * dx, 133 * dy, "#abbec1", 1.1, "4 5");
    parts += text(113 * dx - 11 * Math.sin(deg * radian),
      113 * dy - 11 * Math.cos(deg * radian) + 4, "ABC"[i], 17, colors[i]);
  });
  $("phasor").innerHTML = parts + '<g id="resultant"></g><g id="contributions"></g><circle r="4" fill="var(--ink)"/>';
}

const waveX = deg => 44 + deg / 360 * 432;
const waveY = amps => 78 - amps * 210;
function drawCurves() {
  let lines = "";
  for (const i of [0.3, 0, -0.3]) {
    lines += text(34, waveY(i) + 4, i === 0 ? "0" : i.toFixed(1), 13, "var(--sub)", "end");
    lines += line(44, waveY(i), 476, waveY(i), i === 0 ? "#9bb4b9" : "#e0e7e7");
  }
  for (const deg of [0, 90, 180, 270, 360]) {
    lines += line(waveX(deg), 9, waveX(deg), 148, "#dce6e6", 1, "3 4");
    lines += text(waveX(deg), 168, deg + "°", 13);
  }
  const paths = ["", "", ""];
  for (let deg = 0; deg <= 360; deg += 2) {
    JointLab.field(deg, $("swap").checked).currents.forEach((amp, i) => {
      paths[i] += (deg ? "L" : "M") + waveX(deg).toFixed(2) + " " + waveY(amp).toFixed(2);
    });
  }
  paths.forEach((path, i) => {
    lines += `<path d="${path}" fill="none" stroke="${colors[i]}" stroke-width="2.7" stroke-linejoin="round"/>`;
  });
  $("waves").innerHTML = lines + '<g id="track"></g>';
}

function drawField() {
  const deg = $("phase").valueAsNumber, exchange = $("swap").checked;
  const f = JointLab.field(deg, exchange);
  const direction = Math.round(f.direction) % 360;
  const scale = 133 / 0.45;
  $("angle").value = deg + "°";
  progress($("phase"));
  show("direction", direction + "°", "");
  show("magnitude", fixed(f.magnitude), "A");
  show("total", fixed(f.sum), "A");
  const cx = waveX(deg);
  let points = line(cx, 5, cx, 149, "var(--ink)", 1.4);
  let arrows = "";
  f.currents.forEach((amp, i) => {
    $(["ca", "cb", "cc"][i]).textContent = fixed(amp) + " A";
    points += `<circle cx="${cx}" cy="${waveY(amp)}" r="4.8" stroke="white" stroke-width="1.6" fill="${colors[i]}"/>`;
    arrows += arrow(0, 0, [0, 120, -120][i], amp * scale, colors[i], 3.4);
  });
  $("track").innerHTML = points;
  $("resultant").innerHTML = line(0, -scale * f.y, scale * f.x, -scale * f.y, "#8ec5bd", 1.2, "4 3") +
    line(scale * f.x, 0, scale * f.x, -scale * f.y, "#8ec5bd", 1.2, "4 3") +
    arrow(0, 0, direction, f.magnitude * scale, "var(--teal)", 6);
  $("contributions").innerHTML = arrows;

  const [a, b, c] = f.currents;
  $("note-title").textContent = exchange ? "交换两相后，为什么反转？" : "电流之和为零，为什么箭头还在转？";
  $("note-text").textContent = exchange
    ? "交换 B、C 的电流后，它们的和不变，差变号。因此横向分量不变，纵向分量反号。相角增加时，合成矢量顺时针转动。"
    : "三相绕组的正磁轴相隔 120°。负电流沿磁轴的反方向贡献磁动势，所以要把三个带方向的量相加。试试 0°，此时 B、C 的横向分量都向右。";
  $("sum-x").textContent = `sₓ = iA − (iB + iC) / 2 = ${fixed(a,4)} − (${fixed(b,4)} + ${fixed(c,4)}) / 2 ≈ ${fixed(f.x,4)} A`;
  $("sum-y").textContent = `sᵧ = √3 × (iB − iC) / 2 = √3 × (${fixed(b,4)} − (${fixed(c,4)})) / 2 ≈ ${fixed(f.y,4)} A`;
  $("clarke").textContent = `等幅值 Clarke 变换　(iα, iβ) = (2/3) × (sₓ, sᵧ) ≈ (${fixed(2*f.x/3,4)}, ${fixed(2*f.y/3,4)}) A`;
}

let frame = null;
function stop() {
  cancelAnimationFrame(frame);
  frame = null;
  $("play").classList.remove("playing");
  $("play").firstElementChild.textContent = "播放";
}
function chooseAngle(value) {
  stop();
  $("phase").value = value;
  drawField();
}
$("play").onclick = () => {
  if (frame !== null) return stop();
  $("play").classList.add("playing");
  $("play").firstElementChild.textContent = "暂停";
  const start = performance.now(), initial = $("phase").valueAsNumber;
  function tick(now) {
    // One illustrative cycle in 12 s. This is not a measured angular speed.
    const angle = (initial + Math.floor(Math.max(0, now - start) * 0.03)) % 360;
    if (angle !== $("phase").valueAsNumber) {
      $("phase").value = angle;
      drawField();
    }
    frame = requestAnimationFrame(tick);
  }
  frame = requestAnimationFrame(tick);
};
$("phase").oninput = () => chooseAngle($("phase").value);
document.querySelectorAll("[data-deg]").forEach(btn => btn.onclick = () => chooseAngle(btn.dataset.deg));
$("swap").onchange = () => { drawCurves(); drawField(); };
$("reset").onclick = () => {
  $("swap").checked = false;
  drawCurves();
  chooseAngle($("phase").defaultValue);
};
document.addEventListener("visibilitychange", () => { if (document.hidden) stop(); });

function drawArm() {
  const L = $("length").valueAsNumber, m = $("mass").valueAsNumber;
  const error = $("error").valueAsNumber;
  const {torque, offset} = JointLab.lever(L, m, error);
  for (const id of ["length", "mass", "error"]) progress($(id));
  $("arm-l").value = L + " mm";
  $("arm-m").value = m.toFixed(1) + " kg";
  $("arm-d").value = error.toFixed(2) + "°";
  show("moment", torque.toFixed(2), "N·m");
  show("displace", offset.toFixed(3), "mm");
  $("torque-eq").textContent = `T = mgL = ${m.toFixed(1)} × 9.81 × ${(L/1000).toFixed(3)} ≈ ${torque.toFixed(3)} N·m`;
  $("tip-eq").textContent = `Δ = 2L sin(δ/2) = 2 × ${L} × sin(${(error/2).toFixed(3)}°) ≈ ${offset.toFixed(3)} mm`;

  const x = 79, y = 152, end = x + L, height = 17 + 9 * m;
  const tilt = error * 20 * radian;
  const tx = x + L * Math.cos(tilt), ty = y - L * Math.sin(tilt);
  let marks = "";
  for (let i = 50; i < L; i += 25) {
    marks += line(x + i, y - 10, x + i, y - (i % 50 === 0 ? 1 : 6), "#7f9a9a");
  }
  for (let i = 0; i < 6; i++) {
    marks += `<circle transform="rotate(${i * 60} ${x} ${y})" cx="${x+25}" cy="${y}" r="3.8" fill="#648084"/>`;
  }
  $("arm").innerHTML = `
    <path d="M${x} 82V43 M${end} 70V43 M${x} 51H${end}" fill="none" stroke="#698488" stroke-width="1.5"/>
    ${text(x + L/2, 37, L + " mm", 19)}
    <path d="M41 241L52 153H106L117 241Z M22 241H136V256H22Z" fill="#dde6e5" stroke="#648084" stroke-width="2"/>
    <rect x="${x}" y="${y-10}" width="${L+10}" height="20" rx="7" fill="#cfe6e0" stroke="#557672" stroke-width="2"/>
    ${error ? line(x,y,tx,ty,"var(--a)",2.8,"6 4")+line(tx,ty,end,y,"var(--a)",1.5,"2 2") : ""}
    <circle cx="${x}" cy="${y}" r="35" fill="white" stroke="#557672" stroke-width="2.5"/>
    ${marks}
    <circle cx="${x}" cy="${y}" r="15" fill="#e0eeeb" stroke="#557672" stroke-width="2"/>
    <circle cx="${x}" cy="${y}" r="6" fill="var(--teal)"/>
    <circle cx="${end}" cy="${y}" r="5" fill="var(--teal)"/>
    ${m > 0 ? `<path d="M105 113A47 47 0 0 0 34 167M23 159L34 167L40 155" fill="none" stroke="var(--teal)" stroke-width="3.7" stroke-linecap="round"/>
      ${line(end,y,end,191,"#627e80",2)}
      <rect x="${end-30}" y="191" width="60" height="${height}" rx="4" fill="#006e67"/>
      ${arrow(end,191+height,-90,39,"var(--ink)",2.6)}` : ""}
    ${text(end, m ? 291 : 196, m.toFixed(1)+" kg",19,"var(--ink)")}
  `;
}
const armControls = document.querySelectorAll("#lever input");
armControls.forEach(control => control.oninput = drawArm);
$("lever-reset").onclick = () => {
  armControls.forEach(control => control.value = control.defaultValue);
  drawArm();
};

const photos = [
  {
    title:"软驱主轴电机", src:"outer-rotor.jpg", alt:"拆开的外转子电机，左下为定子线圈，右上为转子和轴",
    source:"Floppy_drive_spindle_motor_open.jpg", author:"Sebastian Koppehel", shareAlike:false,
    items:[
      [15, 59, "定子绕组", "电路板上的一圈线圈固定不动。各线圈产生的磁动势叠加，可以形成沿圆周移动的磁场。"],
      [81, 20, "外转子", "右上角是拆下的杯形转子。装回后，杯的内壁环绕定子外缘。"],
      [68, 36, "转轴", "转轴与转子固定在一起。机械转角指的是这个部件相对定子的转角。"]
    ],
    hint:"想一想，线圈本身不转，为什么能让外面的杯形转子旋转？"
  },
  {
    title:"Micronel U65MX 定子", src:"stator.jpg", alt:"可以看到六处铜色线圈和朝向中心的铁芯齿部",
    source:"Stator_Winding_of_a_BLDC_Motor.jpg", author:"Medvedev", shareAlike:true,
    items:[
      [53, 24, "绕组", "观察上方的漆包线。电流和匝数共同决定磁动势，照片不能给出绕组的电阻与接线方式。"],
      [46, 61, "铁芯齿部", "绕组套在铁芯的齿上。朝向中心的弧形表面靠近气隙，铁芯为磁通提供路径。"],
      [53, 44, "中心区域", "观察线圈和齿部朝向。与前一幅外转子电机相比，两者的气隙所在位置不同。"]
    ],
    hint:"六处线圈是否代表六相？线圈可以串联或并联成一相。判断相数还要查看接线和绕组分组。"
  }
];
function selectPart(index) {
  for (const panel of [$("pins"), $("parts")]) {
    Array.from(panel.children).forEach((button, i) => button.setAttribute("aria-pressed", i === index));
  }
}
function showPhoto(index) {
  const item = photos[index];
  $("photo-title").textContent = item.title;
  $("photo").src = "web/images/" + item.src;
  $("photo").alt = item.alt;
  $("question").textContent = item.hint;
  $("outer").setAttribute("aria-pressed", index === 0);
  $("inner").setAttribute("aria-pressed", index === 1);
  const license = item.shareAlike ? "by-sa" : "by";
  $("credits").innerHTML = `<a href="https://commons.wikimedia.org/wiki/File:${item.source}" target="_blank" rel="noopener">照片来源</a>　${item.author}　<a href="https://creativecommons.org/licenses/${license}/3.0/" target="_blank" rel="noopener">CC ${license.toUpperCase()} 3.0</a>　缩略图，编号可隐藏`;
  $("pins").replaceChildren();
  $("parts").replaceChildren();
  item.items.forEach(([x,y,name,explain], i) => {
    const pin = document.createElement("button"), part = document.createElement("button");
    pin.textContent = i+1;
    pin.setAttribute("aria-label", "观察"+name);
    pin.style.left = x+"%";
    pin.style.top = y+"%";
    part.innerHTML = `<span>${i+1}</span><strong>${name}</strong><small>${explain}</small>`;
    part.onclick = pin.onclick = () => selectPart(i);
    $("pins").append(pin);
    $("parts").append(part);
  });
  selectPart(0);
}
$("outer").onclick = () => showPhoto(0);
$("inner").onclick = () => showPhoto(1);
$("toggle-pins").onclick = () => {
  const hidden = !$("pins").hidden;
  $("pins").hidden = hidden;
  $("toggle-pins").textContent = hidden ? "显示标记" : "隐藏标记";
  $("toggle-pins").setAttribute("aria-pressed", !hidden);
};

function switchPage() {
  stop();
  const pages = document.querySelectorAll("main > section");
  const active = Array.from(pages).find(page => "#" + page.id === location.hash) || pages[0];
  pages.forEach(page => page.hidden = page !== active);
  document.querySelectorAll("nav a").forEach(link => {
    if (link.hash === "#" + active.id) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", switchPage);
setUpPhasor();
drawCurves();
drawField();
drawArm();
showPhoto(0);
switchPage();
