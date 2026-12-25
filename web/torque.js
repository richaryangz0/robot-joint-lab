"use strict";

// Loaded after lab.js. Use the lab's SVG and range helpers, with no shared simulation state.
(() => {
  const rotor = $("rotor-angle"), phase = $("field-angle");
  const { polePairs, fluxWb, resistanceOhm } = JointLab.exampleMotor;
  const peak = JointLab.phasePeak.toFixed(2);
  const samples = [];
  let following = false;
  const wrap = angle => ((angle % 360) + 360) % 360;
  const signed = angle => wrap(angle + 180) - 180;

  function currentPoint() {
    const mechanical = rotor.valueAsNumber;
    const setting = phase.valueAsNumber;
    const fieldDeg = following ? wrap(setting + mechanical * polePairs) : setting;
    const { currents } = JointLab.field(fieldDeg);
    const model = JointLab.motorPoint(currents, mechanical);
    // Preserve an explicit +180° or −180° selection in the display and CSV.
    const delta = following ? setting : signed(fieldDeg - model.electricalDeg);
    return { ...model, mechanical, fieldDeg, delta, currents, following };
  }

  function drawDials(p) {
    const teal = "var(--teal)", orange = "var(--a)";
    const deg = p.electricalDeg;
    let poles = "", ticks = "";
    for (let i = 0; i < 4; i++) {
      const north = i % 2 === 0;
      const color = north ? "#a43e25" : "#205fa5";
      poles += `<g transform="rotate(${i*90})">
        <path d="M58 -52 A78 78 0 0 1 58 52 L34 30 A45 45 0 0 0 34 -30Z"
         fill="${north ? "#fbd3bf" : "#cce2f9"}" stroke="${color}" stroke-width="1.5"/>
        <g transform="translate(62 0) rotate(${p.mechanical-i*90})">
          ${text(0,6,north ? "N" : "S",18,color)}
        </g></g>`;
    }
    for (let i = 0; i < 360; i += 15) {
      ticks += `<g transform="rotate(${i})">${line(93,0,i%90 ? 97 : 102,0,"#819ea2",i%90 ? 1 : 2)}</g>`;
    }
    const a = deg * radian, b = p.fieldDeg * radian;
    const arc = p.delta === 0 ? "" : `<path fill="#d7eeeb" stroke="#8fbfba"
      d="M0 0L${32*Math.cos(a)} ${-32*Math.sin(a)} A32 32 0 0 ${p.delta > 0 ? 0 : 1}
      ${32*Math.cos(b)} ${-32*Math.sin(b)} Z"/>`;
    const dial = `<circle r="90" fill="white" stroke="#93b2b4" stroke-width="1.2"/>${ticks}`;
    $("rotor-dials").innerHTML = `
      <g transform="translate(125 108)">
        ${dial}
        <g transform="rotate(${-p.mechanical})">
          <circle r="82" fill="#e3eaec" stroke="#778b90"/>
          ${poles}
          <circle r="39" fill="white" stroke="#93a9ad" stroke-width="2"/>
          <circle r="21" fill="#d9e3e4" stroke="#779397" stroke-width="1.5"/>
          <path d="M15 -4H35V4H15Z" fill="#536771"/>
          <circle r="6" fill="#688286"/>
          <path d="M87 0l-9 -5v10Z" fill="#132d37"/>
        </g>
        ${text(0,126,"θm = " + p.mechanical+"°",17,"var(--ink)")}
      </g>
      <g transform="translate(375 108)">
        ${dial}
        ${line(-90,0,90,0,"#c8d6d8")}${line(0,-90,0,90,"#c8d6d8")}
        ${arc}
        ${arrow(0,0,p.fieldDeg,89,teal,5)}
        ${arrow(0,0,deg,63,orange,4)}
        <g transform="translate(${-98*Math.sin(a)} ${-98*Math.cos(a)})">
          <circle r="9.5" fill="#465c69"/>
          ${text(0,4,"q",15,"white")}
        </g>
        ${line(0,0,-76*Math.sin(a),-76*Math.cos(a),p.delta === 90 ? "white" : "#586d78",2,"5 4")}
        <circle r="4" fill="var(--ink)"/>
        ${text(0,126,"θe = "+deg+"°",17,"var(--ink)")}
      </g>`;
    $("rotor-dials").setAttribute("aria-label", `机械角 ${p.mechanical} 度，转子电角度 ${deg} 度，电流方向 ${p.fieldDeg} 度`);
  }

  function render() {
    const p = currentPoint();
    drawDials(p);
    progress(rotor);
    progress(phase);
    $("rotor-reading").value = rotor.value + "°";
    $("field-reading").value = phase.value + "°";
    $("lead-value").textContent = p.delta + "°";
    show("torque-value", fixed(p.torqueNm * 1000, 1), "mN·m");
    show("loss-value", fixed(p.copperW), "W");
    ["a", "b", "c"].forEach((key, i) => {
      $("motor-i" + key).textContent = fixed(p.currents[i]) + " A";
    });
    $("reading-status").textContent = p.torqueNm > 1e-12 ? "逆时针转矩" :
      p.torqueNm < -1e-12 ? "顺时针转矩" : "转矩为零";
    $("motor-angles").textContent = `θe = ${polePairs} × ${p.mechanical}° ≡ ${p.electricalDeg}°（模 360°）　φ = ${p.fieldDeg}°　δ = φ − θe ≡ ${p.delta}°`;
    $("motor-dq").textContent = `id = ${peak} cos δ ≈ ${fixed(p.d,4)} A　iq = ${peak} sin δ ≈ ${fixed(p.q,4)} A`;
    $("motor-t").textContent = `T = (3/2) × ${polePairs} × ${fluxWb.toFixed(3)} × iq ≈ ${fixed(p.torqueNm,5)} N·m`;
    $("motor-cu").textContent = `Pcu = ${resistanceOhm} × (iA² + iB² + iC²) = ${fixed(p.copperW)} W`;
  }

  function setMode(follow) {
    following = follow;
    $("hold-field").setAttribute("aria-pressed", !follow);
    $("follow-field").setAttribute("aria-pressed", follow);
    $("field-label").textContent = follow ? "设定电角差 δ" : "电流方向 φ";
    phase.min = follow ? -180 : 0;
    phase.max = follow ? 180 : 360;
    phase.value = 90;
    $("field-range").firstElementChild.textContent = phase.min + "°";
    $("field-range").lastElementChild.textContent = phase.max + "°";
    render();
  }

  function logPoint() {
    const p = currentPoint();
    const row = [p.following ? "跟随" : "固定", p.mechanical, p.electricalDeg, p.fieldDeg,
      p.delta, fixed(p.torqueNm * 1000, 2), fixed(p.copperW)];
    samples.push(row);
    $("take-point").textContent = `记录读数 (${samples.length})`;
    const tr = $("samples").insertRow();
    // Keep the four main readings together on narrow displays.
    for (const i of [0, 1, 5, 6, 2, 3, 4]) {
      tr.insertCell().textContent = String(row[i]) + (i > 0 && i < 5 ? "°" : "");
    }
    $("records").hidden = false;
    $("clear-log").disabled = $("save-log").disabled = false;
    $("log-hint").textContent = `已记录 ${samples.length} 组。比较同一机械角下两种模式的转矩和铜损。`;
  }

  const hint = $("log-hint").textContent;
  $("clear-log").onclick = () => {
    samples.length = 0;
    $("take-point").textContent = "记录读数";
    $("samples").replaceChildren();
    $("records").hidden = true;
    $("clear-log").disabled = $("save-log").disabled = true;
    $("log-hint").textContent = hint;
  };
  $("save-log").onclick = () => {
    const header = "模式,机械角_deg,电角度_deg,电流方向_deg,电角差_deg,电磁转矩_mNm,三相铜损_W,极对数,每相磁链峰值_Wb,相电阻_ohm,相电流峰值_A";
    const lines = samples.map(row => [...row, polePairs, fluxWb, resistanceOhm, peak].join(","));
    const csv = new Blob(["\uFEFF", [header, ...lines].join("\r\n")], { type: "text/csv;charset=utf-8" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(csv);
    link.download = "关节实验室-转矩静态计算.csv";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
  $("take-point").onclick = logPoint;
  $("hold-field").onclick = () => { if (following) setMode(false); };
  $("follow-field").onclick = () => { if (!following) setMode(true); };
  $("motor-reset").onclick = () => { rotor.value = 0; setMode(false); };
  $("motor-steps").querySelectorAll("button").forEach(button => {
    button.onclick = () => { rotor.value = parseInt(button.textContent, 10); render(); };
  });
  rotor.oninput = phase.oninput = render;
  setMode(false);
})();
