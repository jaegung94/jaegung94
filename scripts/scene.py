"""The lab at night. Draw the scene in a 360 × 112 pixel grid."""
from random import Random

# Palette used for the sprited characters.
INK, ORANGE, CREAM, MINT = '#0b0d26', '#ff993f', '#fff3cf', '#61f6d2'
PALETTE = dict(k=INK, o=ORANGE, w=CREAM, a=MINT, b='#38cce9', c='#b7ffff',
               r='#c9502c', y='#ffca63', p='#ff918f', v='#827fd4', d='#404d92',
               s='#313469', n='#171942', l='#adb7ff', h='#ffffff')
# Lowercase pixel lettering. Each entry is a row of five bits.
FONT = {
    'j': [2,0,6,2,2,2,2,18,12], 'a': [0,0,14,1,15,17,15],
    'e': [0,0,14,17,31,16,15], 'g': [0,0,15,17,17,17,15,1,14],
    'u': [0,0,17,17,17,17,15], 'n': [0,0,30,17,17,17,17],
    '9': [14,17,17,15,1,2,12], '4': [2,6,10,18,31,2,2],
}
MOTION = """
@keyframes twinkle {50% {opacity:.28}}
@keyframes wink {0%,92%,97%,100% {transform:scaleY(1)} 94%,96% {transform:scaleY(.12)}}
@keyframes breathe {50% {transform:translateY(1px)}}
@keyframes tap {50% {transform:translateY(-2px)}}
@keyframes steam {0% {opacity:0} 35% {opacity:.85} 100% {opacity:0;transform:translate(2px,-7px)}}
@keyframes type {from {transform:scaleX(0)} to {transform:scaleX(1)}}
@keyframes comet {0%,70% {opacity:0;transform:translate(0,0)} 73% {opacity:1} 82%,100% {opacity:0;transform:translate(-40px,20px)}}
@media (prefers-reduced-motion:no-preference) {
 .star {animation:twinkle 3s ease-in-out infinite}
 .cursor,.led {animation:twinkle 1.6s steps(2) infinite}
 .head {animation:breathe 3s steps(2) infinite}
 .eyes {transform-origin:0 55px;animation:wink 5.1s linear infinite}
 .tap {animation:tap .65s steps(2) infinite}
 .steam {animation:steam 2.6s steps(8) infinite}
 .comet {animation:comet 8s steps(20) infinite}
 #reveal {transform-origin:24px 0;animation:type 1s steps(6,end) both}
}
"""


def banner(recent=None):
    """Each rack unit, oldest at the top, represents one calendar day."""
    rng = Random(94)
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 112" width="1080" height="336" role="img">
<title>jaegung94 · 인프라 실험실의 밤</title>
<desc>고글을 쓴 고양이가 노트북 앞에 앉아 있습니다. 서버랙은 위부터 최근 7일간의 기여 기록입니다.</desc>
<style>{MOTION}</style>
<defs><clipPath id="typing"><rect id="reveal" x="24" y="16" width="36" height="14"/></clipPath></defs>
<g shape-rendering="crispEdges">''']
    add = svg.append

    def box(x, y, w, h, color, cls='', delay=0):
        extra = f' class="{cls}" style="animation-delay:-{delay}s"' if cls else ''
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"{extra}/>')

    def sprite(x, y, rows, size=1):
        for j, row in enumerate(rows.strip().split()):
            start = 0
            while start < len(row):
                end = start + 1
                while end < len(row) and row[start] == row[end]:
                    end += 1
                if row[start] != '.':
                    box(x+start*size, y+j*size, (end-start)*size, size, PALETTE[row[start]])
                start = end

    # Night sky and the distant city
    for y, color in enumerate(('#111333','#17183e','#1b1c4a','#252257','#322b69',
                               '#46377e','#614690','#89559b','#c0699f','#fa8e94')):
        box(0,y*10,360,10,color)
    for _ in range(94):
        x,y = rng.randrange(2,358),rng.randrange(2,76)
        if x < 176 and 10 < y < 82:
            continue
        box(x,y,1,1,rng.choice(('#797abd','#b7d9ff','#ffe1a7')), 'star', rng.randrange(4))
    for x,y in [(10,7),(121,15),(184,27),(224,12),(279,19),(352,7),(156,65)]:
        box(x-1,y,3,1,'#b7c0ff','star')
        box(x,y-2,1,5,'#b7c0ff','star')
        box(x,y,1,1,'#fff')
    add('<g class="comet" opacity="0">')
    for i in range(8):
        box(225+2*i,16-i,2,1,('#fff','#ffeda1','#ffb080','#fb8abc','#c661a8','#8a5ba3','#5b4385','#342f6e')[i])
    add('</g>')
    # Crescent moon
    sprite(191,8,'''
    .....wwwww....
    ...wwwwww.....
    ..wwwww.......
    .wwwww........
    .wwwww........
    wwwww.........
    wwwww.........
    wwwwww........
    .wwwwww.......
    .wwwwwwww....w
    ..wwwwwwwwwwww
    ...wwwwwwwwww.
    .....wwwwww...
    ''')
    for y,x,w in [(41,169,33),(39,184,12),(33,281,24),(35,271,20),(53,150,37),
                  (57,191,27),(55,204,10),(28,214,15)]:
        box(x,y,w,2,'#584586')
    for layer, color in enumerate(('#453579','#252354','#151636')):
        x = -2
        while x < 360:
            wide = rng.randrange(6,17)
            top = rng.randrange(54,84) + layer*7
            if x < 166:
                top = rng.randrange(81,91) + layer*6
            if rng.random() < .25:
                box(x+3,top-5,1,6,color)
                box(x+3,top-6,1,1,'#ff8589','star')
            box(x,top,wide,112-top,color)
            for yy in range(top+3,108,4):
                for xx in range(x+2,x+wide-1,4):
                    if rng.random() < .42:
                        box(xx,yy,2,1,rng.choice(('#7c72ba','#645aab','#ef8e8c','#51c2d8')))
            x += wide+1
    # Distant aerial
    for x,y,w,h in [(204,48,8,39),(206,42,4,6),(207,31,1,12)]:
        box(x,y,w,h,'#30265f')
    box(207,30,1,2,'#ff826f','star')
    for y in range(51,71,4):
        box(205,y,6,1,'#b599e6')
    # Hand-lettered terminal output
    for offset in (2,0):
        for i, char in enumerate('jaegung94'):
            for j,bits in enumerate(FONT[char]):
                for col in range(5):
                    if bits & (16 >> col):
                        box(13+18*i+3*col,33+j*3+offset,3,3,
                            '#302358' if offset else ('#fff5df' if i<7 else '#ffb658'))
    # Rack and drive trays
    for x,y,w,h,color in [(300,12,53,85,INK),(304,9,45,3,INK),(305,10,43,2,'#8886d4'),
                          (302,14,49,81,'#444779'),(304,16,45,77,'#141533'),
                          (306,18,41,5,'#23254d'),(308,20,13,1,'#9b9de8')]:
        box(x,y,w,h,color)
    for x in range(334,346,3):
        box(x,19,1,3,'#7272b1')
    for day in range(7):
        y = 25 + 9*day
        count = recent[day] if recent else 0
        box(306,y,41,8,'#343667')
        box(306,y,41,1,'#64669f')
        box(308,y+2,24,4,'#121631')
        for x in range(310,332,3):
            box(x,y+3,1,2,'#525489')
        for index, threshold in enumerate((1,3,6)):
            active = count >= threshold
            box(335+index*4,y+3,2,2,(MINT,'#71dcff','#ffbf63')[index] if active else
                '#191a38','led' if active else '', (day+index)*.3)
    box(308,90,35,1,'#7b80c8')
    # Desk, striped tail, hoodie
    for y,h,c in [(94,18,INK),(96,2,'#ffb172'),(98,5,'#8f5066'),(103,2,'#5f3758'),(107,5,'#191737')]:
        box(168,y,192,h,c)
    sprite(263,63,'''
    ......kkkk..
    .....kwwwwk.
    .....kwwwwk.
    .....koyyok.
    ......krrrok
    ......kooyok
    ......kooyok
    ......krrrok
    .....kooyok.
    ....kooyook.
    kkkkrrrook..
    oooooyyok...
    ooooyyok....
    kkkkkkk.....
    ''',2)
    sprite(219,70,'''
    ....kkkkkkkkkkkkkkkkkkkk....
    ...kllhhhhhwwwwwlhhhhhhhlk...
    ..klhhlvvvooooovvvllhhhlk...
    .klhhhlvvvooooovvvllhhhlk...
    .klhhhhlvvvooovvvllhhhhllk..
    klhhllhhlvvvovvvllhhllhllk..
    klhhllhhhlvvdvvllhhllhhllk..
    klhhllhhhhlvdvllhhhllhhllk..
    klhhlvhhhhhlvlhhhhhlvhhllk..
    klhlvvhhhhhlvlhhhhhvvhlllk..
    kllvvvvvvvlldllvvvvvvllvvk..
    kkkkkkkkkkkkkkkkkkkkkkkkkk..
    ''',2)
    add('<g class="head">')
    # Ginger tabby
    sprite(214,20,'''
    ....kkk.................kkk....
    ...kyyyk...............kyyyk...
    ...kyoyyk.............kyyoyk...
    ...kyoooyk...........kyoooyk...
    ...kyppooykkkkkkkkkkkyoppyok...
    ..kyypppoyyyyyyyyyyyyyoppoyyk..
    ..kyoppppoooroorooroooppppoyk..
    ..kyoooooooorooroorooooooooyk..
    ..kyoooooooooooroooooooooooyk..
    .kyooooooooooooooooooooooooyyk.
    .kyoooooooooooooooooooooooooyk.
    kyooooooooooooooooooooooooooyyk
    kyoooooooooooooooooooooooooooyk
    kyoooooooooooooooooooooooooooyk
    kyoooooooooooooooooooooooooooyk
    kyoooooooooooooooooooooooooooyk
    kyoooooooooooooooooooooooooooyk
    kyrooooooooowwwwwwwwoooooooork
    kyrrrooooowwwwwwwwwwwwooorrrrk
    kyooooooowwwwwwwwwwwwwwoooooyk
    .kyoooooowwwwwwwwwwwwwwoorrrok.
    .kyrrrooowwwwwwwwwwwwwwoooyyk.
    ..kyooooooowwwwwwwwwwwwooooyk..
    ...kyoooooowwwwwwwwwwooooyk...
    ....kkyoooooowwwwwwooooykk....
    ......kkryooooooooooyrkk......
    ........kkkkkkkkkkkkkk........
    ''',2)
    # Headphones
    for x,y,w,h,c in [(212,45,6,19,INK),(210,48,7,13,INK),(212,50,4,9,'#797bcb'),
                      (273,44,7,20,INK),(277,47,6,14,INK),(276,47,4,14,'#7776cf'),
                      (278,50,3,8,'#aaa9fb'),(279,51,2,5,MINT)]:
        box(x,y,w,h,c)
    # Glasses
    for x,y,w,h,c in [(214,44,57,17,INK),(217,42,51,21,INK),(218,46,49,13,'#41e5eb'),
                      (218,56,49,3,'#29b9e2'),(219,46,46,2,'#b8ffff'),
                      (239,57,8,6,INK),(241,60,4,3,'#ffaf50')]:
        box(x,y,w,h,c)
    for x in (220,248):
        box(x,50,2,4,'#c8ffff')
        box(x+2,48,2,2,'#c8ffff')
    add('<g class="eyes">')
    for x in (226,253):
        box(x,50,5,8,INK)
        box(x,50,2,2,'#fff')
    add('</g>')
    sprite(235,62,'''
    ...kkk...
    ....k....
    ..kk.kk..
    ''',2)
    add('</g>')
    # Coffee and keyboard
    for x,y,w,h,c in [(296,81,9,10,INK),(298,83,5,6,'#ffc465'),(298,85,3,2,INK),
                       (282,79,17,16,INK),(284,81,13,12,'#ff9953'),(284,81,13,2,CREAM),
                       (286,84,2,7,'#ffcf79'),(291,86,3,3,CREAM)]:
        box(x,y,w,h,c)
    for i in range(2):
        add(f'<g class="steam" style="animation-delay:-{i*1.3}s">')
        sprite(286+i*5,70,'.ll .ll ll. ll. .ll .ll')
        add('</g>')
    box(220,90,48,6,INK)
    box(220,92,46,2,'#8885ce')
    for x in range(223,266,5):
        box(x,90,3,2,'#c5ccff')
    for i,x in enumerate((234,251)):
        add(f'<g class="tap" style="animation-delay:-{i*.32}s">')
        sprite(x,84,'..kkkk.. .kyyyyk. kywwwyyk kwwkwkwk .kkkkkk.',2)
        add('</g>')
    # Laptop
    for j in range(14):
        box(177+j,64+2*j,49,2,INK)
    for j in range(12):
        box(180+j,66+2*j,44,2,'#757cc9' if j==0 else '#343967')
    box(190,92,53,4,INK)
    box(192,92,48,2,'#6065ae')
    sprite(201,73,'a...... .a..... ..a.... .a.aaaa a......',2)
    # Pixel letters stay aligned even on systems with different terminal fonts.
    chars = {
        '$':[4,15,20,14,5,30,4], 'w':[0,0,17,17,21,21,10],
        'h':[16,16,30,17,17,17,17], 'o':[0,0,14,17,17,17,14],
        'm':[0,0,26,21,21,17,17], 'i':[4,0,12,4,4,4,14],
        'C':[14,17,16,16,16,17,14], 'l':[12,4,4,4,4,4,14],
        'd':[1,1,15,17,17,17,15], 'A':[14,17,17,31,17,17,17],
        't':[0,8,30,8,8,9,6], 'O':[14,17,17,17,17,17,14],
        'p':[0,0,30,17,17,17,30,16,16], 's':[0,0,15,16,14,1,30],
        '·':[0,0,0,6,6], ' ':[], **FONT,
    }
    def letters(text, x, y, color):
        for i, char in enumerate(text):
            for j, bits in enumerate(chars[char]):
                for col in range(5):
                    if bits & (16 >> col):
                        box(x+i*6+col,y+j,1,1,color)

    letters('$',14,18,MINT)
    add('<g clip-path="url(#typing)">')
    letters('whoami',24,18,'#c3d2ff')
    add('</g>')
    box(62,18,5,8,MINT,'cursor')
    letters('Cloud · Automation · Ops',14,68,'#372154')
    letters('Cloud · Automation · Ops',14,67,'#e1ffff')
    add('</g></svg>')
    return '\n'.join(svg)
