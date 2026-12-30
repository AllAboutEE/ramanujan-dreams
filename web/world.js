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
  falling(x, y, w, h, scene, t);
}

function falling(x, y, w, h, scene, t) {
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

function light(scene, place, t) {
  ctx.globalCompositeOperation = "multiply";
  px(TINT[scene.time] || "#ffffff", 0, 0, W, H);
  ctx.globalCompositeOperation = "source-over";
  if (isDark(scene.time)) place.lamps.forEach(([x, y]) => glow(x, y, place.outdoors ? 0.55 : 1, t));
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
  // spot: where he stops. desk: he works seated behind one. outdoors: weather falls in front of him.
  home_madras: { spot: 128, lamps: [[203, 88]], paint: homeMadras },
  temple: { spot: 128, lamps: [[186, 100], [99, 58]], paint: temple, outdoors: true },
  port_office: { spot: 118, lamps: [[156, 50]], paint: portOffice, desk: true },
  beach: { spot: 122, lamps: [], paint: beach, outdoors: true },
  ship: { spot: 122, lamps: [[183, 81]], paint: ship, outdoors: true, cot: true },
  cambridge_room: { spot: 126, lamps: [[215, 100]], paint: cambridgeRoom, desk: true, cot: true },
  trinity_court: { spot: 126, lamps: [[227, 68]], paint: trinityCourt, outdoors: true },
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

function speckle(colors, count, x, y, w, h, seed, long = 3) {
  for (let i = 0; i < count; i++) px(colors[i % colors.length], x + noise(i, seed) * w, y + noise(i, seed + 1) * h, 1 + noise(i, seed + 2) * long, 1);
}

function palm(x, y, height, t, wind = 1) {
  const sway = still ? 0 : Math.round(Math.sin(t * 0.9 + x) * wind);
  for (let i = 0; i < height; i++) px(i % 5 ? "#7a5836" : "#5f4229", x + Math.sin(i / height * 1.6) * 6, y - i, 4, 1);
  const cx = x + 8 + sway, cy = y - height;
  for (const [dx, drop] of [[-1, 0.045], [-0.8, 0.02], [0.8, 0.02], [1, 0.045], [-0.55, 0.09], [0.55, 0.09]])
    for (let i = 0; i < 22; i++) {
      const fx = cx + dx * i, fy = cy - 5 * Math.sin(i / 9) + drop * i * i;
      px("#2f6b3d", fx, fy, 2, 2); if (i % 2) px("#46884c", fx, fy + 2, 1, 3);
    }
  px("#7a4a24", cx - 2, cy + 1, 3, 3); px("#8f5a2e", cx + 2, cy + 2, 3, 3);
}

function desk(x, y) {
  px("#5a3822", x - 24, y, 62, 4); px("#8a5a38", x - 24, y, 62, 1);
  px("#6f4830", x - 21, y + 4, 56, 19); px("#5a3822", x - 21, y + 4, 56, 1);
  px("#7d5236", x - 18, y + 7, 22, 13); px("#7d5236", x + 9, y + 7, 22, 13);
  px("#d0a14c", x - 8, y + 12, 3, 2); px("#d0a14c", x + 19, y + 12, 3, 2);
  px("#efe5cd", x - 20, y - 2, 13, 2); px("#26304a", x + 27, y - 5, 5, 5); px("#e8dcc0", x + 30, y - 12, 1, 8); px("#fff8e6", x + 31, y - 14, 2, 5);
}

function cot(x, y) {
  px("#5a3822", x - 34, y - 8, 3, 13); px("#5a3822", x + 36, y - 12, 3, 17);
  px("#e9e1cf", x - 31, y - 1, 67, 3); px("#6f4830", x - 34, y + 1, 73, 3);
}

function temple(scene, t) {
  sky(0, 0, W, 104, scene, t);
  palm(8, 106, 50, t);
  // The gateway tower: tiers narrowing upward, crowded with painted niches.
  const colors = ["#c8553d", "#3f8f86", "#d9a441", "#5b6fa8", "#b9577a"];
  for (let tier = 0; tier < 7; tier++) {
    const half = 46 - tier * 5, y = 80 - tier * 10;
    px("#a8835a", 186 - half, y - 8, half * 2, 10); px("#c9a274", 186 - half, y - 8, half * 2, 1); px("#7d5c3c", 186 - half - 1, y + 1, half * 2 + 2, 1);
    for (let i = 0; i * 7 < half * 2 - 6; i++) {
      const nx = 186 - half + 3 + i * 7;
      px("#5e3f2c", nx, y - 6, 5, 7); px(colors[(i + tier) % 5], nx + 1, y - 5, 3, 6); px("#e6b98a", nx + 2, y - 5, 1, 1);
    }
    px("#3f2820", 183, y - 6, 6, 7);
  }
  px("#a8835a", 172, 6, 28, 7); px("#c9a274", 174, 4, 24, 2);
  for (let i = 0; i < 5; i++) { px("#d9a441", 174 + i * 5, 1, 3, 3); px("#f0c862", 175 + i * 5, -1, 1, 2); }
  // Granite base, doorway and lamps inside it.
  px("#8d8178", 136, 82, 100, 30); speckle(["#9d9188", "#7a6f68"], 90, 136, 82, 98, 29, 20);
  px("#6b615b", 136, 82, 100, 1); px("#2a1c1c", 173, 86, 26, 26); px("#5c524d", 170, 84, 32, 3); px("#5c524d", 170, 84, 3, 28); px("#5c524d", 199, 84, 3, 28);
  px("#e08a2a", 183, 98, 6, 8); px("#ffd77a", 185, 99, 2, 5);
  // Striped wall of a Vaishnava temple.
  for (let x = 0; x < 136; x += 8) px((x / 8) % 2 ? "#b8523c" : "#ece0c8", x, 88, 8, 24);
  for (let x = 236; x < W; x += 8) px((x / 8) % 2 ? "#ece0c8" : "#b8523c", x, 88, 8, 24);
  px("#8d8178", 0, 85, 136, 3); px("#8d8178", 236, 85, 20, 3);
  // Paving.
  px("#b39a7e", 0, FLOOR, W, H - FLOOR);
  for (const y of [112, 117, 124, 133]) px("#957e65", 0, y, W, 1);
  for (let r = 0; r < 4; r++) for (let x = (r % 2) * 14; x < W; x += 28) px("#957e65", x, [112, 117, 124, 133][r], 1, [5, 7, 9, 11][r]);
  speckle(["#c2aa8e", "#a58c70"], 80, 0, 113, W, 30, 24);
  // Stone lamp pillar and a flower seller's basket.
  px("#7a6f68", 92, 106, 14, 6); px("#8d8178", 96, 62, 6, 44); px("#a89c90", 97, 62, 1, 44); px("#7a6f68", 92, 60, 14, 3); px("#ff9a2e", 98, 55 - (!still && Math.floor(t * 7) % 2), 3, 5); px("#fff0a8", 99, 57, 1, 3);
  px("#8a5c34", 30, 120, 22, 7); px("#a8743f", 30, 120, 22, 2);
  for (let i = 0; i < 16; i++) px(["#f08c1e", "#f6b42c", "#fff2dc"][i % 3], 31 + noise(i, 40) * 18, 116 + noise(i, 41) * 4, 3, 2);
}

function portOffice(scene, t) {
  px("#cdd0b8", 0, 0, W, FLOOR); speckle(["#c2c5ac", "#d8dbc6"], 160, 0, 4, W, 76, 50, 5);
  px("#5f7a6c", 0, 80, W, 32); px("#486054", 0, 79, W, 2);
  for (let x = 4; x < W; x += 26) px("#526c5f", x, 84, 20, 25);
  px("#7a5a3c", 0, FLOOR, W, H - FLOOR); for (let i = 0; i < 6; i++) px("#604429", 0, FLOOR + i * 6, W, 1);
  for (let i = 0; i < 18; i++) px("#604429", noise(i, 52) * W, FLOOR + (i % 6) * 6, 1, 6);
  // A tall arched window onto the harbour.
  px("#4c3626", 24, 14, 76, 62); sky(28, 18, 68, 36, scene, t); px("#35708a", 28, 54, 68, 18);
  for (let i = 0; i < 16; i++) px("#6fa3b4", 28 + (noise(i, 54) * 64 + (still ? 0 : t * 2)) % 64, 56 + noise(i, 55) * 14, 4, 1);
  const lift = still ? 0 : Math.round(Math.sin(t * 0.8));
  px("#2b2730", 44, 48 + lift, 40, 8); px("#8f3a2c", 46, 55 + lift, 36, 2); px("#e8dfca", 54, 43 + lift, 20, 5); px("#c8553d", 60, 33 + lift, 5, 10); px("#2b2730", 60, 33 + lift, 5, 2); px("#4c3626", 49, 32 + lift, 1, 16); px("#4c3626", 79, 34 + lift, 1, 14);
  for (let i = 0; i < 5; i++) { const s = still ? i * 4 : (t * 5 + i * 5) % 25; ctx.globalAlpha = Math.max(0, 0.6 - s / 45); px("#6d6a72", 62 + s, Math.max(19, 31 - s * 0.45) + lift, 4, 3); }
  ctx.globalAlpha = 1;
  px("#4c3626", 50, 18, 2, 54); px("#4c3626", 73, 18, 2, 54); px("#4c3626", 28, 44, 68, 2); px("#6f4f36", 21, 74, 82, 4);
  // Wall clock, showing roughly the right hour.
  px("#4c2f20", 125, 20, 20, 34); px("#6f4830", 127, 22, 16, 30); ctx.fillStyle = "#f4ecd4"; disc(135, 31, 6);
  const hour = { dawn: 6, morning: 9, afternoon: 3, evening: 6, night: 9 }[scene.time], a = (hour / 12) * Math.PI * 2;
  px("#1c1a20", 135, 26, 1, 6); for (let i = 0; i < 4; i++) px("#1c1a20", 135 + Math.sin(a) * i, 31 - Math.cos(a) * i);
  px("#d0a14c", 134 + (still ? 0 : Math.round(Math.sin(t * 3) * 2)), 43, 3, 6);
  // Ledgers on shelves.
  px("#4c2f20", 170, 12, 78, 72); px("#38231a", 173, 15, 72, 66);
  for (let r = 0; r < 3; r++) {
    px("#6f4830", 173, 34 + r * 22, 72, 3);
    for (let i = 0; i < 12; i++) { const h = 12 + Math.floor(noise(i, r + 60) * 5), c = ["#7a2f28", "#354766", "#3f6048", "#8a6a34", "#5b3a55"][Math.floor(noise(i, r + 64) * 5)]; px(c, 174 + i * 6, 34 + r * 22 - h, 5, h); px("#d9b45c", 175 + i * 6, 37 + r * 22 - h, 3, 1); }
  }
  // Oil lamp on a bracket, crates and a coil of rope.
  px("#8a6a34", 152, 58, 9, 2); px("#8a6a34", 153, 54, 7, 4); px("#ffe49a", 154, 46, 5, 8); px("#ff9a2e", 156, 49, 2, 4);
  px("#8a6238", 214, 100, 30, 24); px("#a87a48", 216, 102, 26, 20); px("#8a6238", 216, 111, 26, 2); px("#8a6238", 228, 102, 2, 20);
  for (let i = 0; i < 4; i++) for (let a = 0; a < 40; a++) { const q = a / 40 * Math.PI * 2, w = 15 - i * 3.4; px(a % 3 ? "#c4a970" : "#8f7748", 32 + Math.cos(q) * w, 124 + Math.sin(q) * w * 0.4, 3, 2); }
}

function beach(scene, t) {
  sky(0, 0, W, 72, scene, t);
  const low = scene.time === "evening" || scene.time === "dawn";
  if (low && scene.weather === "clear") { ctx.fillStyle = "#ffe0a0"; disc(150, 64, 9); }
  const sea = scene.time === "night" ? ["#1d3a5c", "#4c6f92"] : ["#2c7f98", "#86c5c8"];
  px(sea[0], 0, 70, W, 36);
  for (let i = 0; i < 70; i++) { const y = 71 + noise(i, 71) * 30; px(sea[1], (noise(i, 70) * W + (still ? 0 : Math.sin(t * 0.7 + i) * 5) + W) % W, y, 2 + (y - 70) / 5, 1); }
  if (low && scene.weather === "clear") for (let i = 0; i < 16; i++) px("#ffd48a", 142 + noise(i, 73) * 16 + (still ? 0 : Math.sin(t * 2 + i) * 2), 71 + i * 2, 6, 1);
  // A fishing catamaran out on the swell.
  const bob = still ? 0 : Math.round(Math.sin(t) * 1.2);
  px("#4c2f20", 196, 77 + bob, 26, 2); px("#4c2f20", 208, 54 + bob, 1, 23); for (let i = 0; i < 20; i++) px("#e9d9b4", 209, 55 + i + bob, i * 0.7, 1);
  px("#d9bd86", 0, 104, W, H - 104);
  for (let x = 0; x < W; x += 2) { const edge = 104 + Math.sin(x / 21 + (still ? 0 : t * 0.6)) * 2 + (still ? 0 : Math.sin(t * 0.8) * 2); px(sea[0], x, 102, 2, Math.max(0, edge - 102)); px("#f6f1e2", x, edge, 2, 2); px("#bfa26c", x, edge + 2, 2, 3); }
  speckle(["#e8d09e", "#c9aa70"], 170, 0, 112, W, 32, 76);
  palm(18, 126, 74, t, 2);
  // An outrigger drawn up on the sand, with nets.
  px("#5a3822", 192, 119, 52, 6); px("#7d5236", 188, 116, 60, 4); px("#a87a4c", 188, 116, 60, 1); px("#c8553d", 196, 121, 44, 1); px("#d9a441", 240, 113, 8, 3);
  for (let i = 0; i < 26; i++) px("#6d7f78", 200 + (i * 5) % 30, 110 + Math.floor(i / 6) * 2, 2, 1);
  px("#f7ead8", 74, 134, 4, 2); px("#e2a48c", 96, 139, 3, 2);
}

function ship(scene, t) {
  sky(0, 0, W, 78, scene, t);
  const roll = still ? 0 : Math.round(Math.sin(t * 0.7) * 2), sea = scene.time === "night" ? ["#142c4c", "#3f6288"] : ["#24607f", "#74aebd"];
  px(sea[0], 0, 74 + roll, W, 40);
  for (let i = 0; i < 80; i++) { const y = 76 + noise(i, 81) * 30; px(sea[1], ((noise(i, 80) * W - (still ? 0 : t * (4 + (y - 76) / 3))) % W + W) % W, y + roll, 3 + (y - 76) / 5, 1); }
  // Deckhouse with portholes and a lantern.
  px("#e9e1cd", 176, 22, 80, 90); px("#cfc4aa", 176, 22, 80, 3); px("#fbf6e6", 172, 18, 84, 4); px("#b9ad92", 176, 25, 3, 87);
  for (const x of [194, 222]) { ctx.fillStyle = "#a8742a"; disc(x, 52, 9); ctx.fillStyle = isDark(scene.time) ? "#f6cf7a" : "#45718a"; disc(x, 52, 6); px("#ffffff", x - 3, 48, 2, 2); }
  px("#6f4830", 234, 68, 18, 44); px("#8a5c3c", 236, 70, 14, 42); px("#d0a14c", 238, 91, 2, 3);
  px("#4c3626", 183, 72, 1, 4); px("#a8742a", 180, 76, 7, 2); px("#ffe49a", 181, 78, 5, 7); px("#a8742a", 180, 85, 7, 2);
  // Mast, rigging and funnel smoke overhead.
  px("#5a3822", 30, 0, 5, 112); px("#7d5236", 31, 0, 1, 112);
  for (let i = 0; i < 100; i += 2) { px("#4c3626", 35 + i * 0.6, i, 1, 1); px("#4c3626", 29 - i * 0.3, i, 1, 1); }
  // Planked deck, rail and lifebelt.
  px("#b88a56", 0, FLOOR - 2, W, H - FLOOR + 2);
  for (const y of [110, 114, 119, 125, 132, 140]) px("#93693e", 0, y, W, 1);
  for (let i = 0; i < 26; i++) px("#93693e", noise(i, 83) * W, [110, 114, 119, 125, 132][i % 5], 1, [4, 5, 6, 7, 8][i % 5]);
  px("#f4eddc", 0, 82, 176, 3); px("#cfc4aa", 0, 85, 176, 1); px("#f4eddc", 0, 95, 176, 1); px("#f4eddc", 0, 103, 176, 1);
  for (let x = 4; x < 176; x += 24) { px("#f4eddc", x, 82, 3, 30); px("#cfc4aa", x + 2, 85, 1, 27); }
  for (let i = 0; i < 40; i++) { const r = i / 40 * Math.PI * 2; px(Math.floor(i / 5) % 2 ? "#c8402c" : "#fbf6e6", 87 + Math.cos(r) * 8, 95 + Math.sin(r) * 8, 4, 4); }
  px("#5a3a24", 196, 116, 34, 18); px("#74492c", 198, 118, 30, 14); px("#d0a14c", 211, 122, 5, 4); px("#40281a", 203, 116, 2, 18); px("#40281a", 222, 116, 2, 18);
}

function cambridgeRoom(scene, t) {
  px("#5f7063", 0, 0, W, FLOOR);
  for (let x = 0; x < W; x += 12) { px("#586a5d", x, 0, 5, 80); for (let y = 6; y < 80; y += 14) { px("#83906f", x + 7, y + (x % 24 ? 7 : 0), 2, 2); px("#9c8f62", x + 7, y + 3 + (x % 24 ? 7 : 0), 1, 2); } }
  px("#4a3324", 0, 78, W, 34); px("#6b4a34", 0, 77, W, 2); for (let x = 3; x < W; x += 28) { px("#5a3e2c", x, 83, 22, 24); px("#3b281c", x, 83, 22, 1); }
  px("#e6decb", 0, 0, W, 5); px("#bdb39c", 0, 5, W, 1);
  px("#5a3e2c", 0, FLOOR, W, H - FLOOR); for (let i = 0; i < 5; i++) px("#46301f", 0, FLOOR + i * 7, W, 1);
  // Pointed stone window.
  px("#b8ab92", 26, 16, 58, 58); px("#a09379", 26, 72, 58, 4); sky(31, 22, 48, 48, scene, t);
  px("#8d806a", 31, 52, 48, 18); px("#a3967e", 33, 44, 9, 26); px("#a3967e", 66, 47, 11, 23); px("#746852", 35, 41, 5, 3); for (let i = 0; i < 6; i++) px(isDark(scene.time) ? "#f6cf7a" : "#5a5346", 36 + i * 7, 57 + (i % 2) * 5, 2, 4);
  if (scene.weather === "snow") { px("#f4f6fa", 31, 50, 48, 2); px("#f4f6fa", 26, 71, 58, 2); }
  for (const x of [46, 62]) px("#b8ab92", x, 22, 3, 48); px("#b8ab92", 31, 40, 48, 2);
  for (let i = 0; i < 5; i++) for (const x of [31, 49, 65]) { px("#b8ab92", x, 22 + i, 5 - i, 1); px("#b8ab92", x + 9 + i, 22 + i, 5 - i, 1); }
  px("#7a2f35", 19, 12, 9, 66); px("#94404a", 21, 12, 2, 66); px("#7a2f35", 82, 12, 9, 66); px("#94404a", 85, 12, 2, 66); px("#a8742a", 16, 10, 78, 2);
  // Coal fire.
  px("#cfc4aa", 186, 60, 58, 52); px("#e6decb", 182, 56, 66, 5); px("#a89c84", 182, 61, 66, 1); px("#201a1c", 196, 72, 38, 40); px("#3a2f30", 196, 72, 38, 2);
  for (let i = 0; i < 12; i++) { const h = 6 + Math.floor(noise(i, still ? 1 : Math.floor(t * 7)) * 11); px("#d9481e", 200 + i * 2.5, 106 - h, 3, h); px("#ff9a2e", 201 + i * 2.5, 107 - h * 0.65, 2, h * 0.65); if (i % 3 === 1) px("#ffe49a", 201 + i * 2.5, 104, 1, 3); }
  px("#2f2628", 198, 106, 34, 6); for (let x = 199; x < 232; x += 5) px("#574a4a", x, 102, 1, 10);
  // Mantel: clock, brass pot from home, a small picture above.
  px("#4c2f20", 208, 44, 14, 12); ctx.fillStyle = "#f4ecd4"; disc(215, 49, 4); px("#1c1a20", 215, 46, 1, 4); px("#1c1a20", 215, 49, 3, 1);
  px("#c98f34", 230, 48, 8, 8); px("#e8b95a", 231, 49, 2, 5); px("#a8742a", 229, 46, 10, 2); px("#efe5cd", 190, 49, 9, 7); px("#8b8577", 192, 51, 5, 1);
  px("#a8742a", 202, 14, 26, 22); px("#3f1d18", 204, 16, 22, 18); px("#d9a441", 211, 20, 8, 12); px("#f0c862", 213, 18, 4, 3);
  // Bookcase.
  px("#3b281c", 104, 26, 44, 86); px("#241811", 107, 29, 38, 80);
  for (let r = 0; r < 4; r++) { px("#5a3e2c", 107, 46 + r * 20, 38, 2); for (let i = 0; i < 8; i++) { const h = 11 + Math.floor(noise(i, r + 90) * 5); px(["#7a2f28", "#354766", "#3f6048", "#a88a4c", "#5b3a55"][Math.floor(noise(i, r + 94) * 5)], 107 + i * 4.7, 46 + r * 20 - h, 4, h); } }
  // Rug.
  px("#7a2f35", 62, 122, 128, 20); px("#c9a95e", 65, 124, 122, 16); px("#7a2f35", 67, 125, 118, 14); for (let x = 74; x < 180; x += 13) { px("#c9a95e", x, 130, 5, 3); px("#354766", x + 1, 131, 3, 1); }
}

function trinityCourt(scene, t) {
  sky(0, 0, W, 70, scene, t);
  const snow = scene.weather === "snow", lit = isDark(scene.time);
  const stone = "#c9b48c", shade = "#a8936e", glass = lit ? "#f6cf7a" : "#4f5b66";
  // Long range with battlements.
  px(stone, 0, 54, W, 52); speckle(["#d8c59e", "#b9a47c"], 200, 0, 54, W, 50, 100, 4);
  for (let x = 0; x < W; x += 10) px(stone, x, 50, 6, 4); px(shade, 0, 57, W, 1); px(shade, 0, 80, W, 1);
  if (snow) for (let x = 0; x < W; x += 10) px("#f4f6fa", x, 49, 6, 2);
  for (let x = 8; x < W; x += 22) if (x < 146 || x > 206) for (const y of [63, 86]) { px(shade, x - 1, y - 1, 11, 13); px(glass, x, y, 9, 11); px(shade, x + 4, y, 1, 11); px(shade, x, y + 4, 9, 1); }
  // Great gate with corner turrets.
  px(stone, 152, 24, 50, 82); speckle(["#d8c59e", "#b9a47c"], 90, 152, 24, 48, 80, 104, 4);
  for (const x of [148, 196]) { px("#b9a47c", x, 14, 11, 92); px("#d8c59e", x + 2, 14, 2, 92); for (let i = 0; i < 3; i++) px("#b9a47c", x + i * 4, 10, 3, 4); if (snow) px("#f4f6fa", x, 9, 11, 2); }
  for (let x = 160; x < 196; x += 9) px(stone, x, 20, 5, 4);
  ctx.fillStyle = "#26304a"; disc(177, 40, 8); for (let i = 0; i < 12; i++) px("#e8c468", 177 + Math.sin(i * Math.PI / 6) * 7, 40 - Math.cos(i * Math.PI / 6) * 7); px("#e8c468", 177, 35, 1, 6); px("#e8c468", 177, 40, 4, 1);
  px(shade, 163, 76, 28, 30); px("#2c221c", 166, 82, 22, 24); px("#2c221c", 169, 79, 16, 3); px("#4a3626", 168, 84, 8, 22); px("#4a3626", 178, 84, 8, 22);
  // Fountain in the court, in greyer stone so it stands clear of the range.
  const basin = "#8b8a86", dark = "#5f5f62";
  px("#4a4a50", 44, 71, 30, 28);
  px(dark, 36, 100, 48, 10); px(basin, 34, 98, 52, 3); for (const x of [40, 57, 74]) px(basin, x, 70, 4, 29); px(basin, 37, 66, 44, 5); px(dark, 37, 70, 44, 1);
  for (let i = 0; i < 14; i++) px(basin, 45 + i, 65 - i, 28 - i * 2, 1); px("#e8c468", 58, 47, 2, 5);
  if (!snow) for (let i = 0; i < 10; i++) { const f = still ? i / 10 : (t * 0.9 + i / 10) % 1; px("#cfe4ec", 59 + (i % 2 ? 1 : -1) * f * 9, 80 + f * f * 17, 1, 2); }
  // Lawn and flagged path.
  px(snow ? "#e6ebf2" : "#5f8a48", 0, 106, W, 12); speckle(snow ? ["#ffffff", "#d2dae6"] : ["#74a058", "#4f783c"], 130, 0, 106, W, 12, 110);
  px(snow ? "#cdd3dc" : "#b9ab90", 0, 118, W, H - 118); for (const y of [118, 125, 134]) px("#9a8d74", 0, y, W, 1);
  for (let r = 0; r < 3; r++) for (let x = (r % 2) * 17; x < W; x += 34) px("#9a8d74", x, [118, 125, 134][r], 1, [7, 9, 10][r]);
  // Gas lamp.
  px("#23262c", 226, 74, 3, 48); px("#23262c", 223, 120, 9, 4); px("#23262c", 222, 62, 11, 2); px(lit ? "#ffe49a" : "#b9c4c8", 223, 64, 9, 9); px("#23262c", 223, 73, 9, 2); px("#23262c", 227, 64, 1, 9);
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
// On the voyage he sleeps aboard; otherwise he goes home.
function bedroom() {
  if (day.scenes.some(s => s.place === "ship")) return "ship";
  return day.abroad ? "cambridge_room" : "home_madras";
}
const script = day
  ? [...day.scenes, { place: bedroom(), time: "night", weather: "clear", activity: "sleep", speech: "", dream: true }]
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
  if (scene.dream || (scene.activity === "sleep" && !walking)) { if (place.cot) cot(x, ground); lying(x, ground, abroad, t); }
  else if (walking || strolling) standing(x, ground, still ? 0 : Math.floor(t * 7) % 4, abroad, "walk", t, blink);
  else if (scene.activity === "slate" || scene.activity === "eat") {
    if (place.desk) { sitting(x, ground - 12, abroad, scene.activity, t, blink); desk(x, ground - 20); }
    else sitting(x, ground, abroad, scene.activity, t, blink);
  }
  else standing(x, ground, 0, abroad, scene.activity, t, blink);
  if (place.outdoors) falling(0, 0, W, H, scene, t);
  light(scene, place, t);
  if (scene.weather === "fog") { ctx.globalAlpha = 0.16; px("#d5dbe2", 0, 0, W, H); ctx.globalAlpha = 1; }
  if (scene.dream) {
    const depth = still ? 1 : Math.min(1, Math.max(0, (local - 1.5) / 2.5));
    dreamLayer(depth, t);
    // Keep the sleeper visible beneath his dream.
    ctx.globalAlpha = 0.6 * depth; lying(x, ground, abroad, t); ctx.globalAlpha = 1;
  }
  words(scene, place, x, ground, local, walking);
}

function words(scene, place, x, ground, local, walking) {
  const speaking = !scene.dream && !walking && scene.speech && (still || local < SCENE_SECONDS - 1.5);
  bubble.hidden = !speaking;
  if (speaking) {
    bubble.textContent = scene.speech;
    const seat = place.desk ? 12 : 0;
    const low = scene.activity === "sleep" ? 24 : ["slate", "eat"].includes(scene.activity) ? 38 + seat : 50;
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
window.showMoment = (i, seconds, t = seconds, change = {}) => { Object.assign(script[i], change); playing = false; index = i; clock = seconds; draw(t); };

draw(0);
requestAnimationFrame(frame);
