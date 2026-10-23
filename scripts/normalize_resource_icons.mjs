/* Build small local WebP icons from cached source images; no remote runtime fetches. */
import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
const require=createRequire(import.meta.url);
const sharp=require(process.env.ICON_SHARP_MODULE || 'sharp');
const root=path.resolve(import.meta.dirname,'..');
const resources=JSON.parse(await fs.readFile(path.join(root,'data/resources.json'),'utf8'));
const receipts=JSON.parse(await fs.readFile(path.join(root,'research/icon-download-receipts.json'),'utf8'));
const manifest={};
await fs.mkdir(path.join(root,'static/icons'),{recursive:true});
for (const resource of resources) {
 const receipt=receipts.find(r=>r.slug===resource.slug);
 if (!receipt || receipt.failed) throw new Error(`Missing icon source: ${resource.slug}`);
 let raw=await fs.readFile(path.join(root,receipt.rawPath));
 const text=raw.toString('utf8');
 if (text.includes('<svg')) {
  // Icons are rendered to inert pixels; drop active content and external references first.
  raw=Buffer.from(text.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'').replace(/<foreignObject\b[^>]*>[\s\S]*?<\/foreignObject>/gi,'').replace(/\s(?:xlink:)?href\s*=\s*(["'])(?!#|data:image\/(?:png|jpeg|webp);base64,)[\s\S]*?\1/gi,'').replace(/\son[a-z]+\s*=\s*(["'])[\s\S]*?\1/gi,''));
 } else {
  const normalized=path.join(root,'research/icon-sources',resource.slug+'.png');
  raw=await fs.readFile(normalized);
 }
 const pixels=await sharp(raw,{density:192,limitInputPixels:16_000_000}).resize(80,80,{fit:'contain',background:{r:0,g:0,b:0,alpha:0}}).webp({quality:95,alphaQuality:100}).toBuffer();
 const hash=createHash('sha256').update(pixels).digest('hex');
 const file=`${resource.slug}-${hash.slice(0,10)}.webp`;
 await fs.writeFile(path.join(root,'static/icons',file),pixels);
 const icon='/icons/'+file;
 resource.icon=icon;
 manifest[resource.slug]={icon,sourceUrl:receipt.sourceUrl,sourcePage:resource.url,checkedAt:receipt.checkedAt,width:80,height:80,sha256:hash};
}
await fs.writeFile(path.join(root,'data/resources.json'),JSON.stringify(resources,null,2)+'\n');
await fs.writeFile(path.join(root,'data/resource-icons.json'),JSON.stringify(manifest,null,2)+'\n');
console.log(JSON.stringify({icons:Object.keys(manifest).length,format:'WebP',size:'80×80',runtime:'local assets'}));
