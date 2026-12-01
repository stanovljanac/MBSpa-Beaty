// node scripts/house/pack.mjs <bake folder>: bakes -> public/house and public/cover
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, statSync } from "node:fs";
import path from "node:path";
import sharp from "sharp";

const src = process.argv[2];
const rooms = ["pool", "sauna", "massage", "face", "nails", "lounge", "terrace"];
const cover = ["massage", "face", "pool", "nails"];
mkdirSync("public/house", { recursive: true });
mkdirSync("public/cover", { recursive: true });

async function tex(name, out, sizes) {
  const rgb = path.join(src, `${name}.png`), a = path.join(src, `${name}_a.png`);
  for (const [suffix, size, quality] of sizes) {
    let im = sharp(rgb).removeAlpha().resize(size, size, { kernel: "lanczos3" });
    if (existsSync(a)) {
      const alpha = await sharp(a).resize(size, size).extractChannel(0).toBuffer();
      im = sharp(await im.png().toBuffer()).joinChannel(alpha);
    }
    await im.webp({ quality, alphaQuality: 70, effort: 6, smartSubsample: true }).toFile(`${out}${suffix}.webp`);
    console.log(`${out}${suffix}.webp`, Math.round(statSync(`${out}${suffix}.webp`).size / 1024), "KB");
  }
}
function mesh(name, out) {
  execFileSync("npx", ["-y", "@gltf-transform/cli", "meshopt", path.join(src, `${name}.glb`), `${out}.glb`, "--level", "high"], { shell: true, stdio: "pipe" });
  console.log(`${out}.glb`, Math.round(statSync(`${out}.glb`).size / 1024), "KB");
}

for (const r of rooms) {
  if (!existsSync(path.join(src, `${r}.glb`))) continue;
  mesh(r, `public/house/${r}`);
  await tex(r, `public/house/${r}`, [["-2k", 2048, 84], ["-1k", 1280, 80]]);
}
for (const c of cover) {
  if (!existsSync(path.join(src, `cover_${c}.glb`))) continue;
  mesh(`cover_${c}`, `public/cover/${c}`);
  await tex(`cover_${c}`, `public/cover/${c}`, [["", 1536, 84]]);
}

const salon = path.join(src, "salon.png");
if (existsSync(salon)) {
  await sharp(salon).webp({ quality: 82, effort: 6 }).toFile("public/img/salon.webp");
  const { width, height } = await sharp(salon).metadata();
  const w = Math.round(height * 1.05); // phones see the reception side
  await sharp(salon).extract({ left: width - w - 40, top: 0, width: w, height }).webp({ quality: 80, effort: 6 }).toFile("public/img/salon-m.webp");
  console.log("salon", Math.round(statSync("public/img/salon.webp").size / 1024), "KB");
}
