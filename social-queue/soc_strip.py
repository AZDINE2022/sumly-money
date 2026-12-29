import subprocess, io
from PIL import Image
ICONS = {
 'fb':'<path d="M14.5 21v-8h2.7l.5-3.2h-3.2V7.9c0-.9.4-1.6 1.7-1.6h1.6V3.4c-.3 0-1.3-.2-2.4-.2-2.4 0-4 1.4-4 4.1v2.5H8.3V13h2.6v8"/>',
 'ig':'<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17" cy="7" r=".6"/>',
 'x':'<path d="M4.5 4.5h4l11 15h-4z"/><path d="M19 4.5l-6.4 7M5 19.5l6.2-6.8"/>',
 'pi':'<path d="M8.8 13.7A5.4 5.4 0 1 1 12.3 15"/><path d="M12.3 15 10.5 21"/>',
}
def icon(name,size,color='#8aa0c2',ss=4):
    px=size*ss
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{px}" height="{px}" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    png=subprocess.run(['rsvg-convert','-w',str(px),'-h',str(px)],input=svg.encode(),capture_output=True,check=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGBA').resize((size,size),Image.LANCZOS)
def strip(im,x,y,size=46,gap=26,color='#8aa0c2',align='left'):
    """paste the four icons with top-left at (x,y); align right means x is the right edge"""
    n=4; w=n*size+(n-1)*gap
    if align=='right': x=x-w
    im=im.convert('RGBA')
    for i,k in enumerate(['fb','ig','x','pi']):
        ic=icon(k,size,color)
        im.alpha_composite(ic,(x+i*(size+gap),y))
    return im.convert('RGB')
