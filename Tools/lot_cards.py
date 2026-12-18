"""Print original stock tickets for the mock factory. IDs are simulated."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
out=Path(__file__).resolve().parents[1]/'SourceArt/Press/Stores'
cards={}
for row in json.loads((out.parent/'scene.json').read_text())['actors']:
    asset=row['asset']
    if not asset.startswith(('SM_press_raw','SM_press_done','SM_assy_raw','SM_assy_done')):continue
    raw='_raw_' in asset
    press='_press_' in asset
    line=sorted({a['xyz'][1] for a in json.loads((out.parent/'scene.json').read_text())['actors'] if a['asset'].rsplit('_',1)[0]==asset.rsplit('_',1)[0]}).index(row['xyz'][1])+1
    title,item,col,part=(('원자재','강판 소재','#895323','PL') if raw else ('가공품','성형 부품','#2c506b','BR')) if press else (('부품','조립 부품','#42546a','AS') if raw else ('완제품','조립품','#285449','FG'))
    key=row['key']+'_'+asset
    code=('P' if press else 'A')+'0'+str(line)
    ticket='T_Lot_'+part+str(line)
    cards[key]=ticket
    w,h=1024,512
    img=Image.new('RGB',(w,h),'#343736')
    g=ImageDraw.Draw(img)
    ink='#192126';paper='#dfdfd4'
    def txt(x,y,s,size,c=ink):
        g.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size),anchor='lm',fill=c)
    g.rectangle((8,12,1015,496),fill=paper)
    g.rectangle((24,31,997,186),fill=col)
    txt(52,102,title,98,paper)
    txt(716,108,code,86,paper)
    g.rectangle((30,205,991,465),outline=ink,width=5)
    g.line((30,335,988,335),fill=ink,width=4)
    for x in [215,651]:g.line((x,205,x,465),fill=ink,width=4)
    txt(58,263,'품 번',55);txt(58,392,'LOT',55)
    txt(248,263,part+'-0412',73)
    txt(248,392,'0614-'+code,70)
    txt(695,260,item,53)
    x=679
    for j in range(55):
        t=(j*7+line*13+ord(part[0]))%5
        g.rectangle((x,360,x+1+t,440),fill=ink)
        x+=4+t//2
    img.save(out/(ticket+'.png'))
(out/'tickets.json').write_text(json.dumps(cards,indent=2),'utf8')
assert len(set(cards.values()))==len(cards)==14

