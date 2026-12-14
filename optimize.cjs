// Generate lightweight derivatives in dist only. The original artwork stays in assets.
const fs=require('node:fs/promises');
const sharp=require('sharp');
const path=require('node:path');
(async()=>{
 const dir=path.join(process.argv[2] || path.join(__dirname,'dist'),'assets');
 for(const file of ['punk.svg','p-1.svg','p-2.svg','p-4.svg','p-5.svg','p-6.svg']){
   const name=path.join(dir,file);
   const source=await fs.readFile(name,'utf8');
   const texture=source.match(/data:image\/png;base64,([A-Za-z0-9+/=]+)/);
   if(!texture) continue;
   const size=file==='punk.svg'?80:112;
   const png=await sharp(Buffer.from(texture[1],'base64')).resize(size,size,{fit:'inside'}).png({palette:true,colours:16,dither:0}).toBuffer();
   const output=source.replace(texture[1],png.toString('base64'));
   if(output.length<source.length) await fs.writeFile(name,output);
 }
 await sharp(path.join(dir,'galay-2-574x800.png')).resize({width:400}).webp({quality:87,alphaQuality:95}).toFile(path.join(dir,'portrait-400.webp'));
 for(const [file,width] of [['mark.png',148],['education-transparent.png',110],['galay-2-574x800.png',574],['galay-802x638.jpg',802]]){
   await sharp(path.join(dir,file)).resize({width,withoutEnlargement:true}).webp({quality:file.endsWith('.jpg')?80:90,alphaQuality:95}).toFile(path.join(dir,file+'.webp'));
 }
})().catch(e=>{console.error(e);process.exit(1)});
