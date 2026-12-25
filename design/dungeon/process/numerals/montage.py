from PIL import Image, ImageDraw
A=[(112,132,120,130,'red11'),(260,280,120,130,'red11'),(86,96,168,177,'green'),(232,243,168,177,'blue'),(184,195,194,204,'pink'),(332,342,194,204,'yellow'),(86,96,242,252,'blue'),(333,352,267,278,'red11'),(85,94,314,324,'white'),(232,243,315,325,'blue'),(332,343,343,353,'pink'),(85,95,391,401,'green'),(158,167,466,476,'white'),(306,316,468,477,'green'),(378,389,468,477,'blue')]
B=[(115,125,124,133,'yellow'),(265,275,124,133,'pink'),(380,390,166,175,'green'),(186,207,195,205,'red'),(40,62,196,207,'red'),(372,390,242,252,'blue'),(40,62,343,353,'red'),(380,390,389,399,'white'),(221,238,391,401,'blue'),(303,313,392,401,'green'),(115,125,422,431,'pink'),(303,316,465,477,'green'),(77,96,467,476,'blue'),(231,242,467,476,'white')]
for face,inst in (('a',A),('b',B)):
    im=Image.open(f'images/{face}-side-orig.webp').convert('RGB')
    cols=5; rows=(len(inst)+cols-1)//cols; cw,ch=190,215
    sheet=Image.new('RGB',(cols*cw,rows*ch),(30,30,30)); d=ImageDraw.Draw(sheet)
    for i,(x0,x1,y0,y1,fam) in enumerate(inst):
        cx,cy=(x0+x1)//2,(y0+y1)//2
        crop=im.crop((cx-18,cy-18,cx+18,cy+18)).resize((180,180),Image.NEAREST)
        X,Y=(i%cols)*cw+5,(i//cols)*ch+5
        sheet.paste(crop,(X,Y))
        d.rectangle([X,Y,X+180,Y+180],outline=(255,255,0),width=2)
        tile=( (y0-112)//74+1,(x0-30)//74+1)
        d.text((X+4,Y+183),f'{i} {face} r{tile[0]}c{tile[1]} {fam} y{y0-112-(tile[0]-1)*74} x{x0-30-(tile[1]-1)*74}',fill=(255,255,255))
    sheet.save(f'design/dungeon/process/numerals/montage-{face}.png')
    print(face,'saved',sheet.size)
