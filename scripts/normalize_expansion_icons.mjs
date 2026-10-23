import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
const require=createRequire(import.meta.url);
const sharp=require(process.env.ICON_SHARP_MODULE || 'sharp');
const root=path.resolve(import.meta.dirname,'..');
const records=JSON.parse(await fs.readFile(path.join(root,'research/catalog-expansion-43/media.json'),'utf8'));
const icons={};
for (const record of records) {
 if(record.icon.failed) throw new Error('No official icon: '+record.slug);
 let raw=await fs.readFile(path.join(root,record.icon.rawPath));
 const text=raw.toString('utf8');
 if(text.includes('<svg')) raw=Buffer.from(text.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'').replace(/<foreignObject\b[^>]*>[\s\S]*?<\/foreignObject>/gi,'').replace(/\s(?:xlink:)?href\s*=\s*(["'])(?!#|data:image\/(?:png|jpeg|webp);base64,)[\s\S]*?\1/gi,'').replace(/\son[a-z]+\s*=\s*(["'])[\s\S]*?\1/gi,''));
 else raw=await fs.readFile(path.join(root,'research/icon-sources',record.slug+'.png'));
 const pixels=await sharp(raw,{density:192,limitInputPixels:16000000}).resize(80,80,{fit:'contain',background:{r:0,g:0,b:0,alpha:0}}).webp({quality:95}).toBuffer();
 const file=record.slug+'-'+createHash('sha256').update(pixels).digest('hex').slice(0,10)+'.webp';
 await fs.writeFile(path.join(root,'static/icons',file),pixels);icons[record.slug]='/icons/'+file;
}
await fs.writeFile(path.join(root,'research/catalog-expansion-43/icons.json'),JSON.stringify(icons,null,2));
console.log('Normalized '+Object.keys(icons).length+' official vendor icons to local WebP');
