import sharp from '/Users/ramonchanco/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp/dist/index.mjs';
import fs from 'node:fs/promises';
const root=process.cwd();const kit=root+'/branding/brand-kit';
await sharp(kit+'/logos/primary-color-transparent.png').resize({width:1600}).webp({quality:92,alphaQuality:100}).toFile(root+'/static/images/brand-banner-transparent-v1.webp');
await sharp(root+'/static/images/publisher-mark-512.svg').png().toFile(root+'/static/images/publisher-mark-512.png');
for(const filename of await fs.readdir(kit+'/logos')) {
 if(filename.endsWith('.svg'))await sharp(kit+'/logos/'+filename).resize({width:filename.startsWith('utility')?1600:512}).png().toFile(kit+'/logos/'+filename.replace('.svg','.png'));
}
const avatars=[['light','#faf8f2','cobalt'],['cobalt','#1646ac','white'],['navy','#223351','white']];
for(const [name,bg,ink] of avatars){await sharp({create:{width:1024,height:1024,channels:4,background:bg}}).composite([{input:await sharp(kit+'/logos/orbital-mark-'+ink+'.svg').resize(900,900).png().toBuffer(),left:62,top:62}]).png().toFile(kit+'/social/avatar-'+name+'-1024.png');}
for (const [name,out] of [['launch-landscape','launch-landscape-1600x900'],['launch-square','launch-square-1080'],['launch-story','launch-story-1080x1920'],['open-graph','open-graph-1200x630']]) {
 await sharp(kit+'/templates/'+name+'.svg').png().toFile(kit+'/social/'+out+'.png');
}
await fs.copyFile(kit+'/social/open-graph-1200x630.png',root+'/static/images/social-masthead-v1.png');
await sharp(kit+'/logos/primary-color-transparent.png').resize(1500,500,{fit:'contain',background:{r:0,g:0,b:0,alpha:0}}).png().toFile(kit+'/social/social-header-transparent-1500x500.png');
