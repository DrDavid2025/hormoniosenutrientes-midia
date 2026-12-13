// Gera as imagens responsivas do site (assets/img) a partir dos originais em src/img.
// Uso: node tools/build_images.mjs   (requer `npm install`)
import sharp from 'sharp';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SRC = path.join(root, 'src/img');
const OUT = path.join(root, 'assets/img');
fs.mkdirSync(OUT, { recursive: true });

// nome de saída, arquivo de origem, larguras, recorte opcional (proporção largura/altura)
const jobs = [
  { name: 'dr-david-brito-jr-endocrinologista-nutrologo', src: 'dr-david-brito-jr-retrato.jpg', widths: [400, 640, 900] },
  { name: 'dr-david-brito-jr-consultorio', src: 'dr-david-brito-jr-consultorio.jpg', widths: [400, 640, 900] },
  { name: 'sono-e-apetite', src: 'curiosidade-1.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'musculo-e-glicose', src: 'curiosidade-2.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'cerebro-e-fome', src: 'curiosidade-3.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'refeicao-equilibrada', src: 'curiosidade-4.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'emagrecimento-e-obesidade', src: 'servico-1.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'ganho-de-massa-magra', src: 'servico-2.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'disposicao-e-energia', src: 'servico-3.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'diabetes-e-pre-diabetes', src: 'servico-4.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'colesterol-e-triglicerideos', src: 'servico-5.jpg', widths: [400, 800], ratio: 3 / 2 },
  { name: 'ansiedade-humor-e-alimentacao', src: 'servico-6.jpg', widths: [400, 800], ratio: 3 / 2 },
];

const manifest = {};
for (const job of jobs) {
  const input = path.join(SRC, job.src);
  const meta = await sharp(input).metadata();
  let { width: W, height: H } = meta;
  let base = sharp(input).rotate();
  if (job.ratio) {
    // recorte central na proporção indicada (equivale ao object-fit: cover do layout)
    let cw = W, ch = Math.round(W / job.ratio);
    if (ch > H) { ch = H; cw = Math.round(H * job.ratio); }
    base = base.extract({ left: Math.floor((W - cw) / 2), top: Math.floor((H - ch) / 2), width: cw, height: ch });
    W = cw; H = ch;
  }
  const buf = await base.toBuffer();
  manifest[job.name] = { ratio: +(W / H).toFixed(4), widths: [], sizes: {} };
  for (const w of job.widths) {
    if (w > W) continue;
    const h = Math.round((w * H) / W);
    const r = () => sharp(buf).resize({ width: w, height: h, fit: 'cover' });
    const files = {
      avif: await r().avif({ quality: 52, effort: 6 }).toFile(path.join(OUT, `${job.name}-${w}.avif`)),
      webp: await r().webp({ quality: 74, effort: 6 }).toFile(path.join(OUT, `${job.name}-${w}.webp`)),
      jpg: await r().jpeg({ quality: 78, mozjpeg: true }).toFile(path.join(OUT, `${job.name}-${w}.jpg`)),
    };
    manifest[job.name].widths.push(w);
    manifest[job.name].sizes[w] = { h, avif: files.avif.size, webp: files.webp.size, jpg: files.jpg.size };
  }
}

// ícone do WhatsApp (seção final)
for (const w of [112, 168]) {
  await sharp(path.join(SRC, 'whatsapp.png')).resize(w, w).webp({ quality: 86 }).toFile(path.join(OUT, `whatsapp-${w}.webp`));
  await sharp(path.join(SRC, 'whatsapp.png')).resize(w, w).png({ compressionLevel: 9, palette: true }).toFile(path.join(OUT, `whatsapp-${w}.png`));
}

// mascote Nutro (ancorado na ilustração do celular, com fundo transparente)
const nutroMeta = await sharp(path.join(SRC, 'nutro-mascote.png')).metadata();
for (const w of [180, 280]) {
  const h = Math.round((w * nutroMeta.height) / nutroMeta.width);
  await sharp(path.join(SRC, 'nutro-mascote.png')).resize(w, h).webp({ quality: 86, alphaQuality: 92 }).toFile(path.join(OUT, `nutro-mascote-${w}.webp`));
  if (w === 280) {
    await sharp(path.join(SRC, 'nutro-mascote.png')).resize(w, h).png({ compressionLevel: 9 }).toFile(path.join(OUT, `nutro-mascote-${w}.png`));
  }
}

// Capturas do app com a ficha fictícia do ambiente de demonstração.
for (const screen of ['hoje', 'trocas', 'sos', 'jornada', 'conquistas']) {
  await sharp(path.join(SRC, `app-${screen}.png`)).resize(640)
    .webp({ quality: 90 }).toFile(path.join(OUT, `app-${screen}.webp`));
}

fs.writeFileSync(path.join(root, 'src/img/manifest.json'), JSON.stringify(manifest, null, 1));
for (const [k, v] of Object.entries(manifest)) console.log(k, v.ratio, JSON.stringify(v.sizes));
