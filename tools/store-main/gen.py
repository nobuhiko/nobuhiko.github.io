T='''<!doctype html><html lang="ja"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@800&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap">
<style>
*{box-sizing:border-box}body{margin:0;width:798px;height:604px;background:radial-gradient(ellipse at 50% 20%,#22305a,#141d3a 60%,#0e1629);color:#f4efe4;font-family:'Zen Kaku Gothic New',sans-serif;position:relative;overflow:hidden}
.m{font-family:'Shippori Mincho B1',serif;font-weight:800}
.rod{position:absolute;left:239px;top:26px;width:320px;height:8px;border-radius:4px;background:linear-gradient(#d9bb80,#b8935a)}
.noren{position:absolute;left:254px;top:34px;width:290px;display:grid;grid-template-columns:repeat(3,1fr);gap:5px}
.noren i{display:block;height:118px;background:linear-gradient(90deg,#efe8d8,#faf6ec 40%,#e9e0cc);clip-path:polygon(0 0,100% 0,100% 93%,50% 100%,0 93%)}
.mon{position:absolute;left:374px;top:62px;width:50px;height:50px;border-radius:50%;background:#1b2a4a;box-shadow:inset 0 0 0 3px #1b2a4a,inset 0 0 0 5px #f4efe4;display:flex;align-items:center;justify-content:center;font-size:24px;padding-bottom:2px}
.ver{position:absolute;left:0;right:0;top:172px;text-align:center;color:#c9a86a;font-weight:700;font-size:15px;letter-spacing:.18em}
h1{position:absolute;left:0;right:0;top:196px;margin:0;text-align:center;font-size:37px;line-height:1.4;font-weight:800;letter-spacing:.02em}
.cards{position:absolute;left:44px;right:44px;top:330px;display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.c{background:#f6f0e3;color:#1b2a4a;height:132px;padding:14px 14px 0 16px;display:flex;gap:12px}
.c b{writing-mode:vertical-rl;font-size:30px;line-height:1;letter-spacing:.08em}
.c span{font-size:14.5px;line-height:1.7;font-weight:500;color:#2a2f3d;padding-top:2px}
.price{position:absolute;left:0;right:0;top:486px;display:flex;justify-content:center;align-items:baseline;gap:0}
.price div{padding:6px 26px;border-top:1px solid #4a5677;border-bottom:1px solid #4a5677;font-size:14px}
.price div+div{border-left:1px solid #4a5677}
.price b{font-size:28px;margin:0 4px 0 10px}
.foot{position:absolute;left:0;right:0;bottom:18px;display:flex;justify-content:center;align-items:center;gap:8px;font-size:13px;color:#aeb6cc}
.foot img{width:22px;height:22px;border-radius:4px}.foot .m{color:#f4efe4;font-size:17px;letter-spacing:.08em}
</style></head><body>
<div class="rod"></div><div class="noren"><i></i><i></i><i></i></div><div class="mon m">守</div>
<div class="ver">EC-CUBE %(ver)s</div>
<h1 class="m">%(h1)s</h1>
<div class="cards">%(cards)s</div>
<div class="price"><div>かんたん点検<b class="m">0</b>円</div><div>1 回の点検と直し(初回)<b class="m">50,000</b>円</div></div>
<div class="foot"><img src="icon-50x50.png"><span class="m">のれまも</span><span>for %(for)s ・ うみうしラボ</span></div>
</body></html>'''
def cards(l): return ''.join('<div class="c"><b class="m">%s</b><span>%s</span></div>'%x for x in l)
P={
'42':dict(ver='4.2 / 4.3',for_='4.2/4.3系',h1='カスタマイズした EC-CUBE を、<br>承認ひとつで最新に',cards=cards([('最新に','先にお店のコピーで確かめてから、4.3 の最新へ'),('直す','カスタマイズの中まで調べて、承認で直します'),('見張る','新しい弱点を、その日のうちに確かめます')])),
'40':dict(ver='4.0 / 4.1',for_='4.0/4.1系',h1='カスタマイズした EC-CUBE を、<br>承認ひとつで 4.1 に',cards=cards([('4.1 に','先にお店のコピーで確かめてから、4.0 を 4.1 へ'),('直す','カスタマイズの中まで調べて、承認で直します'),('見張る','新しい弱点を、その日のうちに確かめます')])),
'30':dict(ver='3.0',for_='3.0系',h1='4 系へ移れない EC-CUBE 3 系を、<br>部品の入れ替えで守る',cards=cards([('替える','修正の出ない部品を、修正を移した部品へ入れ替えます'),('直す','カスタマイズの中まで調べて、承認で直します'),('見張る','新しい弱点を、その日のうちに確かめます')])),
}
for k,v in P.items():
    v['for']=v.pop('for_'); import re as _r; open(f'main-{k}.html','w').write(_r.sub(r'%\((\w+)\)s',lambda m:v[m.group(1)],T))
