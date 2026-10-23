"""Native vector utility marks using the site's licensed typefaces and orbital-star geometry."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import ast,re,shutil
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'branding/brand-kit'
OUT.joinpath('fonts').mkdir(exist_ok=True)
for f in ['manrope-400.ttf','manrope-700.ttf','barlow-condensed-800-italic.ttf','instrument-serif-italic.ttf']:
 shutil.copyfile(ROOT/'static/fonts'/f,OUT/'fonts'/f)
for f in (ROOT/'static/fonts').glob('*OFL*'):
 shutil.copyfile(f,OUT/'fonts'/f.name)
for f in (ROOT/'static/fonts').glob('*LICENSE*'):
 shutil.copyfile(f,OUT/'fonts'/f.name)
BAR=TTFont(ROOT/'static/fonts/barlow-condensed-800-italic.ttf');SER=TTFont(ROOT/'static/fonts/instrument-serif-italic.ttf')
def outlines(font,text,size,x,y):
 glyphs=font.getGlyphSet();cmap=font.getBestCmap();scale=size/font['head'].unitsPerEm;out=[]
 for ch in text:
  key=cmap[ord(ch)];pen=SVGPathPen(glyphs);glyphs[key].draw(pen)
  if pen.getCommands():out.append(f'<path d="{pen.getCommands()}" transform="translate({x:.3f} {y}) scale({scale:.6f} {-scale:.6f})"/>')
  x+=glyphs[key].width*scale
 return ''.join(out),x
star='<path d="M20 2c1.4 14.3 3.7 16.6 18 18-14.3 1.4-16.6 3.7-18 18C18.6 23.7 16.3 21.4 2 20 16.3 18.6 18.6 16.3 20 2Z"/><ellipse cx="20" cy="20" rx="18" ry="7" transform="rotate(-35 20 20)" fill="none" stroke="currentColor" stroke-width="1"/>'
for key,color in [('cobalt','#1646AC'),('navy','#223351'),('white','#FFFFFF')]:
 a,end=outlines(BAR,'Agent Swipe',88,100,112);b,end=outlines(SER,'File',112,end+8,112)
 width=int(end+40)
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 168" width="{width}" height="168" role="img" aria-label="Agent Swipe File"><g fill="{color}" color="{color}"><g transform="translate(12 54) scale(1.7)">{star}</g>{a}{b}</g></svg>'
 (OUT/'logos'/f'utility-wordmark-{key}.svg').write_text(svg)
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="Agent Swipe File orbital star"><g fill="{color}" color="{color}" transform="translate(64 64) scale(9.6)">{star}</g></svg>'
 (OUT/'logos'/f'orbital-mark-{key}.svg').write_text(svg)
(ROOT/'static/images/publisher-mark-512.svg').write_text((OUT/'logos/orbital-mark-cobalt.svg').read_text())
print('Native outlined SVG utility wordmarks and orbital marks written, three ink variants each.')
