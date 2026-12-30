"use strict";
/* Pixel-art replay of one day. The scene is painted at 256 x 144 and scaled up.
   Words are ordinary page elements placed on top, so they stay readable. */

const W = 256, H = 144, FLOOR = 112;
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

const px = (color, x, y, w = 1, h = 1) => {
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x), Math.round(y), w, h);
};
// Repeatable noise, so textures do not shimmer between frames.
const noise = (a, b = 0) => {
  const n = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
  return n - Math.floor(n);
};

/* ---- light and sky ---- */

const SKY = {
  dawn: ["#5c5a8a", "#c9788a", "#f3b27c"], morning: ["#6fb1d6", "#9fd0e0", "#d8ead8"],
  afternoon: ["#4f9fce", "#8cc6dc", "#e6e2b8"], evening: ["#3f3c74", "#a8506a", "#ee9250"],
  night: ["#10132c", "#1a2046", "#2a3160"],
};
const TINT = { dawn: "#e3c3c6", morning: "#fff6e6", afternoon: "#fffdf4", evening: "#e2a68c", night: "#7478ac" };
const isDark = time => time === "night" || time === "evening" || time === "dawn";

function sky(x, y, w, h, scene, t) {
  const bands = SKY[scene.time] || SKY.morning, dull = scene.weather !== "clear";
  for (let i = 0; i < h; i++) {
    const p = (i / h) * (bands.length - 1), k = Math.floor(p);
    // Checkerboard dithering between bands keeps the blend looking hand-placed.
    for (let j = 0; j < w; j += 2) {
      const edge = p - k > (((i + j / 2) % 2) ? 0.62 : 0.38);
      px(bands[Math.min(k + (edge ? 1 : 0), bands.length - 1)], x + j, y + i, 2, 1);
    }
  }
  if (scene.time === "night" && !dull)
    for (let i = 0; i < 14; i++)
      if (noise(i, Math.floor(t * 1.5)) > 0.15) px("#f4ecc8", x + noise(i, 1) * w, y + noise(i, 2) * h);
  if (dull) { ctx.globalAlpha = 0.5; px(scene.time === "night" ? "#23263e" : "#a9b0ba", x, y, w, h); ctx.globalAlpha = 1; }
  ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
  if (scene.weather === "rain") for (let i = 0; i < w / 2; i++) {
    const fall = (noise(i) * h + t * (70 + noise(i, 3) * 40)) % h;
    px("#c8dcea", x + (i * 2 + fall * 0.2) % w, y + fall, 1, 3);
  }
  if (scene.weather === "snow") for (let i = 0; i < w / 3; i++) {
    const fall = (noise(i) * h + t * 9) % h;
    px("#ffffff", x + (i * 3 + Math.sin(t + i) * 2 + w) % w, y + fall);
  }
  ctx.restore();
}

function light(scene, lamps, t) {
  ctx.globalCompositeOperation = "multiply";
  px(TINT[scene.time] || "#ffffff", 0, 0, W, H);
  ctx.globalCompositeOperation = "source-over";
  if (isDark(scene.time)) lamps.forEach(([x, y]) => glow(x, y, 1, t));
}

function glow(x, y, strength, t) {
  ctx.globalCompositeOperation = "soft-light";
  const flicker = still ? 0 : Math.round(Math.sin(t * 9) + Math.sin(t * 5.3));
  // Many faint rings, so the light fades across the room without hard edges.
  ctx.fillStyle = "#ffcf70";
  for (let r = 132; r > 6; r -= 7) { ctx.globalAlpha = 0.085 * strength; disc(x, y, r + flicker); }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over";
}

function disc(cx, cy, r) {
  for (let y = -r; y <= r; y += 1) {
    const half = Math.round(Math.sqrt(Math.max(0, r * r - y * y)));
    ctx.fillRect(Math.round(cx) - half, Math.round(cy) + y, half * 2, 1);
  }
}

/* ---- the character ---- */

const SKIN = "#8a5636", SHADE = "#6d4029", HAIR = "#17131c", CLOTH = "#f1ead9", FOLD = "#cfc4ae";
const SUIT = "#4c4a55", SUIT_DARK = "#36343f", EYE = "#120d10";

function head(x, y, abroad, blink) {
  // A full, round face. In Madras: shaved brow, long hair tied in a knot, forehead mark.
  px(SKIN, x + 1, y + 2, 11, 10); px(SKIN, x + 2, y + 1, 9, 12); px(SHADE, x + 1, y + 9, 1, 3); px(SHADE, x + 3, y + 12, 7, 1);
  if (abroad) {
    px(HAIR, x + 1, y, 11, 3); px(HAIR, x, y + 1, 3, 6); px(HAIR, x + 8, y + 3, 3, 1);
  } else {
    px(HAIR, x + 2, y, 8, 2); px(HAIR, x, y + 1, 4, 7); px(HAIR, x - 3, y + 4, 4, 4); px(HAIR, x - 2, y + 3, 2, 6);
    px("#fff7e8", x + 7, y + 2, 1, 4); px("#fff7e8", x + 10, y + 2, 1, 4); px("#fff7e8", x + 8, y + 5, 2, 1); px("#c8402c", x + 8, y + 2, 2, 3);
  }
  px(SHADE, x + 3, y + 7, 1, 2);
  if (blink) { px(SHADE, x + 6, y + 7, 2, 1); px(SHADE, x + 10, y + 7, 2, 1); }
  else { px("#f7efe2", x + 6, y + 6, 2, 2); px("#f7efe2", x + 10, y + 6, 2, 2); px(EYE, x + 7, y + 6, 1, 2); px(EYE, x + 11, y + 6, 1, 2); }
  px(SHADE, x + 9, y + 8, 1, 2); px("#5a2f22", x + 7, y + 11, 4, 1);
}

function standing(x, y, step, abroad, pose, t, blink) {
  // x is the middle of the figure and y is the ground.
  const bob = step % 2, stride = [0, 3, 0, -3][step % 4], top = y - 45 + bob;
  px("#00000040", x - 9, y - 1, 18, 2);
  if (abroad) {
    px(SUIT_DARK, x - 5 - stride, y - 17, 5, 15); px(SUIT, x + stride, y - 17, 5, 15);
    px("#1c1a20", x - 5 - stride, y - 2, 7, 2); px("#1c1a20", x + stride, y - 2, 7, 2);
    px(SUIT, x - 7, top + 13, 14, 17); px(SUIT_DARK, x - 7, top + 13, 3, 17); px(CLOTH, x + 1, top + 13, 4, 6); px("#7c2f2a", x + 3, top + 14, 1, 7);
  } else {
    px(SKIN, x - 4 - stride, y - 6, 3, 5); px(SKIN, x + 1 + stride, y - 6, 3, 5);
    px(SHADE, x - 4 - stride, y - 2, 5, 2); px(SKIN, x + 1 + stride, y - 2, 5, 2);
    px(CLOTH, x - 7, y - 19, 14, 13); px(CLOTH, x - 6 - Math.max(0, stride), y - 12, 7, 7); px(CLOTH, x + Math.min(0, stride), y - 12, 7 + Math.max(0, stride), 7);
    px(FOLD, x - 3, y - 18, 1, 12); px(FOLD, x + 2, y - 17, 1, 10); px("#a8402f", x - 7, y - 7, 14, 1);
    px(CLOTH, x - 7, top + 13, 14, 16); px(FOLD, x - 7, top + 13, 3, 16); px(FOLD, x + 2, top + 15, 1, 12);
  }
  const sleeve = abroad ? SUIT_DARK : FOLD;
  if (pose === "pray") {
    px(sleeve, x - 3, top + 17, 9, 4); px(SKIN, x + 5, top + 12, 3, 7); px(SHADE, x + 5, top + 15, 1, 4);
  } else if (pose === "talk") {
    const lift = Math.round(Math.sin(t * 4)) * 2;
    px(sleeve, x - 5, top + 15, 4, 12); px(SKIN, x - 5, top + 27, 3, 3);
    px(sleeve, x + 4, top + 16, 6, 4); px(SKIN, x + 9, top + 13 - lift, 3, 4 + lift);
  } else {
    px(sleeve, x - 2 - stride, top + 15, 4, 12); px(SKIN, x - 2 - stride, top + 27, 3, 3);
  }
  head(x - 6, top, abroad, blink);
}

function sitting(x, y, abroad, pose, t, blink) {
  const top = y - 33, cloth = abroad ? SUIT : CLOTH, fold = abroad ? SUIT_DARK : FOLD;
  px("#00000040", x - 15, y - 1, 32, 2);
  px(cloth, x - 13, y - 9, 28, 8); px(cloth, x - 9, y - 11, 20, 3); px(fold, x - 9, y - 5, 20, 1); px(fold, x - 1, y - 10, 1, 5);
  px(SKIN, x - 13, y - 3, 6, 2); px(SKIN, x + 9, y - 3, 6, 2);
  px(cloth, x - 7, top + 13, 14, 12); px(fold, x - 7, top + 13, 3, 12);
  if (pose === "eat") {
    const up = Math.floor(t * 1.3) % 2;
    px("#6b8f3d", x + 14, y - 3, 20, 2); px("#83a94c", x + 16, y - 4, 16, 1); px("#f4efe0", x + 20, y - 6, 7, 2); px("#c98a2c", x + 27, y - 5, 3, 1);
    px(fold, x + 1, top + 16, 6, 4); if (up) px(SKIN, x + 6, top + 11, 3, 7); else px(SKIN, x + 7, top + 18, 9, 3);
  } else {
    // The slate rests on his knee, and the chalk hand moves along it.
    const at = still ? 5 : Math.floor(t * 5) % 11, row = still ? 1 : Math.floor(t * 5 / 11) % 3;
    px("#6a452b", x + 5, y - 24, 18, 15); px("#262d36", x + 6, y - 23, 16, 13);
    for (let r = 0; r <= row; r++) for (let i = 0; i < (r === row ? at : 11); i++)
      if (noise(i, r) > 0.3) px("#dfe3dc", x + 8 + i, y - 21 + r * 4 - (noise(i, r + 5) > 0.6 ? 1 : 0), 1, noise(i, r + 9) > 0.5 ? 2 : 1);
    px(fold, x, top + 17, 7, 4); px(SKIN, x + 6 + at / 2, y - 19 + row * 4, 5, 3); px("#ffffff", x + 8 + at, y - 20 + row * 4, 1, 2);
  }
  head(x - 5, top + (pose === "slate" ? 1 : 0), abroad, blink);
}

function lying(x, y, abroad, t) {
  const breath = still ? 0 : Math.round((Math.sin(t * 1.4) + 1) / 2);
  px("#b5533c", x - 30, y - 5, 16, 5); px("#d9795a", x - 29, y - 6, 14, 2);
  // Asleep on his back: the head lies on the pillow, face up.
  px(SKIN, x - 26, y - 15, 13, 10); px(SKIN, x - 25, y - 16, 10, 12); px(HAIR, x - 28, y - 14, 4, 9); px(HAIR, x - 27, y - 16, 5, 4);
  px(SHADE, x - 20, y - 13, 1, 2); px(SHADE, x - 20, y - 9, 1, 2); px(SHADE, x - 15, y - 12, 1, 3); px(SHADE, x - 18, y - 16, 2, 1);
  const cover = abroad ? "#5b6b8c" : "#e6dcc4", edge = abroad ? "#43506d" : "#bfb293";
  px(cover, x - 13, y - 12 - breath, 24, 12 + breath); px(cover, x + 11, y - 9, 22, 9); px(cover, x + 31, y - 12, 5, 12);
  px(edge, x - 13, y - 3, 49, 1); px(edge, x + 4, y - 10 - breath, 1, 8); px(edge, x + 18, y - 8, 1, 6);
}

/* ---- places ---- */

const PLACES = {
  home_madras: { title: "At home in Madras", spot: 128, lamps: [[203, 88]], paint: homeMadras },
};
const placeFor = name => PLACES[name] || PLACES.home_madras;

function homeMadras(scene, t) {
  // Lime-washed wall over a painted base, with a red oxide floor.
  px("#d9b57c", 0, 0, W, FLOOR);
  for (let i = 0; i < 260; i++) px(noise(i, 7) > 0.5 ? "#cfa86d" : "#e2c18c", noise(i) * W, noise(i, 2) * 84, 2 + noise(i, 4) * 4, 1);
  px("#8f4a34", 0, 88, W, 24); px("#a95c40", 0, 87, W, 1); px("#743a2a", 0, 110, W, 2);
  px("#a34a35", 0, FLOOR, W, H - FLOOR);
  for (let i = 0; i < 5; i++) px("#8c3c2b", 0, FLOOR + 2 + i * i * 1.6, W, 1);
  for (let i = 0; i < 90; i++) px("#b45a42", noise(i, 11) * W, FLOOR + noise(i, 12) * 32, 3, 1);
  // Ceiling beams.
  px("#4c2f20", 0, 0, W, 7); px("#5f3c28", 0, 7, W, 2);
  for (let x = 6; x < W; x += 30) { px("#3b2318", x, 0, 8, 12); px("#5f3c28", x + 1, 0, 2, 11); }

  // Barred window.
  px("#4a2c1d", 32, 24, 50, 46); sky(36, 28, 42, 38, scene, t);
  px("#2f5a3a", 36, 56, 9, 10); px("#3d7048", 40, 52, 11, 14); px("#6a4a2c", 63, 40, 2, 26);
  for (let i = 0; i < 6; i++) { px("#2f6340", 64 - i * 2, 40 + Math.abs(i - 2), 2, 2); px("#3d7a4c", 64 + i * 2, 40 + Math.abs(i - 2), 2, 2); px("#2f6340", 64 - i, 37 + i, 1, 2); px("#3d7a4c", 64 + i, 36 + i, 1, 2); }
  for (let x = 44; x < 78; x += 9) px("#5f3c28", x, 28, 2, 38);
  px("#6f4830", 30, 68, 54, 4); px("#8a5c3c", 30, 68, 54, 1);

  // Carved wooden pillar.
  px("#4c2f20", 97, 9, 12, FLOOR - 9); px("#6f4830", 99, 9, 6, FLOOR - 9); px("#8a5c3c", 100, 9, 1, FLOOR - 9);
  px("#4c2f20", 92, 9, 22, 5); px("#6f4830", 94, 14, 18, 4); px("#8a8078", 94, FLOOR - 6, 18, 7); px("#a89c90", 94, FLOOR - 6, 18, 1);

  // Shrine niche with marigolds.
  px("#6d3322", 178, 30, 32, 32); px("#6d3322", 182, 26, 24, 4); px("#6d3322", 187, 23, 14, 3); px("#3f1d18", 181, 33, 26, 29); px("#3f1d18", 185, 29, 18, 4);
  px("#d9a441", 191, 39, 6, 4); px("#f0c862", 193, 36, 2, 3); px("#d9a441", 189, 43, 10, 12); px("#a8402f", 191, 46, 6, 8); px("#8f6a26", 187, 55, 14, 4); px("#f0c862", 192, 41, 4, 1);
  for (let i = 0; i < 9; i++) px(i % 2 ? "#f08c1e" : "#f6b42c", 182 + i * 2.7, 34 + Math.round(4 - Math.abs(i - 4) ** 2 / 4), 3, 3);
  px("#8a4a34", 176, 62, 36, 3);

  // Shelf of papers and brass.
  px("#5f3c28", 222, 58, 30, 3); px("#e8dcc0", 225, 52, 12, 2); px("#7a2f28", 225, 54, 13, 4); px("#e8dcc0", 226, 50, 10, 2); px("#354766", 224, 48, 12, 2);
  px("#c98f34", 241, 50, 8, 8); px("#e8b95a", 242, 51, 2, 5); px("#a8742a", 243, 47, 4, 3); px("#a8742a", 240, 46, 10, 1);

  // Kolam drawn in rice flour, seen at an angle.
  for (let i = -4; i <= 4; i++) for (let j = -2; j <= 2; j++) if (Math.abs(i) + Math.abs(j) * 2 <= 4) px("#ead9c4", 40 + i * 6, 129 + j * 4, 2, 1);
  for (let a = 0; a < 48; a++) { const r = a / 48 * Math.PI * 2, w = 1 + 0.18 * Math.cos(r * 4); px("#ead9c4", 40 + Math.cos(r) * 27 * w, 129 + Math.sin(r) * 10 * w); }

  // Woven mat.
  for (let y = 0; y < 14; y++) for (let x = 0; x < 92; x += 2) px((x / 2 + y) % 3 ? "#c9a95e" : "#a98842", 84 + x - y * 0.4, 122 + y, 2, 1);
  for (let x = 0; x < 92; x += 92 - 3) for (let y = 0; y < 14; y++) px("#8f2f2a", 84 + x - y * 0.4, 122 + y, 3, 1);

  // Standing brass lamp.
  const f = still ? 0 : Math.floor(t * 8) % 3;
  px("#a8742a", 194, 119, 18, 3); px("#d9a441", 197, 116, 12, 3); px("#d9a441", 201, 92, 4, 25); px("#f0c862", 202, 92, 1, 25); px("#a8742a", 199, 104, 8, 2);
  px("#d9a441", 195, 89, 16, 3); px("#f0c862", 195, 89, 16, 1);
  px("#ff9a2e", 201, 84 - (f === 1), 4, 5 + (f === 1)); px("#fff0a8", 202, 85, 2, 4); px("#ff9a2e", 202, 82 - (f === 2), 2, 3);

  // Water pot and sheets of loose paper.
  px("#8a4f2e", 226, 108, 18, 14); px("#a5633b", 228, 106, 14, 18); px("#c07a4c", 230, 109, 2, 10); px("#6d3b22", 230, 102, 10, 4); px("#8a4f2e", 228, 101, 14, 2);
  px("#efe5cd", 168, 132, 12, 5); px("#fbf4e0", 172, 129, 11, 5); px("#8b8577", 174, 131, 7, 1);
}

/* ---- the dream ---- */

function dreamLayer(amount, t) {
  ctx.globalAlpha = 0.72 * amount; px("#120f2e", 0, 0, W, H); ctx.globalAlpha = 1;
  // Chalk marks drift up from the slate.
  for (let i = 0; i < 46; i++) {
    const life = (noise(i) + t * (0.02 + noise(i, 3) * 0.03)) % 1, x = 70 + noise(i, 1) * 186 + Math.sin(t * 0.6 + i) * 5, y = H - life * H;
    ctx.globalAlpha = amount * Math.sin(life * Math.PI) * 0.8;
    digit(Math.floor(noise(i, 5) * 10), x, y, i % 4 ? "#a9b4e6" : "#f2c46b");
  }
  // Namagiri: a crowned outline within lamplight, with no face.
  const x = 48, rays = still ? 0 : t * 0.12;
  for (const [r, a, c] of [[44, 0.1, "#f2b248"], [34, 0.16, "#f6c566"], [25, 0.26, "#fbdc92"]]) {
    ctx.globalAlpha = a * amount; ctx.fillStyle = c; disc(x, 52, r + (still ? 0 : Math.round(Math.sin(t * 1.2) * 1.5)));
  }
  ctx.globalAlpha = 0.55 * amount;
  for (let i = 0; i < 24; i++) for (let r = 34; r < 48; r += 3) px("#f6c566", x + Math.cos(i * Math.PI / 12 + rays) * r, 52 + Math.sin(i * Math.PI / 12 + rays) * r);
  ctx.globalAlpha = 0.95 * amount;
  const g = "#fff3cd";
  px(g, x - 1, 19, 2, 3); px(g, x - 2, 22, 4, 4); px(g, x - 4, 26, 8, 5); px(g, x - 5, 30, 10, 2);
  px(g, x - 4, 32, 8, 9); px(g, x - 5, 34, 10, 5); px(g, x - 2, 41, 4, 3);
  px(g, x - 9, 44, 18, 4); px(g, x - 7, 48, 14, 10); px(g, x - 5, 58, 10, 4); px(g, x - 8, 62, 16, 8); px(g, x - 11, 70, 22, 9); px(g, x - 14, 79, 28, 4);
  px(g, x - 12, 46, 4, 12); px(g, x - 15, 56, 4, 4); px(g, x + 8, 46, 4, 6); px(g, x + 11, 42, 9, 4); px(g, x + 19, 37, 4, 7);
  ctx.globalAlpha = 1;
}

const ROWS = [[7, 5, 5, 5, 7], [2, 6, 2, 2, 7], [7, 1, 7, 4, 7], [7, 1, 7, 1, 7], [5, 5, 7, 1, 1], [7, 4, 7, 1, 7], [7, 4, 7, 5, 7], [7, 1, 1, 2, 2], [7, 5, 7, 5, 7], [7, 5, 7, 1, 7]];
function digit(n, x, y, color) {
  ROWS[n].forEach((bits, r) => { for (let c = 0; c < 3; c++) if (bits & (4 >> c)) px(color, x + c, y + r); });
}

/* ---- the player ---- */

const bubble = document.getElementById("bubble"), visions = document.getElementById("visions");
const caption = document.getElementById("caption");
const day = JSON.parse(document.getElementById("day").textContent);
const SCENE_SECONDS = 14, WALK_SECONDS = 3, NIGHT_SECONDS = 18;

const waiting = { place: "home_madras", time: "evening", weather: "clear", activity: "slate", speech: "" };
const script = day
  ? [...day.scenes, { place: day.abroad ? "cambridge_room" : "home_madras", time: "night", weather: "clear", activity: "sleep", speech: "", dream: true }]
  : [waiting];
const lengthOf = scene => scene.dream ? NIGHT_SECONDS : SCENE_SECONDS;

let index = 0, clock = 0, speed = 1, playing = !still, last = 0, shownKey = "";

const DOING = { walk: "walking", slate: "working on his slate", pray: "at prayer", eat: "at a meal", talk: "in conversation", sleep: "asleep" };
const label = scene => scene.dream ? "Night, and the dream"
  : `${scene.time[0].toUpperCase()}${scene.time.slice(1)}, ${DOING[scene.activity] || ""}`;

function draw(t) {
  const scene = script[index], place = placeFor(scene.place), abroad = Boolean(day && day.abroad);
  const local = still ? 8 : clock, walking = !scene.dream && local < WALK_SECONDS;
  const strolling = scene.activity === "walk", blink = !still && t % 3.7 < 0.14;
  let x = place.spot;
  if (walking) x = -14 + (place.spot + 14) * (local / WALK_SECONDS);
  else if (strolling && !still) x = place.spot + (W + 20 - place.spot) * ((local - WALK_SECONDS) / (SCENE_SECONDS - WALK_SECONDS));
  const ground = 130;

  ctx.imageSmoothingEnabled = false;
  place.paint(scene, t);
  if (scene.dream || (scene.activity === "sleep" && !walking)) lying(x, ground, abroad, t);
  else if (walking || strolling) standing(x, ground, still ? 0 : Math.floor(t * 7) % 4, abroad, "walk", t, blink);
  else if (scene.activity === "slate" || scene.activity === "eat") sitting(x, ground, abroad, scene.activity, t, blink);
  else standing(x, ground, 0, abroad, scene.activity, t, blink);
  light(scene, place.lamps, t);
  if (scene.weather === "fog") { ctx.globalAlpha = 0.16; px("#d5dbe2", 0, 0, W, H); ctx.globalAlpha = 1; }
  if (scene.dream) {
    const depth = still ? 1 : Math.min(1, Math.max(0, (local - 1.5) / 2.5));
    dreamLayer(depth, t);
    // Keep the sleeper visible beneath his dream.
    ctx.globalAlpha = 0.6 * depth; lying(x, ground, abroad, t); ctx.globalAlpha = 1;
  }
  words(scene, x, ground, local, walking);
}

function words(scene, x, ground, local, walking) {
  const speaking = !scene.dream && !walking && scene.speech && (still || local < SCENE_SECONDS - 1.5);
  bubble.hidden = !speaking;
  if (speaking) {
    bubble.textContent = scene.speech;
    const low = scene.activity === "sleep" ? 24 : ["slate", "eat"].includes(scene.activity) ? 38 : 50;
    bubble.style.left = `${Math.min(76, Math.max(24, x / W * 100))}%`;
    bubble.style.top = `${(ground - low) / H * 100}%`;
  }
  const count = scene.dream && day ? (still ? day.claims.length : Math.min(day.claims.length, Math.floor((local - 3) / 2))) : 0;
  const key = `${index}:${Math.max(0, count)}`;
  if (key === shownKey) return;
  if (!count || count < visions.childElementCount) visions.replaceChildren();
  for (let i = visions.childElementCount; i < count; i++) visions.append(vision(day.claims[i]));
  shownKey = key;
  caption.textContent = day ? `${day.date}. ${label(scene)}` : "Before the first day";
}

function vision(claim) {
  const box = document.createElement("div"), math = document.createElement("span"), verdict = document.createElement("small");
  box.className = `vision ${claim.verdict}`;
  if (claim.latex && window.katex) katex.render(claim.latex, math, { throwOnError: false });
  else math.textContent = claim.title;
  verdict.textContent = claim.verdict;
  box.append(math, verdict);
  return box;
}

function go(step) { index = (index + step + script.length) % script.length; clock = 0; draw(performance.now() / 1000); }

function frame(now) {
  const seconds = now / 1000, passed = Math.min(0.1, seconds - last);
  last = seconds;
  if (playing && !document.hidden) {
    clock += passed * speed;
    if (clock >= lengthOf(script[index])) { index = (index + 1) % script.length; clock = 0; }
    draw(seconds);
  }
  requestAnimationFrame(frame);
}

const play = document.getElementById("play"), rate = document.getElementById("speed");
play.addEventListener("click", () => { playing = !playing; play.textContent = playing ? "Pause" : "Play"; });
document.getElementById("next").addEventListener("click", () => go(1));
rate.addEventListener("click", () => { speed = speed === 4 ? 1 : speed * 2; rate.textContent = `Speed ${speed}x`; });
if (still) { play.hidden = true; rate.hidden = true; }

/* ---- the rest of the page ---- */

document.addEventListener("DOMContentLoaded", () => {
  if (window.katex) for (const box of document.querySelectorAll(".formula[data-tex]"))
    if (box.dataset.tex) katex.render(box.dataset.tex, box, { throwOnError: false, displayMode: !box.closest("table") });
  const filters = [...document.querySelectorAll("[data-filter]")];
  for (const button of filters) button.addEventListener("click", () => {
    filters.forEach(b => b.setAttribute("aria-pressed", String(b === button)));
    for (const row of document.querySelectorAll("tr[data-verdict]"))
      row.hidden = Boolean(button.dataset.filter) && row.dataset.verdict !== button.dataset.filter;
  });
});

// For checking the artwork: jump to any moment of any scene.
window.showMoment = (i, seconds, t = seconds) => { playing = false; index = i; clock = seconds; draw(t); };

draw(0);
requestAnimationFrame(frame);
