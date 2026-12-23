# sign, barber stripes, poster and stop sign in one 1024 texture. argv: scratch folder, logo picture sent by the user
import sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S,L=sys.argv[1:3];im=Image.new('RGB',(1024,1024),(60,62,64));fo=lambda s,b=True:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
k=2;b=Image.new('RGB',(2048,1024),(19,17,16));d=ImageDraw.Draw(b);au=(214,170,84);wt=(236,232,224)
for i in range(400):d.line([(0,i*2.6),(2048,i*2.6)],fill=(19+i//28,16+i//40,14+i//70),width=3)
lg=Image.open(L).convert('RGB').crop((66,520,1092,1514)).resize((640,640),3);m=Image.new('L',(640,640),0);ImageDraw.Draw(m).ellipse((3,3,636,636),fill=255);b.paste(lg,(704,34),m.filter(ImageFilter.GaussianBlur(1.5)))
d.rectangle((14,14,2033,1009),outline=(58,46,26),width=4)
for sx,sy in((0,0),(1,0),(0,1),(1,1)):   # corner ornaments
    P=lambda x,y:((2048-x) if sx else x,(1024-y) if sy else y)
    d.line([P(40,40),P(210,40)],fill=au,width=7);d.line([P(40,40),P(40,210)],fill=au,width=7);d.line([P(62,62),P(150,62)],fill=au,width=4);d.line([P(62,62),P(62,150)],fill=au,width=4)
    for r in(18,30):x,y=P(100,100);d.ellipse((x-r,y-r,x+r,y+r),outline=au,width=5)
    for a in(210,40),(40,210):x,y=P(*a);d.ellipse((x-9,y-9,x+9,y+9),fill=au)
def tx(x,y,ls,f,al='l',c=wt):
    for i,t in enumerate(ls):w=d.textlength(t,font=f);d.text((x if al=='l' else x-w,y+i*(f.size+9)),t,font=f,fill=c)
f=fo(35);tx(290,170,['CORTES','MASCULINO','ADULTO E INFANTIL'],f);tx(290,382,['BARBA','BIGODE','E PEZINHO'],f);tx(290,612,['PIGMENTOS'],f);tx(1690,226,['LUZES'],f,'r');tx(1690,420,['SOBRANCELHA'],f,'r');tx(1690,612,['TRANÇAS'],f,'r')
# icons: scissors, beard, bottle / dryer, head, braids
for a in(-1,1):d.line([(205-a*34,170),(205+a*30,275)],fill=au,width=13);d.ellipse((205+a*34-24,268,205+a*34+24,316),outline=au,width=11)
d.chord((150,360,262,520),0,180,fill=au);d.ellipse((178,404,234,460),fill=(20,17,15));d.arc((168,390,244,440),180,360,fill=au,width=12)
d.rounded_rectangle((176,610,238,720),12,fill=au);d.rectangle((196,578,218,612),fill=au);d.rectangle((180,570,218,584),fill=au)
d.ellipse((1760,196,1850,276),fill=au);d.polygon([(1758,215),(1712,200),(1712,272),(1758,256)],fill=au);d.polygon([(1800,262),(1836,262),(1826,330),(1794,330)],fill=au)
d.ellipse((1748,382,1848,500),fill=au);d.rectangle((1776,480,1820,528),fill=au);d.arc((1770,410,1826,450),200,340,fill=(20,17,15),width=8)
d.chord((1744,570,1852,690),180,360,fill=au)
for x in(1760,1836):
    for i in range(5):d.ellipse((x-15,618+i*24,x+15,646+i*24),fill=au)
g=fo(66,False);d.rounded_rectangle((330,836,408,914),20,outline=au,width=9);d.ellipse((350,856,388,894),outline=au,width=8);tx(430,836,['raamosblack'],g)
d.ellipse((1180,836,1258,914),outline=au,width=9);d.arc((1200,856,1238,894),20,250,fill=au,width=9);tx(1282,836,['WhatsApp'],g)
im.paste(b.resize((1024,512),3),(0,0))
d=ImageDraw.Draw(im)
q=Image.new('RGB',(128,1024),(225,225,220));e=ImageDraw.Draw(q)
for i in range(-2,9):y=i*150;e.polygon([(0,y),(128,y+170),(128,y+240),(0,y+70)],fill=((120,16,24),(22,48,110))[i%2])
im.paste(q.resize((64,512),3),(0,512))
d.rectangle((80,512,335,639),fill=(222,120,30));d.rectangle((80,512,335,560),fill=(120,70,140));d.text((96,518),'BARBEARIA',font=fo(32),fill=(255,240,210));d.text((92,572),'BEM-VINDO!',font=fo(28),fill=(60,20,10))
o=lambda r,c,cx=476,cy=640:d.polygon([(cx+r*math.cos(math.pi/8+i*math.pi/4),cy+r*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)],fill=c)
d.rectangle((348,512,603,767),fill=(165,20,22));o(126,(235,235,232));o(117,(165,20,22));f=fo(66);d.text((476-d.textlength('PARE',font=f)/2,602),'PARE',font=f,fill=(240,240,238))
im.save(S+'/out/tex/ramos_d.jpg',quality=92)
