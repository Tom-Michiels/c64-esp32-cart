// Builds c64-esp32-cartridge.pptx.
//
//   npm install pptxgenjs react react-dom react-icons sharp
//   PPTX_SKILL=<folder with scripts/apply_theme.js> node build_deck.js
//
// Without PPTX_SKILL the deck is still written, but with PowerPoint's stock
// theme colours instead of the ones in THEME.
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const HERE = __dirname;
const ROOT = path.join(HERE, "..");
const OUT = path.join(HERE, "c64-esp32-cartridge.pptx");
const IMG = {
  top: path.join(ROOT, "hardware/out/board_top.png"),
  bottom: path.join(ROOT, "hardware/out/board_bottom.png"),
  copper: path.join(ROOT, "hardware/out/copper_layers.png"),
  doom: path.join(HERE, "assets/doom_frames.png"),
};
// Pictures of the case: [file, crop left, top, width, height] in pixels of the
// 2000 x 1334 originals. They go into the deck as JPEG, 1600 pixels wide.
const CASE = {
  hero: ["hero.png", 190, 70, 1560, 1180],
  side: ["side.png", 150, 320, 1700, 756],
  rear: ["rear.png", 228, 120, 1560, 1155],
  detail: ["detail.png", 450, 0, 1300, 1334],
  // the assembled board without the case; the two views from above are 1334 x 2000
  board: ["board.png", 120, 60, 1760, 1214],
  boardTop: ["board_top.png", 130, 90, 1074, 1830],
  boardBottom: ["board_bottom.png", 130, 90, 1074, 1830],
};

const THEME = {
  name: "C64 ESP32 cartridge",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: "1A1A2E", lt1: "FFFFFF", dk2: "352879", lt2: "F1F0FA",
    accent1: "6C5EB5",   // the C64
    accent2: "2F8F5B",   // the ESP32
    accent3: "E09F1F",   // the cartridge's logic
    accent4: "C8553D",   // limits and warnings
    accent5: "5F6B7A",   // neutral
    accent6: "1F8A8A",   // memory
    hlink: "6C5EB5", folHlink: "5F6B7A",
  },
};
const MONO = "Courier New";
const W = 13.333, L = 0.6, R = W - 0.6, CW = R - L;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "C64 ESP32 cartridge";
pres.author = "C64 ESP32 cartridge project";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const S = pres.ShapeType;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "TITLE", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.45, w: 5.7, h: 2.25, fontSize: 54, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.95, w: 5.6, h: 1.3, fontSize: 18, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SECTION", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 3.1, w: 8.6, h: 1.0, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.2, w: 8.2, h: 1.2, fontSize: 18, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
const footer = (color) => [
  { text: { text: "C64 ESP32 cartridge · rev D · untested prototype", options: { x: L, y: 7.0, w: 7, h: 0.3, fontSize: 10, color, margin: 0, isTextBox: true } } },
];
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: L, y: 0.42, w: CW, h: 0.85, fontSize: 32, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 }, text: "" } },
    ...footer(C.accent5),
  ],
  slideNumber: { x: R - 0.7, y: 7.0, w: 0.7, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});
pres.defineSlideMaster({
  title: "CONTENT_DARK", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: L, y: 0.42, w: CW, h: 0.85, fontSize: 32, bold: true, color: C.background1, align: "left", valign: "middle", margin: 0 }, text: "" } },
    ...footer(C.background1),
  ],
  slideNumber: { x: R - 0.7, y: 7.0, w: 0.7, h: 0.3, fontSize: 10, color: C.background1, align: "right" },
});

// ---------------------------------------------------------------- helpers
const tint = (color, t = 86) => ({ color, transparency: t });
const onColor = (color) => (color === C.accent3 ? C.text1 : C.background1);

// "text with `mono` parts" -> runs
function rt(str, base = {}) {
  return str.split("`").map((p, i) => ({ text: p, options: Object.assign({}, base, i % 2 ? { fontFace: MONO, bold: true } : {}) })).filter((r) => r.text.length);
}
function T(s, text, x, y, w, h, o = {}) {
  const runs = typeof text === "string" ? rt(text) : text;
  s.addText(runs, Object.assign({ x, y, w, h, isTextBox: true, margin: 0, fontSize: 14, color: C.text1, align: "left", valign: "top" }, o));
}
function bullets(s, items, x, y, w, h, o = {}) {
  const runs = [];
  items.forEach((it, i) => {
    const parts = rt(it);
    parts.forEach((p, j) => {
      const last = j === parts.length - 1;
      p.options = Object.assign({}, p.options, j === 0 ? { bullet: { indent: 14 } } : {}, last && i < items.length - 1 ? { breakLine: true } : {});
      if (j === 0) p.options.paraSpaceAfter = o.gap ?? 5;
      runs.push(p);
    });
  });
  s.addText(runs, Object.assign({ x, y, w, h, isTextBox: true, margin: 0, fontSize: 14, color: C.text1, align: "left", valign: "top" }, o));
}
function card(s, x, y, w, h, fill = { color: C.background2 }, r = 0.1) {
  s.addShape(S.roundRect, { x, y, w, h, rectRadius: r, fill });
}
// A filled box with centred text: the "chip" of every diagram.
function block(s, text, x, y, w, h, color, o = {}) {
  const solid = o.solid !== false;
  s.addText(typeof text === "string" ? rt(text) : text, Object.assign({
    x, y, w, h, shape: S.roundRect, rectRadius: 0.08, isTextBox: true,
    fill: solid ? { color } : tint(color, o.t ?? 82),
    color: solid ? onColor(color) : C.text1,
    fontSize: 14, bold: solid, align: "center", valign: "middle", margin: 6,
  }, o.text || {}));
}
function arrow(s, x1, y1, x2, y2, o = {}) {
  const line = { color: o.color ?? C.accent5, width: o.width ?? 2 };
  if (o.end !== "none") line.endArrowType = o.end ?? "triangle";
  if (o.begin) line.beginArrowType = o.begin;
  if (o.dash) line.dashType = o.dash;
  s.addShape(S.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: x2 < x1, flipV: y2 < y1, line });
}
const ICONS = {};
async function loadIcons(names) {
  for (const n of names) {
    const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[n], { color: "#FFFFFF", size: 256 }));
    const buf = await sharp(Buffer.from(svg)).resize(256, 256, { fit: "contain", background: { r: 0, g: 0, b: 0, alpha: 0 } }).png().toBuffer();
    ICONS[n] = "image/png;base64," + buf.toString("base64");
  }
}
const PHOTOS = {};
async function loadPhotos() {
  for (const [name, [file, left, top, width, height]] of Object.entries(CASE)) {
    const buf = await sharp(path.join(ROOT, "case/renders", file)).extract({ left, top, width, height })
      .resize({ width: 1600, withoutEnlargement: true }).jpeg({ quality: 88 }).toBuffer();
    PHOTOS[name] = { data: "image/jpeg;base64," + buf.toString("base64"), ratio: width / height };
  }
}
// A picture of the case, h high; returns its width.
function photo(s, name, x, y, h, altText) {
  const w = h * PHOTOS[name].ratio;
  s.addImage({ data: PHOTOS[name].data, x, y, w, h, altText });
  return w;
}
function icon(s, name, x, y, d, color) {
  s.addShape(S.ellipse, { x, y, w: d, h: d, fill: { color } });
  const k = d * 0.5;
  s.addImage({ data: ICONS[name], x: x + (d - k) / 2, y: y + (d - k) / 2, w: k, h: k, altText: "" });
}
function num(s, n, x, y, d, color) {
  s.addText(String(n), { x, y, w: d, h: d, shape: S.ellipse, isTextBox: true, fill: { color }, color: onColor(color), fontSize: Math.round(d * 30), bold: true, align: "center", valign: "middle", margin: 0 });
}
function stat(s, big, label, x, y, w, h, color, size = 32) {
  card(s, x, y, w, h);
  T(s, big, x + 0.25, y + 0.15, w - 0.5, h * 0.52, { fontSize: size, bold: true, color, valign: "middle" });
  T(s, label, x + 0.25, y + h * 0.62, w - 0.5, h * 0.34, { fontSize: 13, color: C.accent5 });
}
function wave(s, x0, yTop, w, amp, total, changes, color) {
  const X = (t) => (t / total) * w, Y = (l) => (l ? 0 : amp);
  let lvl = changes[0][1];
  const pts = [{ x: 0, y: Y(lvl) }];
  for (let i = 1; i < changes.length; i++) {
    const [t, l] = changes[i];
    pts.push({ x: X(t), y: Y(lvl) }, { x: X(t), y: Y(l) });
    lvl = l;
  }
  pts.push({ x: w, y: Y(lvl) });
  s.addShape(S.custGeom, { x: x0, y: yTop, w, h: amp, points: pts, line: { color, width: 2.5 } });
}

let section = "";
function slide(title, notes, master = "CONTENT") {
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function divider(n, title, text, iconName) {
  const s = pres.addSlide({ masterName: "SECTION", sectionTitle: section });
  T(s, "0" + n, 0.8, 1.7, 3, 1.3, { fontSize: 80, bold: true, color: C.accent1 });
  s.addText(title, { placeholder: "title" });
  s.addText(text, { placeholder: "body" });
  icon(s, iconName, 9.9, 2.4, 2.6, C.accent1);
  return s;
}

// ================================================================= slides
async function build() {
  await loadIcons(["FaPen", "FaEye", "FaHandPaper", "FaBolt", "FaMemory", "FaExchangeAlt", "FaSlidersH", "FaDotCircle",
    "FaGamepad", "FaListUl", "FaSdCard", "FaWifi", "FaCloud", "FaLayerGroup", "FaHdd", "FaSearch", "FaCode", "FaSave",
    "FaTimes", "FaCheck", "FaExclamationTriangle", "FaClock", "FaPlug", "FaMicrochip", "FaHourglassHalf", "FaLock",
    "FaTv", "FaLightbulb", "FaCogs", "FaArrowUp", "FaArrowDown", "FaPowerOff", "FaRandom", "FaStopwatch", "FaBan",
    "FaQuestion", "FaBatteryHalf", "FaVolumeMute", "FaTools", "FaCube", "FaGripLines", "FaTag"]);
  await loadPhotos();

  // ---------------------------------------------------------------- 1
  section = "Overview";
  pres.addSection({ title: section });
  {
    const s = pres.addSlide({ masterName: "TITLE", sectionTitle: section });
    s.addText("C64 ESP32 cartridge", { placeholder: "title" });
    s.addText("A general-purpose expansion cartridge for the Commodore 64, built around an ESP32\u2011S3", { placeholder: "body" });
    T(s, "How it works, what it can do, how the electronics are built, and the case around it", 0.8, 5.5, 5.6, 0.6, { fontSize: 14, color: C.background1 });
    T(s, "Rev D · checked in simulation · untested prototype", 0.8, 6.55, 5.6, 0.3, { fontSize: 12, color: C.background1 });
    const ph = (R - 6.9) / PHOTOS.hero.ratio;
    photo(s, "hero", 6.9, (7.5 - ph) / 2, ph, "Rendering of the cartridge in its case: a dark transparent shell with a label field and three keys, the board's gold fingers sticking out");
    s.addNotes("This deck explains the cartridge in four parts: how it talks to the C64, what you can do with it, how the electronics work, and the case around it. Everything shown is revision D: the design after a verification round that found and fixed five defects. It has been checked in simulation, but no board has been built and no case has been printed yet.");
  }

  // ---------------------------------------------------------------- 2
  {
    const s = slide("A modern computer behind a 1982 one",
      "The idea in one picture. The C64 is slow but has the screen, the sound chip and the keyboard. The ESP32 is fast and has Wi-Fi and storage. The cartridge sits between them and does the part neither can do alone: the exact bus timing and the voltage translation.");
    const cols = [
      { x: L, color: C.accent1, ic: "FaTv", head: "Commodore 64", sub: "1982 · 5 V logic", items: ["6510 processor at 1 MHz", "64 KB of memory", "VIC-II picture, SID sound", "Keyboard, joysticks, disk drive"] },
      { x: L + 4.316, color: C.accent3, ic: "FaCogs", head: "The cartridge", sub: "17 chips, two of them programmable", items: ["Does the bus timing the ESP32 cannot", "1 MB of memory the C64 sees as ROM", "Bridges 5 V and 3.3 V logic", "Three push buttons"] },
      { x: L + 8.633, color: C.accent2, ic: "FaMicrochip", head: "ESP32-S3 board", sub: "a dev board, plugged in", items: ["Two cores at 240 MHz", "8 MB of memory, 16 MB flash", "Wi-Fi, Bluetooth, USB", "Runs the actual software"] },
    ];
    for (const c of cols) {
      card(s, c.x, 1.55, 3.5, 3.75, tint(c.color));
      icon(s, c.ic, c.x + 0.25, 1.78, 0.7, c.color);
      T(s, c.head, c.x + 1.1, 1.78, 2.3, 0.4, { fontSize: 18, bold: true, valign: "middle" });
      T(s, c.sub, c.x + 1.1, 2.18, 2.3, 0.3, { fontSize: 12, color: C.accent5 });
      bullets(s, c.items, c.x + 0.3, 2.8, 3.0, 2.4, { fontSize: 15, gap: 7 });
    }
    arrow(s, L + 3.58, 3.4, L + 4.24, 3.4, { begin: "triangle", width: 2.5 });
    arrow(s, L + 7.9, 3.4, L + 8.55, 3.4, { begin: "triangle", width: 2.5 });
    card(s, L, 5.6, CW, 1.05);
    icon(s, "FaLightbulb", L + 0.25, 5.8, 0.65, C.text2);
    T(s, "The ESP32 does the heavy work. The C64 stays the screen, the sound chip and the keyboard, or runs its own programs with the cartridge helping.", L + 1.15, 5.6, CW - 1.4, 1.05, { fontSize: 16, valign: "middle" });
  }

  // ---------------------------------------------------------------- 3
  {
    const s = slide("The board at a glance",
      "Top and bottom of the assembled board, as renderings of the design files: nothing has been built. On top, the ESP32 dev board and the two programmable logic chips are plugged into their sockets. The board is as wide as an original cartridge board and 100 mm long. All chips are in packages that can be soldered by hand. The control logic sits in the two socketed chips, so a logic error found later does not need a new board.");
    const bh = 4.69, bw = bh * PHOTOS.boardTop.ratio;
    photo(s, "boardTop", L + (2.75 - bw) / 2, 1.5, bh, "Top side of the assembled board: the ESP32 dev board on its sockets along the left, four chips beside it, the two logic chips in sockets on the right, three push buttons and the edge fingers");
    photo(s, "boardBottom", L + 2.95 + (2.75 - bw) / 2, 1.5, bh, "Bottom side of the board: three memory chips, four latches and small parts");
    T(s, "Top", L, 6.25, 2.75, 0.3, { fontSize: 12, color: C.accent5, align: "center" });
    T(s, "Bottom", L + 2.95, 6.25, 2.75, 0.3, { fontSize: 12, color: C.accent5, align: "center" });
    const st = [["58 × 100 mm", "as wide as a stock cartridge board", C.text2], ["4 layers", "one of them a ground plane", C.text2],
      ["17 chips", "hand-solderable, on both sides", C.accent3], ["1 MB", "memory that looks like ROM to the C64", C.accent6],
      ["3 buttons", "free for the ESP32 software", C.accent2], ["2 sockets", "logic chips that can be reprogrammed", C.accent1]];
    st.forEach((d, i) => stat(s, d[0], d[1], 6.75 + (i % 2) * 3.09, 1.5 + Math.floor(i / 2) * 1.72, 2.89, 1.5, d[2], 26));
  }

  // ---------------------------------------------------------------- assembled
  {
    const s = slide("Three parts plug in",
      "The same board from an angle, as it will look when assembled. The ESP32-S3 dev board is not soldered on: it plugs into two rows of sockets, so it can be taken off to flash it or be replaced. The two programmable logic chips sit in sockets as well. Everything else is soldered. This is a rendering of the design files; nothing has been built.");
    const h = 5.15, w = photo(s, "board", L, 1.5, h, "The assembled board from an angle: the black ESP32 dev board with its metal-capped module stands on two rows of sockets, the two logic chips sit in sockets beside it");
    const tx = L + w + 0.4, tw = R - tx;
    const rows = [
      ["FaMicrochip", C.accent2, "ESP32-S3 dev board", "On two 22-pin sockets: antenna towards the C64, USB-C at the far end."],
      ["FaCogs", C.accent3, "Two logic chips", "ATF22V10C in sockets: the bus timing. A logic error is fixed by burning them again."],
      ["FaDotCircle", C.accent1, "Three push buttons", "Free for the ESP32 software."],
      ["FaPlug", C.text2, "Edge connector", "44 gold fingers into the C64's expansion port."],
    ];
    rows.forEach((r, i) => {
      const y = 1.5 + i * 1.08;
      icon(s, r[0], tx, y + 0.05, 0.6, r[1]);
      T(s, r[2], tx + 0.85, y, tw - 0.85, 0.35, { fontSize: 16, bold: true, valign: "middle" });
      T(s, r[3], tx + 0.85, y + 0.37, tw - 0.85, 0.6, { fontSize: 13, color: C.accent5 });
    });
    card(s, tx, 5.85, tw, 0.8, tint(C.accent4, 88));
    T(s, "A rendering of the design files: nothing has been built.", tx + 0.2, 5.85, tw - 0.4, 0.8, { fontSize: 12, valign: "middle" });
  }

  // ---------------------------------------------------------------- section 1
  section = "How it talks to the C64";
  pres.addSection({ title: section });
  divider(1, "How it talks to the C64", "The expansion port, the timing problem, and the building blocks every application is made of", "FaExchangeAlt");

  // ---------------------------------------------------------------- 5
  {
    const s = slide("What the expansion port offers",
      "The expansion port carries the complete processor bus plus a handful of control lines. Two things matter most: the C64 tells the cartridge when an access is meant for it (the IO and ROM select lines), and the cartridge can halt the processor with DMA and take over the bus.");
    const rows = [
      ["A0–A15", "both", "Address: which memory cell (16 lines)"],
      ["D0–D7", "both", "Data: the byte being read or written"],
      ["PHI2  R/W  BA", "out", "Clock, read-or-write, and “the video chip needs the bus”"],
      ["/IO1  /IO2  /ROML  /ROMH", "out", "The C64 says: this access is meant for the cartridge"],
      ["/DMA", "in", "The cartridge halts the processor and takes over the bus"],
      ["/EXROM  /GAME", "in", "The cartridge announces that it carries ROM"],
      ["/IRQ  /NMI  /RESET", "in", "The cartridge interrupts or resets the C64"],
      ["+5 V  GND", "out", "Power for the cartridge"],
    ];
    const top = 1.5, rh = 0.64;
    block(s, "C64", L, top, 1.4, rh * 8, C.accent1, { text: { fontSize: 20 } });
    block(s, "Cartridge", 5.5, top, 1.6, rh * 8, C.accent3, { text: { fontSize: 18 } });
    rows.forEach((r, i) => {
      const y = top + i * rh;
      T(s, r[0], 2.1, y + 0.06, 3.3, 0.28, { fontSize: 13, fontFace: MONO, bold: true, align: "center" });
      const col = r[1] === "out" ? C.accent1 : r[1] === "in" ? C.accent3 : C.accent5;
      if (r[1] === "in") arrow(s, 5.4, y + 0.44, 2.1, y + 0.44, { color: col, width: 2.5 });
      else arrow(s, 2.1, y + 0.44, 5.4, y + 0.44, { color: col, width: 2.5, begin: r[1] === "both" ? "triangle" : undefined });
      T(s, r[2], 7.5, y, R - 7.5, rh, { fontSize: 14, valign: "middle" });
    });
  }

  // ---------------------------------------------------------------- 6
  {
    const s = slide("The ESP32 is too slow for the bus itself",
      "This is the central design decision. The C64 bus needs signals to change within tens of nanoseconds of the clock edge, every microsecond. A microcontroller running Wi-Fi cannot promise that, and its pins are 3.3 volts. So the ESP32 only prepares an address and a byte in latches and asks; two logic chips then perform exactly one correctly timed cycle.");
    card(s, L, 1.5, 5.9, 2.45, tint(C.accent1));
    T(s, "The C64 bus: one cycle every microsecond", L + 0.3, 1.65, 5.3, 0.4, { fontSize: 16, bold: true });
    wave(s, L + 0.4, 2.3, 5.1, 0.5, 4, [[0, 0], [0.5, 1], [1, 0], [1.5, 1], [2, 0], [2.5, 1], [3, 0], [3.5, 1]], C.accent1);
    arrow(s, L + 0.4, 3.0, L + 0.4 + 1.275, 3.0, { begin: "triangle", width: 1.25, color: C.text1 });
    T(s, "1 µs", L + 0.4, 3.05, 1.275, 0.25, { fontSize: 11, align: "center" });
    T(s, "Signals must switch within tens of nanoseconds of the clock edge, at 5 V.", L + 1.95, 2.98, 3.75, 0.8, { fontSize: 14 });
    card(s, L + 6.233, 1.5, 5.9, 2.45, tint(C.accent2));
    T(s, "The ESP32: fast, but not punctual", L + 6.533, 1.65, 5.3, 0.4, { fontSize: 16, bold: true });
    bullets(s, ["Software reacts in microseconds, not nanoseconds", "Wi-Fi and interrupts add pauses at random moments", "Its pins work at 3.3 V; 5 V would damage them"], L + 6.533, 2.25, 5.3, 1.6);

    T(s, "The answer: simple logic does the punctual part", L, 4.3, CW, 0.4, { fontSize: 18, bold: true, color: C.text2 });
    const bw = 2.6, gap = (CW - 4 * bw) / 3, y = 4.95, h = 1.45;
    const steps = [["The ESP32 loads an address and a byte, at its own pace", C.accent2], ["Latches hold them, off the bus", C.accent3],
      ["Logic runs exactly one bus cycle, timed by the C64’s clock", C.accent3], ["The byte lands in C64 memory", C.accent1]];
    steps.forEach((st, i) => {
      const x = L + i * (bw + gap);
      block(s, st[0], x, y, bw, h, st[1], { solid: false, t: 78 });
      if (i < 3) arrow(s, x + bw + 0.06, y + h / 2, x + bw + gap - 0.06, y + h / 2, { width: 2.5 });
    });
  }

  // ---------------------------------------------------------------- 7
  {
    const s = slide("Eight building blocks",
      "Everything the cartridge can do is a combination of these eight. The first four are about the bus: writing, reading, being called by the C64, and taking the bus without being asked. The next three are things the C64 sees permanently. The buttons are for the ESP32 software.");
    const b = [
      ["FaPen", "Write into the C64", "Any memory or I/O address, up to one byte per cycle.", C.accent2],
      ["FaEye", "Read from the C64", "Any address, while the processor is halted.", C.accent2],
      ["FaHandPaper", "Trap", "A C64 access to `$DE00–$DFFF` halts the processor. The ESP32 sees what was accessed.", C.accent1],
      ["FaBolt", "Take the bus unasked", "While the C64 is in reset, or while the video chip has stopped the processor.", C.accent2],
      ["FaMemory", "ROM emulation", "2 × 512 KB that the C64 sees as cartridge ROM, in 64 banks.", C.accent6],
      ["FaExchangeAlt", "I/O RAM", "2 × 512 bytes at `$DE00–$DFFF`, read and written by the C64 at full speed.", C.accent6],
      ["FaSlidersH", "Control lines", "`/EXROM`, `/GAME`, `/IRQ`, `/NMI` and `/RESET` under ESP32 control.", C.accent3],
      ["FaDotCircle", "Buttons", "Three push buttons the ESP32 software can read.", C.accent3],
    ];
    const cw = 2.85, gap = (CW - 4 * cw) / 3, ch = 2.4;
    b.forEach((d, i) => {
      const x = L + (i % 4) * (cw + gap), y = 1.5 + Math.floor(i / 4) * (ch + 0.3);
      card(s, x, y, cw, ch);
      icon(s, d[0], x + 0.2, y + 0.2, 0.6, d[3]);
      T(s, d[1], x + 0.95, y + 0.2, cw - 1.1, 0.6, { fontSize: 15, bold: true, valign: "middle" });
      T(s, d[2], x + 0.2, y + 1.0, cw - 0.4, ch - 1.1, { fontSize: 14 });
    });
  }

  // ---------------------------------------------------------------- 8
  {
    const s = slide("Three safe moments to take the bus",
      "Halting the processor at a random moment can swallow one of its write cycles and crash the program. So the bus is only taken at three moments that are known to be safe. The trap is the workhorse. Reset is used to prepare the machine. The bad-line grab is the only way in without the program's cooperation. In all three cases the ESP32 only asks and the logic chooses the moment, so nothing depends on the ESP32 being punctual.");
    const cols = [
      ["Trap", "FaHandPaper", C.accent1, "The C64 program touches `$DE00–$DFFF`. The logic stops the processor right after the instruction that did it.", "Anything the C64 program asks for: load a file, send a byte, switch a bank."],
      ["In reset", "FaPowerOff", C.accent2, "The ESP32 holds `/RESET` low and takes the bus. Nothing is running, so nothing is lost.", "Preparing the machine: loading cartridge images and programs before the start."],
      ["On a bad line", "FaStopwatch", C.accent3, "On 25 lines of every picture the video chip stops the processor for 40 cycles. The logic lets the ESP32 in then.", "Getting in without the program’s help: monitor, screenshots, incoming modem bytes."],
    ];
    const cw = 3.85, gap = (CW - 3 * cw) / 2;
    cols.forEach((c, i) => {
      const x = L + i * (cw + gap);
      card(s, x, 1.5, cw, 4.1, tint(c[2]));
      num(s, i + 1, x + 0.25, 1.72, 0.6, c[2]);
      T(s, c[0], x + 1.05, 1.72, cw - 1.3, 0.6, { fontSize: 20, bold: true, valign: "middle" });
      T(s, c[3], x + 0.3, 2.6, cw - 0.6, 1.3, { fontSize: 14 });
      T(s, "GOOD FOR", x + 0.3, 4.0, cw - 0.6, 0.25, { fontSize: 11, bold: true, color: C.accent5, charSpacing: 1 });
      T(s, c[4], x + 0.3, 4.3, cw - 0.6, 1.2, { fontSize: 14 });
    });
    card(s, L, 5.9, CW, 0.75, tint(C.accent4));
    icon(s, "FaExclamationTriangle", L + 0.2, 6.02, 0.5, C.accent4);
    T(s, "At any other moment, taking the bus could swallow a write by the processor. The ESP32 only asks; the logic picks the moment.", L + 0.95, 5.9, CW - 1.2, 0.75, { fontSize: 14, valign: "middle" });
  }

  // ---------------------------------------------------------------- 9
  {
    const s = slide("A trap, step by step",
      "A trap is how the C64 program calls the cartridge. The program touches an address in the cartridge's I/O area. The logic waits until the instruction is complete, then halts the processor. The ESP32 then reads what was accessed from two capture latches, does whatever is needed on the bus, and releases it. For the C64 program only time has passed.");
    const steps = [
      ["The C64 program writes a byte to `$DE00`", C.accent1],
      ["The logic notes the access and lets the instruction finish", C.accent3],
      ["One cycle later `/DMA` goes low and the processor stops", C.accent3],
      ["The ESP32 reads what was accessed: address, read or write, data", C.accent2],
      ["The ESP32 reads and writes C64 memory as needed", C.accent2],
      ["The ESP32 lets go. The processor carries on", C.accent1],
    ];
    const bw = 1.85, gap = (CW - 6 * bw) / 5, y = 1.55, h = 2.55;
    steps.forEach((st, i) => {
      const x = L + i * (bw + gap);
      card(s, x, y, bw, h, tint(st[1]));
      num(s, i + 1, x + 0.2, y + 0.2, 0.5, st[1]);
      T(s, st[0], x + 0.2, y + 0.9, bw - 0.35, h - 1.0, { fontSize: 14 });
    });
    T(s, "WHO DRIVES THE BUS", L, 4.5, 4, 0.25, { fontSize: 11, bold: true, color: C.accent5, charSpacing: 1 });
    const u = bw + gap;
    block(s, "C64 processor", L, 4.85, 2 * u + bw / 2 - 0.03, 0.6, C.accent1);
    block(s, "ESP32, through the cartridge", L + 2 * u + bw / 2 + 0.03, 4.85, 3 * u - 0.06, 0.6, C.accent2);
    block(s, "C64", L + 5 * u + bw / 2 + 0.03, 4.85, bw / 2 - 0.03, 0.6, C.accent1);
    card(s, L, 5.8, CW, 0.85);
    icon(s, "FaHourglassHalf", L + 0.2, 5.97, 0.5, C.text2);
    T(s, "A trap can be over in a few microseconds. The C64 program notices nothing, except that time has passed.", L + 0.95, 5.8, CW - 1.2, 0.85, { fontSize: 14, valign: "middle" });
  }

  // ---------------------------------------------------------------- 10
  {
    const s = slide("Memory the C64 sees on the cartridge",
      "Three static RAM chips answer the C64 directly, at full bus speed, without the ESP32 being involved in the access. Two of them appear as cartridge ROM when the EXROM and GAME lines are pulled low; a bank register chooses which 8 KB slice is visible. The third sits in the I/O area and is where emulated chip registers live. The ESP32 fills all three with ordinary write cycles.");
    const bx = 2.0, bw = 2.5, top = 1.55;
    const segs = [["$FFFF", "KERNAL ROM", 0.8, null], ["$DFFF", "", 0.22, C.accent6], ["$DDFF", "I/O chips", 0.58, null], ["$CFFF", "RAM", 0.45, null],
      ["$BFFF", "BASIC ROM", 0.8, C.accent6], ["$9FFF", "RAM", 0.8, C.accent6], ["$7FFF", "RAM", 1.45, null]];
    let y = top; const ys = [];
    segs.forEach((g) => {
      ys.push(y);
      s.addText(g[1], { x: bx, y, w: bw, h: g[2], shape: S.rect, isTextBox: true, fill: g[3] ? tint(g[3], 55) : tint(C.accent1, 82), line: { color: C.background1, width: 1.5 }, fontSize: 12, color: C.text1, align: "center", valign: "middle", margin: 0 });
      T(s, g[0], L, y - 0.02, bx - L - 0.12, 0.24, { fontSize: 11, fontFace: MONO, align: "right" });
      y += g[2];
    });
    T(s, "$0000", L, y - 0.24, bx - L - 0.12, 0.24, { fontSize: 11, fontFace: MONO, align: "right" });
    const cards = [
      ["U19", "I/O RAM · 2 × 512 bytes", "At `$DE00–$DFFF`. The C64 reads and writes it at full speed. Home of emulated chip registers.", ys[1] + 0.11],
      ["U18", "ROMH memory · 512 KB", "64 banks of 8 KB, at `$A000` or `$E000`, when `/GAME` is pulled low.", ys[4] + 0.4],
      ["U17", "ROML memory · 512 KB", "64 banks of 8 KB at `$8000`, when `/EXROM` is pulled low.", ys[5] + 0.4],
    ];
    const cx = 6.2, cwid = R - cx, chh = 1.4;
    cards.forEach((c, i) => {
      const cy = top + i * (chh + 0.2);
      card(s, cx, cy, cwid, chh, tint(C.accent6));
      block(s, c[0], cx + 0.25, cy + 0.25, 0.9, 0.5, C.accent6, { text: { fontFace: MONO, fontSize: 14 } });
      T(s, c[1], cx + 1.35, cy + 0.2, cwid - 1.6, 0.4, { fontSize: 16, bold: true, valign: "middle" });
      T(s, c[2], cx + 1.35, cy + 0.65, cwid - 1.6, 0.7, { fontSize: 14 });
      arrow(s, cx - 0.08, cy + chh / 2, bx + bw + 0.08, c[3], { color: C.accent6, width: 2 });
    });
    card(s, cx, top + 3 * (chh + 0.2) + 0.02, cwid, 0.45, { color: C.background2 });
    T(s, "The ESP32 fills all three with ordinary write cycles.", cx + 0.25, top + 3 * (chh + 0.2) + 0.02, cwid - 0.5, 0.45, { fontSize: 13, valign: "middle" });
  }

  // ---------------------------------------------------------------- 11
  {
    const s = slide("Two rules shape every application",
      "These two rules explain why each use case is built the way it is. The processor cannot be paused in the middle of a read, so the answer to any read must already be in the cartridge's RAM. And the ESP32 can only touch memory while it holds the bus.");
    const rules = [
      ["FaHourglassHalf", C.accent1, "The C64 cannot be made to wait", "When the C64 reads from the cartridge, the answer must already be sitting in the cartridge’s memory. The ESP32 hears about the access one cycle later.", "So: answers are prepared in advance."],
      ["FaLock", C.accent2, "The ESP32 changes memory only while it has the bus", "That means inside a trap, in reset, or on a bad line. Only the control lines and the bank register can change at any time.", "So: every use case is built from those three moments."],
    ];
    rules.forEach((r, i) => {
      const x = L + i * (5.9 + 0.333);
      card(s, x, 1.55, 5.9, 5.0, tint(r[1]));
      T(s, String(i + 1), x + 0.4, 1.7, 1.2, 1.5, { fontSize: 88, bold: true, color: r[1] });
      icon(s, r[0], x + 4.7, 1.95, 0.85, r[1]);
      T(s, r[2], x + 0.4, 3.25, 5.1, 0.9, { fontSize: 22, bold: true, valign: "top" });
      T(s, r[3], x + 0.4, 4.2, 5.1, 1.3, { fontSize: 15 });
      T(s, r[4], x + 0.4, 5.75, 5.1, 0.5, { fontSize: 15, bold: true, color: C.text2 });
    });
  }

  // ---------------------------------------------------------------- section 2
  section = "What you can do with it";
  pres.addSection({ title: section });
  divider(2, "What you can do with it", "Ten use cases the hardware supports, four of them in detail, and what stays out of reach", "FaGamepad");

  // ---------------------------------------------------------------- 13
  {
    const s = slide("Ten use cases",
      "These are the uses the hardware was checked against on paper. All of them need firmware that does not exist yet. The next slides show four of them in detail: ESP32 programs, cartridge images, the modem and floppy archiving.");
    const u = [
      ["FaGamepad", "ESP32 programs", "The C64 as screen, sound and keyboard. Doom is the first.", C.accent2],
      ["FaListUl", "Start menu", "Pick a program from SD card or Wi-Fi at power-on.", C.accent1],
      ["FaSdCard", "Cartridge images", "Run .crt files, up to 1 MB with bank switching.", C.accent6],
      ["FaWifi", "Wi-Fi modem", "Bulletin boards with existing terminal programs.", C.accent2],
      ["FaCloud", "Network services", "Web, files, time and computing for new programs.", C.accent2],
      ["FaLayerGroup", "Memory expansion", "REU and GeoRAM style extra memory.", C.accent6],
      ["FaHdd", "Disk-less loading", "LOAD and SAVE served from the ESP32.", C.accent1],
      ["FaSearch", "Machine monitor", "Memory view, screenshots and cheats while a program runs.", C.accent3],
      ["FaCode", "Development tool", "Push a program from another computer and run it.", C.accent3],
      ["FaSave", "Floppy archiving", "Copy real disks to image files, fetched over Wi-Fi.", C.accent1],
    ];
    const cw = 2.25, gap = (CW - 5 * cw) / 4, ch = 2.3;
    u.forEach((d, i) => {
      const x = L + (i % 5) * (cw + gap), y = 1.5 + Math.floor(i / 5) * (ch + 0.25);
      card(s, x, y, cw, ch);
      icon(s, d[0], x + 0.2, y + 0.2, 0.55, d[3]);
      T(s, String(i + 1), x + cw - 0.75, y + 0.2, 0.55, 0.55, { fontSize: 22, bold: true, color: C.accent5, align: "right", valign: "middle" });
      T(s, d[1], x + 0.2, y + 0.9, cw - 0.35, 0.35, { fontSize: 15, bold: true });
      T(s, d[2], x + 0.2, y + 1.27, cw - 0.35, ch - 1.3, { fontSize: 12 });
    });
    T(s, "The hardware supports all ten. None of them works until its firmware is written.", L, 6.52, CW, 0.3, { fontSize: 13, color: C.accent5 });
  }

  // ---------------------------------------------------------------- 14
  {
    const s = slide("ESP32 programs: the C64 as a terminal",
      "Doom is the first application and the reason the project started. The game runs entirely on the ESP32. Each picture is converted to C64 multicolour graphics and written straight into the C64's screen memory. Music becomes SID register values. The numbers on the right were measured with the VICE emulator standing in for the cartridge, not on hardware.");
    const bw = 2.6, gap = (CW - 4 * bw) / 3, y = 1.5, h = 1.15;
    const steps = [["The game runs on the ESP32", C.accent2], ["Each picture becomes C64 graphics: 160 × 200, 16 colours", C.accent2],
      ["10 KB are written into C64 screen memory", C.accent3], ["The video chip shows it, the SID plays the music", C.accent1]];
    steps.forEach((st, i) => {
      const x = L + i * (bw + gap);
      block(s, st[0], x, y, bw, h, st[1], { solid: false, t: 78 });
      if (i < 3) arrow(s, x + bw + 0.06, y + h / 2, x + bw + gap - 0.06, y + h / 2, { width: 2.5 });
    });
    s.addImage({ path: IMG.doom, x: L, y: 3.0, w: 5.44, h: 3.4, altText: "Four frames of Freedoom as shown by the emulated C64" });
    T(s, "Freedoom on an emulated C64; the emulator stands in for the cartridge", L, 6.45, 5.44, 0.3, { fontSize: 11, color: C.accent5 });
    const sx = 6.5, sw = R - sx;
    const st = [["25", "pictures per second"], ["10,364", "bytes written per picture"], ["27 %", "of the C64’s processor time spent halted"]];
    st.forEach((d, i) => {
      const yy = 3.0 + i * 0.95;
      card(s, sx, yy, sw, 0.8);
      T(s, d[0], sx + 0.25, yy, 2.0, 0.8, { fontSize: 28, bold: true, color: C.accent2, valign: "middle" });
      T(s, d[1], sx + 2.3, yy, sw - 2.5, 0.8, { fontSize: 14, valign: "middle" });
    });
    T(s, "Measured in the emulator, not on hardware", sx, 5.82, sw, 0.25, { fontSize: 11, color: C.accent5 });
    T(s, "Keyboard and joystick: a small C64 program reads them, and the ESP32 collects the result once per picture.", sx, 6.1, sw, 0.6, { fontSize: 13 });
  }

  // ---------------------------------------------------------------- 15
  {
    const s = slide("Start menu and cartridge images",
      "Left: how the cartridge takes control at power-on. Because the ESP32 can hold the C64 in reset and load the ROM memory in that time, the C64 wakes up believing a normal cartridge is plugged in. Right: games larger than 8 or 16 KB switch banks by writing to a register in the I/O area. Here that write is a trap, and the ESP32 does what the original cartridge's logic would have done.");
    card(s, L, 1.5, 5.9, 5.15);
    T(s, "At power-on: prepare the machine", L + 0.3, 1.65, 5.3, 0.4, { fontSize: 17, bold: true });
    const boot = [["The ESP32 holds `/RESET` low", C.accent2], ["It takes the bus and loads an image into the ROM memory", C.accent2],
      ["It pulls `/EXROM` low: “a cartridge is present”", C.accent3], ["It releases `/RESET`", C.accent2], ["The C64 finds the cartridge and starts it", C.accent1]];
    boot.forEach((b, i) => {
      const yy = 2.25 + i * 0.85;
      num(s, i + 1, L + 0.3, yy, 0.5, b[1]);
      T(s, b[0], L + 1.0, yy - 0.05, 4.6, 0.6, { fontSize: 14, valign: "middle" });
      if (i < 4) arrow(s, L + 0.55, yy + 0.53, L + 0.55, yy + 0.82, { end: "none", width: 1.5 });
    });
    const x = L + 6.233;
    card(s, x, 1.5, 5.9, 5.15);
    T(s, "While running: switch banks", x + 0.3, 1.65, 5.3, 0.4, { fontSize: 17, bold: true });
    const bank = [["The game writes a bank number to `$DE00`", C.accent1], ["Trap: the processor pauses for a few microseconds", C.accent3],
      ["The ESP32 sets the bank register the way that cartridge type would", C.accent2], ["The game continues and sees another 8 KB", C.accent1]];
    bank.forEach((b, i) => {
      const yy = 2.25 + i * 0.75;
      num(s, i + 1, x + 0.3, yy, 0.5, b[1]);
      T(s, b[0], x + 1.0, yy - 0.05, 4.6, 0.6, { fontSize: 14, valign: "middle" });
      if (i < 3) arrow(s, x + 0.55, yy + 0.53, x + 0.55, yy + 0.72, { end: "none", width: 1.5 });
    });
    T(s, "SUPPORTED TYPES", x + 0.3, 5.3, 5.3, 0.25, { fontSize: 11, bold: true, color: C.accent5, charSpacing: 1 });
    [["8K · 16K · Ultimax", 1.85], ["Ocean · Magic Desk", 1.85], ["EasyFlash", 1.2]].reduce((px, p) => {
      block(s, p[0], px, 5.65, p[1], 0.5, C.accent6, { text: { fontSize: 12 } });
      return px + p[1] + 0.2;
    }, x + 0.3);
    T(s, "The rules are software: a new type needs no new hardware.", x + 0.3, 6.25, 5.3, 0.3, { fontSize: 12, color: C.accent5 });
  }

  // ---------------------------------------------------------------- 16
  {
    const s = slide("A Wi-Fi modem for old terminal programs",
      "Terminal programs of the time can talk to a serial cartridge of the SwiftLink type: four registers at $DE00. Here those registers are bytes in the I/O RAM. Each access is also a trap, which gives the ESP32 the chance to move the data on. The hard part is a byte that arrives when the program is not looking: it has to be placed during a bad line.");
    const bw = 2.05, gap = (CW - 5 * bw) / 4, y = 1.6, h = 1.2;
    const chain = [["Terminal program on the C64", C.accent1], ["Serial-chip registers at `$DE00`, in the I/O RAM", C.accent6], ["ESP32", C.accent2], ["Wi-Fi", C.accent2], ["Bulletin board on the internet", C.accent5]];
    chain.forEach((c, i) => {
      const x = L + i * (bw + gap);
      block(s, c[0], x, y, bw, h, c[1], i === 2 || i === 3 ? { text: { fontSize: 18 } } : { text: { fontSize: 13 } });
      if (i < 4) arrow(s, x + bw + 0.06, y + h / 2, x + bw + gap - 0.06, y + h / 2, { width: 2.5, begin: "triangle" });
    });
    const cw = 3.85, g2 = (CW - 3 * cw) / 2;
    const cards = [["FaArrowUp", "Sending", "The program writes a byte to the data register. The write traps, and the ESP32 sends the byte over Wi-Fi.", C.accent1],
      ["FaArrowDown", "Receiving", "The ESP32 puts the byte and the status flags into the I/O RAM. The program reads them like from a real chip.", C.accent2],
      ["FaRandom", "Unexpected bytes", "A byte that arrives unasked is placed during a bad line and announced with an interrupt (`/NMI`).", C.accent3]];
    cards.forEach((c, i) => {
      const x = L + i * (cw + g2);
      card(s, x, 3.3, cw, 2.35);
      icon(s, c[0], x + 0.25, 3.5, 0.6, c[3]);
      T(s, c[1], x + 1.05, 3.5, cw - 1.3, 0.6, { fontSize: 17, bold: true, valign: "middle" });
      T(s, c[2], x + 0.25, 4.3, cw - 0.5, 1.3, { fontSize: 14 });
    });
    card(s, L, 5.95, CW, 0.7, tint(C.accent4));
    icon(s, "FaExclamationTriangle", L + 0.2, 6.05, 0.5, C.accent4);
    T(s, "Works with software written for a SwiftLink-type cartridge. Programs that only know a user-port modem need a different connector.", L + 0.95, 5.95, CW - 1.2, 0.7, { fontSize: 13, valign: "middle" });
  }

  // ---------------------------------------------------------------- 17
  {
    const s = slide("Archiving floppy disks over Wi-Fi",
      "The drive stays connected to the C64 exactly as always. The cartridge has no wire to the drive: the C64 is the go-between. A copy program supplied by the cartridge reads the disk block by block and hands each block over with a trap. The ESP32 builds the image file and serves it over Wi-Fi. The times are estimates: the slow figure is the drive's standard protocol, the fast one is what disk copiers of the time achieved with their own transfer routine.");
    const bw = 2.2, gap = (CW - 4 * bw) / 3, y = 1.75, h = 1.2;
    const chain = [["Disk drive\n1541 · 1571 · 1581", C.accent5], ["C64 runs a copy program from the cartridge", C.accent1], ["ESP32 builds the disk image", C.accent2], ["Your computer downloads the .d64 file", C.accent5]];
    const lab = ["serial cable, as always", "trap + memory read", "Wi-Fi"];
    chain.forEach((c, i) => {
      const x = L + i * (bw + gap);
      block(s, c[0], x, y, bw, h, c[1], { text: { fontSize: 13 } });
      if (i < 3) {
        arrow(s, x + bw + 0.08, y + h / 2, x + bw + gap - 0.08, y + h / 2, { width: 2.5 });
        T(s, lab[i], x + bw + 0.05, y + 0.02, gap - 0.1, 0.5, { fontSize: 11, align: "center", valign: "bottom", color: C.accent5 });
      }
    });
    const sw = 3.85, g2 = (CW - 3 * sw) / 2;
    [["175 KB", "one side of a 1541 disk", C.text2], ["8–10 min", "per side with the drive’s standard protocol", C.accent3], ["≈ 1 min", "with a fast transfer routine in the drive", C.accent2]]
      .forEach((d, i) => stat(s, d[0], d[1], L + i * (sw + g2), 3.3, sw, 1.4, d[2]));
    T(s, "Times are estimates, not measurements.", L, 4.76, CW, 0.25, { fontSize: 11, color: C.accent5 });
    const notes = [["FaCheck", C.accent2, "Works in reverse too: write an image back to a real disk."], ["FaCheck", C.accent2, "Read errors are recorded in the image."],
      ["FaCheck", C.accent2, "One button press can mean “archive the disk in the drive”."], ["FaTimes", C.accent4, "Sector copies only: raw copies of copy-protected disks are out of reach."]];
    notes.forEach((n, i) => {
      const x = L + (i % 2) * (CW / 2 + 0.1), yy = 5.2 + Math.floor(i / 2) * 0.75;
      icon(s, n[0], x, yy, 0.45, n[1]);
      T(s, n[2], x + 0.65, yy - 0.08, CW / 2 - 0.85, 0.6, { fontSize: 14, valign: "middle" });
    });
  }

  // ---------------------------------------------------------------- 18
  {
    const s = slide("What this board cannot do",
      "The limits fall into three groups. Some things need logic that reacts within a single bus cycle, which only programmable logic could do. Some need a connector the board does not have. And a few are simply not what the board is.");
    const cols = [
      ["FaClock", "Needs a reaction within one bus cycle", ["Freezer buttons (Action Replay, Final Cartridge III)", "A replacement KERNAL", "Saving inside EasyFlash games", "Cartridges that switch banks by address or by timing"]],
      ["FaPlug", "Lives on another connector", ["Disk drive emulation for games with fast loaders (serial port)", "User-port modems and WiC64 software (user port)", "Mixing ESP32 sound into the C64’s audio (no audio pin)"]],
      ["FaBan", "Not what the board is", ["Speeding the C64 up: the 6510 stays the processor", "Raw track copies of copy-protected disks", "Reading a disk drive while the C64 is off"]],
    ];
    const cw = 3.85, gap = (CW - 3 * cw) / 2;
    cols.forEach((c, i) => {
      const x = L + i * (cw + gap);
      card(s, x, 1.5, cw, 5.1, tint(C.accent4, 90));
      icon(s, c[0], x + 0.25, 1.72, 0.65, C.accent4);
      T(s, c[1], x + 1.1, 1.72, cw - 1.35, 0.65, { fontSize: 16, bold: true, valign: "middle" });
      c[2].forEach((it, j) => {
        const yy = 2.75 + j * 0.92;
        icon(s, "FaTimes", x + 0.3, yy + 0.08, 0.34, C.accent5);
        T(s, it, x + 0.85, yy, cw - 1.1, 0.75, { fontSize: 14, valign: "top" });
      });
    });
  }

  // ---------------------------------------------------------------- section 3
  section = "The electrical design";
  pres.addSection({ title: section });
  divider(3, "The electrical design", "What the 17 chips do, how one bus cycle is produced, and how 5 V and 3.3 V live together", "FaMicrochip");

  // ---------------------------------------------------------------- 20
  {
    const s = slide("The circuit in one picture",
      "Read each row from left to right: the ESP32, the chips that do one job, and the port signals they connect to. The top two rows are the way out: address and data for a write. The third row is the way back: what the bus showed. The two logic chips decide when the latches are switched onto the bus. Amber is 5 volt logic, green the 3.3 volt read-back path, teal the memories.");
    const top = 1.5, lh = 0.69, bh = 0.52;
    block(s, "ESP32-S3", L, top, 1.75, lh * 7 - (lh - bh), C.accent2, { text: { fontSize: 16 } });
    block(s, "C64 port", R - 1.6, top, 1.6, lh * 7 - (lh - bh), C.accent1, { text: { fontSize: 16 } });
    const bx = 3.25, bw = 4.25, px = R - 1.6;
    const lanes = [
      ["Address latches · `U1 U2`", C.accent3, "r", "r", "A0–A15"],
      ["Data latch · `U3`", C.accent3, "r", "r", "D0–D7"],
      ["Capture latches · `U10 U11 U20`", C.accent2, "l", "l", "data, address, R/W as seen"],
      ["Logic chips · `U21 U22` + clock `U23 U24`", C.accent3, "b", "b", "PHI2 BA /IO1 /IO2 · /DMA R/W"],
      ["Config register `U12` + drivers `U14 Q1`", C.accent3, "r", "r", "/EXROM /GAME /IRQ /NMI /RESET"],
      ["Bank register `U13` + memories `U17–U19`", C.accent6, "r", "b", "/ROML /ROMH · address · data"],
      ["Status buffer `U9` + buttons", C.accent2, "l", "l", "/DMA /RESET"],
    ];
    lanes.forEach((ln, i) => {
      const y = top + i * lh, cy = y + bh / 2;
      block(s, ln[0], bx, y, bw, bh, ln[1], { solid: false, t: 72, text: { fontSize: 13 } });
      const a = (x1, x2, d) => {
        if (d === "l") arrow(s, x2, cy, x1, cy, { width: 2 });
        else arrow(s, x1, cy, x2, cy, { width: 2, begin: d === "b" ? "triangle" : undefined });
      };
      a(L + 1.75 + 0.08, bx - 0.08, ln[2]);
      a(bx + bw + 0.08, px - 0.08, ln[3]);
      T(s, ln[4], bx + bw + 0.1, y - 0.07, px - bx - bw - 0.2, 0.26, { fontSize: 10, fontFace: MONO, bold: true, align: "center" });
    });
    T(s, "byte bus + strobes", L + 1.75, top + 7 * lh - 0.08, bx - L - 1.75, 0.5, { fontSize: 10, color: C.accent5, align: "center" });
    const lg = [["5 V logic", C.accent3], ["3.3 V read-back path", C.accent2], ["Memory", C.accent6]];
    lg.forEach((g, i) => {
      const x = bx + i * 2.3;
      s.addShape(S.roundRect, { x, y: 6.42, w: 0.3, h: 0.22, rectRadius: 0.04, fill: tint(g[1], 55) });
      T(s, g[0], x + 0.4, 6.38, 1.9, 0.3, { fontSize: 12, valign: "middle" });
    });
  }

  // ---------------------------------------------------------------- 21
  {
    const s = slide("17 chips, six jobs",
      "The timing logic sits in two ATF22V10C programmable logic chips in sockets; everything else is standard 74-series and static RAM. AHCT types run on 5 volts and accept the ESP32's 3.3 volt signals. The four LVC chips run on 3.3 volts and tolerate 5 volts on their inputs.");
    const jobs = [
      ["FaPen", C.accent3, "Hold what goes onto the bus", "U1 U2 U3 · 74AHCT574", "8-bit registers for address and data. Their outputs are switched on only during a cycle."],
      ["FaClock", C.accent3, "Do the timing", "U21 U22 · ATF22V10C   U23 U24", "Two programmable logic chips in sockets: grant the bus, one cycle per request, write strobes. Reprogrammable."],
      ["FaSlidersH", C.accent3, "Pull the C64’s control lines", "U14 Q1 · 74HCT126, BSS138", "They only ever pull low, like the C64’s own chips: `/EXROM`, `/GAME`, `/IRQ`, `/NMI`, `/RESET`."],
      ["FaEye", C.accent2, "Report back to the ESP32", "U9 U10 U11 U20 · 74LVC244A, 573A", "Status and buttons, the data byte seen, and the address seen, at 3.3 V."],
      ["FaCogs", C.accent3, "Remember the settings", "U12 U13 · 74AHCT273, 74AHCT574", "Configuration (clears itself at power-on) and the ROM bank and I/O page."],
      ["FaMemory", C.accent6, "Be the cartridge’s memory", "U17 U18 U19 · AS6C4008, AS6C62256", "Two 512 KB static RAMs as ROM, one smaller RAM in the I/O area."],
    ];
    const cw = 3.85, gap = (CW - 3 * cw) / 2, ch = 2.45;
    jobs.forEach((j, i) => {
      const x = L + (i % 3) * (cw + gap), y = 1.5 + Math.floor(i / 3) * (ch + 0.25);
      card(s, x, y, cw, ch);
      icon(s, j[0], x + 0.2, y + 0.2, 0.6, j[1]);
      T(s, j[2], x + 0.95, y + 0.2, cw - 1.1, 0.6, { fontSize: 16, bold: true, valign: "middle" });
      T(s, j[3], x + 0.2, y + 0.95, cw - 0.4, 0.26, { fontSize: 11, fontFace: MONO, bold: true, color: C.text2 });
      T(s, j[4], x + 0.2, y + 1.28, cw - 0.4, ch - 1.35, { fontSize: 13 });
    });
  }

  // ---------------------------------------------------------------- 22
  {
    const s = slide("One write cycle on the bus",
      "Three bus cycles while the cartridge holds the bus. The ESP32 strobes a byte while the clock is low; the logic takes the request at the next rising edge and makes that cycle a write: address latches on, then data and the write line. If the strobe comes later, the next cycle is used. In cycles without a request, only the address latches drive, which is a harmless read. The delays are calculated from datasheets and have not been measured.");
    const lx = L, wx = 3.1, ww = 5.6, amp = 0.42, total = 3;
    const rows = [
      ["ESP32 strobes a byte", [[0, 0], [0.3, 1], [0.45, 0]], C.accent2],
      ["C64 clock (PHI2)", [[0, 0], [0.5, 1], [1, 0], [1.5, 1], [2, 0], [2.5, 1]], C.accent1],
      ["Address on the bus", [[0, 0], [0.53, 1], [1.03, 0], [1.53, 1], [2.03, 0], [2.53, 1]], C.accent3],
      ["Write: data on the bus", [[0, 0], [0.56, 1], [1.04, 0]], C.accent3],
    ];
    const top = 2.05, rh = 0.95;
    ["cycle 1: the write", "cycle 2", "cycle 3"].forEach((t, i) => {
      if (i === 0) s.addShape(S.rect, { x: wx, y: 1.55, w: ww / 3, h: rows.length * rh + 0.35, fill: tint(C.accent3, 88) });
      T(s, t, wx + i * ww / 3, 1.6, ww / 3, 0.28, { fontSize: 12, bold: i === 0, align: "center", color: i === 0 ? C.text1 : C.accent5 });
    });
    rows.forEach((r, i) => {
      const y = top + i * rh;
      T(s, r[0], lx, y, wx - lx - 0.2, amp, { fontSize: 13, valign: "middle", align: "right" });
      wave(s, wx, y, ww, amp, total, r[1], r[2]);
    });
    card(s, lx, 5.85, wx + ww - lx, 0.8);
    T(s, "Address is on the bus within about 40 ns of the clock rising, data within 70 ns. The memories are written in a window that closes with the clock. Calculated, not measured.", lx + 0.25, 5.85, wx + ww - lx - 0.5, 0.8, { fontSize: 13, valign: "middle" });
    const tx = 9.2, tw = R - tx;
    const take = [["FaRandom", C.accent2, "The ESP32 says what, the logic says when", "A strobe may come at any moment. The write happens in the next cycle the cartridge owns."],
      ["FaClock", C.accent1, "Only half of each cycle", "The cartridge drives the bus while the clock is high. The other half belongs to the video chip."],
      ["FaEye", C.accent3, "No byte waiting? A harmless read", "Between bytes the latches simply keep pointing at the last address."]];
    take.forEach((t, i) => {
      const y = 1.55 + i * 1.72;
      icon(s, t[0], tx, y, 0.55, t[1]);
      T(s, t[2], tx + 0.7, y, tw - 0.7, 0.55, { fontSize: 14, bold: true, valign: "middle" });
      T(s, t[3], tx + 0.7, y + 0.62, tw - 0.7, 0.95, { fontSize: 13 });
    });
  }

  // ---------------------------------------------------------------- 23
  {
    const s = slide("5 V logic meets a 3.3 V processor",
      "The two directions are handled by two chip families. Towards the C64: AHCT-type chips and the logic chips run on 5 volts and treat anything above 2 volts as high, so the ESP32 can drive them directly. Towards the ESP32: LVC-type chips run on 3.3 volts and accept 5 volt inputs. Power comes from the C64 through a diode, so a USB cable can stay connected without feeding the C64.");
    block(s, "ESP32-S3\n3.3 V", L, 1.55, 2.1, 2.75, C.accent2, { text: { fontSize: 16 } });
    block(s, "C64 bus\n5 V", R - 2.1, 1.55, 2.1, 2.75, C.accent1, { text: { fontSize: 16 } });
    const mx = 3.75, mw = R - 2.1 - 1.05 - mx;
    block(s, [{ text: "74AHCT chips and the two logic chips", options: { bold: true, breakLine: true } }, { text: "5 V supply, understand 3.3 V signals" }], mx, 1.55, mw, 1.2, C.accent3, { solid: false, t: 72, text: { fontSize: 14 } });
    block(s, [{ text: "74LVC chips + 220 Ω resistors", options: { bold: true, breakLine: true } }, { text: "3.3 V supply, tolerate 5 V on their inputs" }], mx, 3.1, mw, 1.2, C.accent2, { solid: false, t: 72, text: { fontSize: 14 } });
    arrow(s, L + 2.18, 2.15, mx - 0.08, 2.15, { width: 2.5 });
    arrow(s, mx + mw + 0.08, 2.15, R - 2.18, 2.15, { width: 2.5 });
    arrow(s, mx - 0.08, 3.7, L + 2.18, 3.7, { width: 2.5 });
    arrow(s, R - 2.18, 3.7, mx + mw + 0.08, 3.7, { width: 2.5 });
    const cw = 3.85, gap = (CW - 3 * cw) / 2;
    const cards = [["FaPlug", C.accent1, "Power from the C64", "+5 V passes a diode (D1) to the dev board. USB can stay plugged in and never feeds the C64."],
      ["FaBatteryHalf", C.accent2, "3.3 V from the dev board", "Its regulator supplies the four 74LVC chips and the button pull-ups."],
      ["FaVolumeMute", C.accent3, "Quiet at power-on", "Resistors hold every strobe inactive while the ESP32 boots. The configuration register clears itself."]];
    cards.forEach((c, i) => {
      const x = L + i * (cw + gap);
      card(s, x, 4.65, cw, 2.0);
      icon(s, c[0], x + 0.2, 4.82, 0.55, c[1]);
      T(s, c[2], x + 0.9, 4.82, cw - 1.1, 0.55, { fontSize: 15, bold: true, valign: "middle" });
      T(s, c[3], x + 0.2, 5.5, cw - 0.4, 1.1, { fontSize: 13 });
    });
  }

  // ---------------------------------------------------------------- 24
  {
    const s = slide("27 ESP32 pins, one shared byte bus",
      "The dev board has no pins left over. The trick that makes 27 pins enough is one shared 8-bit bus: the same eight pins load five registers, selected by five strobe pins, and read back three sources, selected by three enable pins. The buttons arrived last and ride along on that bus.");
    const col = THEME.colors;
    s.addChart(pres.charts.BAR, [{ name: "Pins", labels: ["Byte bus (shared)", "Register strobes", "Requests and reset", "SD card (optional)", "Read-back selects", "Status inputs"], values: [8, 5, 4, 4, 3, 3] }], {
      x: L, y: 1.5, w: 6.7, h: 5.1, barDir: "bar", chartColors: [col.accent2], barGapWidthPct: 45,
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelColor: col.dk1, dataLabelFontFace: "+mn-lt",
      catAxisLabelFontSize: 13, catAxisLabelColor: col.dk1, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
      valAxisHidden: true, valAxisMaxVal: 9, valGridLine: { style: "none" }, catGridLine: { style: "none" },
      showLegend: false, showTitle: true, title: "ESP32 pins by job", titleFontSize: 13, titleColor: col.accent5, titleFontFace: "+mn-lt",
    });
    const tx = 7.8, tw = R - tx;
    const take = [["FaPen", C.accent2, "Eight pins, five registers", "The byte goes onto the shared bus; a strobe pin says which register takes it: address low, address high, data, bank or configuration."],
      ["FaEye", C.accent2, "The same eight pins read back", "Three select pins put the captured data, the captured address, or status and buttons on the bus."],
      ["FaDotCircle", C.accent3, "Buttons ride along", "No pin was left for them, so they share the read-back path."]];
    take.forEach((t, i) => {
      const y = 1.55 + i * 1.72;
      icon(s, t[0], tx, y, 0.55, t[1]);
      T(s, t[2], tx + 0.7, y, tw - 0.7, 0.55, { fontSize: 15, bold: true, valign: "middle" });
      T(s, t[3], tx + 0.7, y + 0.62, tw - 0.7, 1.0, { fontSize: 13 });
    });
  }

  // ---------------------------------------------------------------- 25
  {
    const s = slide("Both sides of a four-layer board",
      "The four copper layers. The second layer is an almost solid ground plane, which gives every signal a short return path. Putting chips on both sides kept the board as narrow as an original cartridge, at the price of a dense layout. Routing was done by an autorouter; the ground connections and a 1 mm wide 5 V backbone along the left edge and the far end were laid by script before it started.");
    s.addImage({ path: IMG.copper, x: L, y: 1.56, w: 7.83, h: 3.17, altText: "The four copper layers of the board" });
    ["Top: signals", "Inner 1: ground plane", "Inner 2: signals", "Bottom: signals"].forEach((t, i) =>
      T(s, t, L + i * 7.83 / 4, 4.85, 7.83 / 4, 0.3, { fontSize: 12, color: C.accent5, align: "center" }));
    const sw = (7.83 - 3 * 0.2) / 4;
    [["0.15 mm", "tracks"], ["0.3 mm", "via holes"], ["≈ 290", "signal vias"], ["1.6 mm", "thick, gold fingers"]].forEach((d, i) => {
      const x = L + i * (sw + 0.2);
      card(s, x, 5.4, sw, 1.25);
      T(s, d[0], x + 0.15, 5.48, sw - 0.3, 0.6, { fontSize: 22, bold: true, color: C.text2, valign: "middle" });
      T(s, d[1], x + 0.15, 6.1, sw - 0.3, 0.4, { fontSize: 12, color: C.accent5 });
    });
    const tx = 8.85, tw = R - tx;
    card(s, tx, 1.5, tw, 2.45, tint(C.accent3));
    T(s, "Top side", tx + 0.25, 1.62, tw - 0.5, 0.4, { fontSize: 16, bold: true });
    bullets(s, ["Data latch, registers, status and data capture", "The two logic chips in sockets, the buttons", "Sockets for the ESP32 dev board"], tx + 0.25, 2.1, tw - 0.5, 1.8, { fontSize: 13 });
    card(s, tx, 4.2, tw, 2.45, tint(C.accent6));
    T(s, "Bottom side", tx + 0.25, 4.32, tw - 0.5, 0.4, { fontSize: 16, bold: true });
    bullets(s, ["Address latches and address capture", "The three memory chips", "Small parts between the socket pins"], tx + 0.25, 4.8, tw - 0.5, 1.8, { fontSize: 13 });
  }

  // ---------------------------------------------------------------- section 4
  section = "The case";
  pres.addSection({ title: section });
  divider(4, "The case", "A two-part shell in smoked transparent resin, with the lines of a 1980s cartridge, that sits level behind a breadbin C64", "FaCube");

  {
    const s = slide("A cartridge shell in smoked resin",
      "The case is two shells for resin printing, in a dark, smoked transparent resin, so the board and the ESP32 stay visible. Its look follows cartridges of the 1980s: bevelled edges instead of rounded ones, grip ribs over the far end, a sunk label field with the name and four stripes, and three square keys. Be clear that this is a rendering of the design files: nothing has been printed. The paint in the engraving and the glass-like polish are finishing steps after printing.");
    const w = photo(s, "hero", L, 1.5, 5.15, "Rendering of the case with the board in it: a dark transparent shell with a label field, three keys and the board's gold fingers sticking out");
    const tx = L + w + 0.4, tw = R - tx;
    const rows = [
      ["FaEye", C.text2, "Smoked transparent resin", "Dark grey-brown and see-through: the board and the ESP32 stay visible."],
      ["FaGripLines", C.accent1, "Lines of a 1980s cartridge", "Bevelled edges, five grip ribs over the far end and down both sides, one groove all round."],
      ["FaTag", C.accent3, "A label field in the lid", "The name in slanted Futura and four stripes that thin out, engraved 0.4 mm deep."],
      ["FaDotCircle", C.accent2, "Three square keys", "Loose caps on the board’s push buttons, numbered 1 to 3. The lid keeps them in."],
    ];
    rows.forEach((r, i) => {
      const y = 1.5 + i * 1.08;
      icon(s, r[0], tx, y + 0.05, 0.6, r[1]);
      T(s, r[2], tx + 0.85, y, tw - 0.85, 0.35, { fontSize: 16, bold: true, valign: "middle" });
      T(s, r[3], tx + 0.85, y + 0.37, tw - 0.85, 0.6, { fontSize: 13, color: C.accent5 });
    });
    card(s, tx, 5.85, tw, 0.8, tint(C.accent4, 88));
    T(s, "A rendering of the design files: nothing has been printed. The paint in the engraving and the polish are finishing steps.", tx + 0.2, 5.85, tw - 0.4, 0.8, { fontSize: 12, valign: "middle" });
  }

  {
    const s = slide("Built around the board, the ESP32 and the C64",
      "Seen from the side, the case has two heights. The low neck on the left goes into the cartridge opening of the C64, so the tall part, which holds the ESP32 board on its sockets, ends just behind the C64's rear wall. Four feet with stick-on rubber feet carry the case at the height of the expansion port, so the board does not hang on the connector. Four M3 screws go from the top through the board's own mounting holes into nuts in the feet; the rubber feet cover the nuts. At the far end, one opening takes both USB-C plugs. The 18 mm and the distance to the rear wall are assumptions about a breadbin C64 and must be measured before printing.");
    const gap = 0.25, h = (CW - gap) / (PHOTOS.side.ratio + PHOTOS.rear.ratio);
    const w1 = photo(s, "side", L, 1.5, h, "The case from the side: a low neck on the left with the board sticking out, a taller part on the right, standing on feet");
    const x2 = L + w1 + gap;
    const w2 = photo(s, "rear", x2, 1.5, h, "The case from the far end, with one long opening for the USB-C plugs");
    T(s, "From the side: the low neck goes into the C64, the tall part ends just behind its rear wall", L, 1.5 + h + 0.06, w1, 0.3, { fontSize: 12, color: C.accent5, align: "center" });
    T(s, "Far end: one opening for both USB-C plugs", x2, 1.5 + h + 0.06, w2, 0.3, { fontSize: 12, color: C.accent5, align: "center" });
    const cards = [
      ["64 × 83 × 28 mm", "outside, without the neck; 2.2 mm walls", C.text2],
      ["12.7 mm neck", "low enough for the cartridge opening of the C64", C.accent1],
      ["18 mm", "from desk to board, on four feet with 5 mm rubber feet", C.accent3],
      ["4 × M3 × 30", "screws through the board’s own holes into nuts in the feet", C.accent2],
    ];
    const cy = 1.5 + h + 0.5, ch = 6.65 - cy, cw = (CW - 3 * 0.2) / 4;
    cards.forEach((d, i) => {
      const x = L + i * (cw + 0.2);
      card(s, x, cy, cw, ch);
      T(s, d[0], x + 0.2, cy + 0.1, cw - 0.4, 0.55, { fontSize: 22, bold: true, color: d[2], valign: "middle" });
      T(s, d[1], x + 0.2, cy + 0.68, cw - 0.4, ch - 0.76, { fontSize: 12, color: C.accent5 });
    });
  }

  {
    const s = slide("Checked in CAD, not yet printed",
      "The case is drawn in SolidCraft from a script that holds every dimension. The fit check puts both shells, the three keys, KiCad's 3D model of the board, a block model of the ESP32 board and two USB-C plugs together and finds no overlap. What it cannot check is what it does not know: the real C64 and the real ESP32 board. Those numbers are assumptions at the top of the script. Measure them, change them, and build the parts again before printing.");
    const iw = 5.15 * PHOTOS.detail.ratio, cwid = CW - iw - 0.35;
    photo(s, "detail", R - iw, 1.5, 5.15, "Close view of the label field and the three numbered keys");
    const cols = [
      ["Checked in CAD", C.accent2, "FaCheck", 1.5, 2.2, [
        "No overlap between the case, the board’s 3D model, a block model of the ESP32 board and two USB-C plugs",
        "Each key sits 0.1 mm under its guide and cannot fall out once the case is closed",
        "Three parts to print, as STEP and STL: upper shell, lower shell, and the key three times"]],
      ["Still open", C.accent4, "FaQuestion", 3.95, 2.7, [
        "Never printed: the 2 mm letters, the 0.4 mm engraving and the thin screw tubes are untested in resin",
        "The C64 is assumed: 19 mm to its rear wall, 18 mm from desk to board. Measure before printing",
        "Height of the ESP32 board and the place of its USB sockets come from the seller’s drawing",
        "The BOOT and RST buttons of the ESP32 board cannot be reached with the case closed"]],
    ];
    for (const c of cols) {
      card(s, L, c[3], cwid, c[4], tint(c[1], 90));
      T(s, c[0], L + 0.3, c[3] + 0.1, cwid - 0.6, 0.4, { fontSize: 18, bold: true, valign: "middle" });
      c[5].forEach((it, j) => {
        const y = c[3] + 0.58 + j * 0.52;
        icon(s, c[2], L + 0.3, y + 0.03, 0.36, c[1]);
        T(s, it, L + 0.85, y, cwid - 1.1, 0.46, { fontSize: 12.5, valign: "middle" });
      });
    }
  }

  // ---------------------------------------------------------------- status
  section = "Where it stands";
  pres.addSection({ title: section });
  {
    const s = slide("Checked in simulation, not yet on a C64",
      "Be clear about the status when presenting. Revision C looked finished and passed its rule check, but a verification round found five logic defects in it. Revision D fixes them and passes every check that can be done without hardware. Two independent reviews of revision D then found more: on the board a few layout points, in the logic one read fault and several smaller ones. Those are fixed and simulated as well. What remains can only be answered by building it.");
    const cols = [
      ["Checked", C.accent2, "FaCheck", ["Every pin against datasheet tables: no mismatch", "A cycle-exact C64 with the real driver: 12 bus tests and 6 use-case proofs pass", "Chip timing at minimum, maximum and random delays: no violation. Real ESP32-S3: 450 ns per byte, inside one C64 cycle", "Routed board: 0 rule violations. Logic chip files match the equations fuse by fuse", "Two independent reviews: their findings are fixed and simulated"]],
      ["Not yet", C.accent4, "FaQuestion", ["No board has been built", "The logic chip files have not been burnt into a chip", "The applications around the proven steps", "Real signals on a real C64", "The case has not been printed, and its fit to the C64 rests on assumed sizes"]],
    ];
    cols.forEach((c, i) => {
      const x = L + i * (5.9 + 0.333);
      card(s, x, 1.5, 5.9, 5.15, tint(c[1], 90));
      T(s, c[0], x + 0.35, 1.65, 5.2, 0.45, { fontSize: 20, bold: true });
      c[3].forEach((it, j) => {
        const step = i === 0 ? 0.9 : 0.83;
        const y = 2.35 + j * step;
        icon(s, c[2], x + 0.35, y + 0.05, 0.42, c[1]);
        T(s, it, x + 1.0, y, 4.6, 0.75, { fontSize: 14, valign: "top" });
      });
    });
  }
  {
    const s = slide("From design to a working cartridge",
      "The order of work from here. The board files are ready to upload. Bring-up should go in small steps with a logic analyser on the debug header, starting with the simplest thing: taking and releasing the bus while the C64 is held in reset.", "CONTENT_DARK");
    const steps = [["Order", "Upload the Gerber files: four layers, 1.6 mm thick, gold fingers."], ["Solder", "Bottom side first, then top, then sockets. Program the two logic chips."],
      ["Bring up", "With a logic analyser: grant in reset, one write, a read-back, a trap."], ["Firmware", "The bus driver for the ESP32, then a boot menu on the C64."], ["Applications", "Doom, the disk archiver, the modem, cartridge images."]];
    const sw = CW / 5;
    s.addShape(S.line, { x: L + sw / 2, y: 3.1, w: 4 * sw, h: 0, line: { color: C.accent1, width: 3 } });
    steps.forEach((st, i) => {
      const cx = L + i * sw + sw / 2;
      num(s, i + 1, cx - 0.45, 2.65, 0.9, i < 2 ? C.accent3 : i < 4 ? C.accent2 : C.accent1);
      T(s, st[0], cx - sw / 2 + 0.15, 3.9, sw - 0.3, 0.45, { fontSize: 20, bold: true, color: C.background1, align: "center" });
      T(s, st[1], cx - sw / 2 + 0.2, 4.45, sw - 0.4, 1.4, { fontSize: 14, color: C.background1, align: "center" });
    });
    T(s, "Board files, parts list and build guide are in the project’s hardware folder; the case is in the case folder.", L, 6.2, CW, 0.35, { fontSize: 14, color: C.background1, align: "center" });
  }

  await pres.writeFile({ fileName: OUT });
  if (process.env.PPTX_SKILL) {
    const { applyTheme } = require(path.join(process.env.PPTX_SKILL, "scripts/apply_theme.js"));
    await applyTheme(OUT, THEME);
  } else {
    console.log("PPTX_SKILL not set: theme colours not applied");
  }
  console.log("wrote", OUT);
}

build().catch((e) => { console.error(e); process.exit(1); });
