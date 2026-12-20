# -*- coding: utf-8 -*-
"""私人黄历 · 渲染 + 命令行入口

用法：
    python build.py                                  # 用 config 里的默认起止，写 私人黄历.html
    python build.py --out D:/xxx/私人黄历.html
    python build.py --start 2027-01-01 --end 2027-03-31
    python build.py --today 2027-02-04               # 指定「今天」高亮哪张卡（默认系统当天）
    python build.py --check                          # 只校验，不写文件
"""

import argparse
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config as C  # noqa: E402
from almanac import build_rows, validate  # noqa: E402

W = ["一", "二", "三", "四", "五", "六", "日"]

# 五行配色：木绿 / 火红 / 土黄 / 金灰 / 水蓝
WX = {}
for _c in "甲乙":
    WX[_c] = "wood"
for _c in "丙丁":
    WX[_c] = "fire"
for _c in "戊己":
    WX[_c] = "earth"
for _c in "庚辛":
    WX[_c] = "metal"
for _c in "壬癸":
    WX[_c] = "water"
for _c in "寅卯":
    WX[_c] = "wood"
for _c in "巳午":
    WX[_c] = "fire"
for _c in "申酉":
    WX[_c] = "metal"
for _c in "亥子":
    WX[_c] = "water"
for _c in "辰戌丑未":
    WX[_c] = "earth"


def wx(s):
    return "".join(
        "<span class='wx w-%s'>%s</span>" % (WX[ch], ch) if ch in WX else ch
        for ch in s
    )


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#39;")


CSS = """
*{box-sizing:border-box}
body{margin:0;padding:0 0 60px;background:#f7f2e7;color:#2b2721;
 font-family:-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",serif;line-height:1.5}
.wrap{max-width:1180px;margin:0 auto;padding:26px 18px 0}
h1{font-size:20px;font-weight:600;letter-spacing:3px;margin:0 0 4px}
.sub{font-size:12.5px;color:#8a7f6d;letter-spacing:.5px}
.ms{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin:16px 0 10px}
.m{background:#fffdf7;border:1px solid #e5dcc7;border-radius:10px;padding:11px 13px}
.m .md{font-size:11.5px;color:#a8925e;letter-spacing:1px}
.m .mn{font-size:17px;font-weight:600;margin:2px 0}
.m .mt{font-size:13px;font-weight:500}
.m .mr{font-size:11.5px;color:#7a7060;margin-top:3px}
.m .mr b{color:#a0473a;font-size:15px;font-variant-numeric:tabular-nums}
.pbox{background:#fffdf7;border:1px solid #e5dcc7;border-radius:10px;padding:14px 16px;margin:8px 0 12px}
.bar{height:8px;background:#efe7d3;border-radius:4px;overflow:hidden}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#c9a35a,#a8843c);transition:width .35s}
.ptext{font-size:12.5px;color:#6b6152;margin-top:8px}.ptext b{color:#2b2721;font-size:15px}
.zw{display:flex;flex-wrap:wrap;gap:5px 7px;margin-top:10px}
.zs{width:30px;height:34px}
.how{font-size:12px;color:#6b6152;margin-top:12px;line-height:1.75}.how b{color:#2b2721}
h2{font-size:14px;font-weight:600;letter-spacing:1px;margin:28px 0 3px;padding-left:9px;border-left:3px solid #c9a35a}
.hn{font-size:11.5px;color:#948a76;margin:0 0 4px;padding-left:12px}
.msub{font-size:12.5px;color:#a8925e;margin:0 0 11px;padding-left:12px;letter-spacing:.5px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}
.day{background:#fffdf7;border:1px solid #e8dfca;border-radius:8px;padding:10px 11px 9px;cursor:pointer;transition:.25s;position:relative;user-select:none}
.day:hover{border-color:#c9a35a}
.day.today{border-color:#c9a35a;box-shadow:0 0 0 2px #c9a35a33}
.day.hol{background:#fbf5e2}
.day.done{opacity:.32;filter:grayscale(1)}
.day.done::after{content:"已翻";position:absolute;right:8px;top:8px;font-size:10px;color:#8a7f6d;border:1px solid #cfc5ad;border-radius:3px;padding:0 4px}
.day.key{border-color:#d9bc74;background:linear-gradient(180deg,#fffaf0,#fffdf7);box-shadow:0 1px 0 #efe3c9}
.day.key.big{border-color:#c9a35a;background:linear-gradient(180deg,#fdf4dc,#fffdf7)}
.day.key .kk{display:inline-block;font-size:10px;color:#a8843c;border:1px solid #dcc48e;border-radius:3px;padding:0 4px;margin-left:5px;vertical-align:1px}
.day.key .sl{font-size:11.5px;color:#8a6d1f;margin-top:5px;font-style:italic;letter-spacing:.3px}
.dh{display:flex;align-items:baseline;gap:6px;margin-bottom:2px}
.dd{font-size:14px;font-weight:600;font-variant-numeric:tabular-nums}
.dw{font-size:11px;color:#8a7f6d}
.gz{font-size:11px;color:#8a7f6d;margin-bottom:5px}
.gz em{font-style:normal;color:#a8925e;font-weight:600}
.wx{font-weight:700}
.w-wood{color:#2f8f4e}.w-fire{color:#c0392b}.w-earth{color:#b7791f}.w-metal{color:#8d9096}.w-water{color:#2c5fa8}
.row{display:flex;gap:5px;font-size:11.5px;margin:3px 0;align-items:flex-start}
.k{flex:0 0 auto;width:15px;height:15px;line-height:15px;text-align:center;border-radius:3px;font-size:10px;margin-top:1px}
.k.y{background:#e5efe6;color:#2f6b45}.k.j{background:#f6e5e1;color:#a0473a}
.v{flex:1;color:#3f3a31;line-height:1.75}
.v .sep{color:#cfc5ad;margin:0 3px}
.w{position:relative;border-bottom:1px dotted #c9b98f;cursor:help}
.w:hover::after{content:attr(data-tip);position:absolute;left:50%;bottom:170%;transform:translateX(-50%);
 background:#2b2721;color:#fffdf7;padding:4px 8px;border-radius:5px;font-size:11px;white-space:nowrap;z-index:40;pointer-events:none;font-weight:400}
.todo{margin-top:6px;padding-top:5px;border-top:1px dashed #e8dfca;font-size:11.5px;color:#3f3a31;line-height:1.75}
.todo b{color:#2f6b45;font-weight:600;margin-right:5px}
.todo.no{border-top:none;padding-top:0;color:#5a5147}
.todo.no b{color:#a0473a}
.why{margin-top:5px;font-size:11px;color:#98876b;line-height:1.7}
.why b{color:#8a6d1f;font-weight:600;margin-right:2px}
@media(max-width:560px){.wrap{padding:16px 10px 0}.ms{grid-template-columns:1fr}.grid{grid-template-columns:1fr;gap:8px}.day{padding:9px}.w:hover::after{display:none}}
@media print{body{background:#fff}.pbox,.how{display:none}.day{break-inside:avoid}}
"""


def card(d, r, today):
    k = C.KEY.get(d)
    cls = "day"
    if d == today:
        cls += " today"
    if r["hol"]:
        cls += " hol"
    if k:
        cls += " key"
    if d in C.BIG_DAYS:
        cls += " big"

    def tip(w):
        return esc(C.CONC.get(w, C.DEF.get(w, w)))

    yi = " <span class='sep'>·</span> ".join(
        "<span class='w' data-tip='%s'>%s</span>" % (tip(w), w) for w in r["yi"])
    ji = " <span class='sep'>·</span> ".join(
        "<span class='w' data-tip='%s'>%s</span>" % (tip(w), w) for w in r["ji"])

    can, not_ = [], []
    for w in r["yi"]:
        c = C.CONC.get(w, "")
        if c and c not in can:
            can.append(c)
    for w in r["ji"]:
        c = C.CONC.get(w, "")
        if c and c not in not_:
            not_.append(c)
    can, not_ = can[:3], not_[:3]

    todo = ""
    if can:
        todo += "<div class='todo'><b>今天可以做</b>" + "　·　".join(can) + "</div>"
    if not_:
        todo += "<div class='todo no'><b>今天先别做</b>" + "　·　".join(not_) + "</div>"

    badge = "<span class='kk'>%s</span>" % k[0] if k else ""
    sl = "<div class='sl'>%s</div>" % k[1] if k else ""

    return ("<div class='%s' data-date='%s' onclick='tog(this)'>"
            "<div class='dh'><span class='dd'>%d/%d</span>"
            "<span class='dw'>周%s</span>%s</div>"
            "<div class='gz'>%s日 · <em>%s</em> · %s · %s日</div>"
            "<div class='row'><span class='k y'>宜</span><span class='v'>%s</span></div>"
            "<div class='row'><span class='k j'>忌</span><span class='v'>%s</span></div>"
            "%s<div class='why'><b>为什么</b>　%s</div>%s</div>") % (
        cls, d.isoformat(), d.month, d.day, W[d.weekday()], badge,
        wx(r["gz"]), r["ss"], esc(r["rel"]), r["jc"],
        yi, ji, todo, esc(r["why"]), sl)


JS_TPL = """
<script>
const KEY='__KEY__';
const TOTAL=__TOTAL__;
let done=new Set();try{done=new Set(JSON.parse(localStorage.getItem(KEY)||'[]'));}catch(e){}
const PATHS=[[6,10,30,10],[18,10,18,30],[10,19,30,19],[10,19,10,30],[6,30,30,30]];
function zs(k){let s="<svg class='zs' viewBox='0 0 36 40'>";
 for(let i=0;i<5;i++){const p=PATHS[i];
  s+="<line x1='"+p[0]+"' y1='"+p[1]+"' x2='"+p[2]+"' y2='"+p[3]+"' stroke='"+(i<k?'#8a6d1f':'#e5dcc7')+"' stroke-width='3' stroke-linecap='round'/>";}
 return s+"</svg>";}
function cd(){
 const now=new Date();now.setHours(0,0,0,0);
 document.querySelectorAll('[data-cd]').forEach(el=>{
  const t=new Date(el.dataset.cd+'T00:00:00');
  const n=Math.ceil((t-now)/86400000);
  el.textContent = n>0?n:(n===0?'今天':'已过');
  if(n<=0) el.style.color='#8a7f6d';
 });
}
function apply(){
 document.querySelectorAll('.day').forEach(el=>el.classList.toggle('done',done.has(el.dataset.date)));
 const n=done.size;
 document.getElementById('cnt').textContent=n;
 document.getElementById('bar').style.width=(n/TOTAL*100)+'%';
 let h="";const tot=Math.ceil(TOTAL/5);
 for(let i=0;i<tot;i++){h+=zs(Math.max(0,Math.min(5,n-i*5)));}
 document.getElementById('zw').innerHTML=h;
}
function tog(el){
 const ds=el.dataset.date;
 if(done.has(ds))done.delete(ds);else done.add(ds);
 try{localStorage.setItem(KEY,JSON.stringify([...done]));}catch(e){}
 apply();
}
cd();apply();
</script>"""


def render(rows, start, end, today):
    total = len(rows)
    key = ("my_almanac_v3" if (start == C.START and end == C.END)
           else "my_almanac_v3_%s_%s" % (start.strftime("%Y%m%d"), end.strftime("%Y%m%d")))

    out = []
    out.append("<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
               "<meta name='viewport' content='width=device-width,initial-scale=1'>")
    out.append("<title>%s</title>" % esc(C.TITLE))
    out.append("<style>%s</style></head><body><div class='wrap'>" % CSS)
    out.append("<h1>私人黄历</h1>")
    sub = " · ".join(wx(p) for p in C.PILLARS)
    sub += "　｜　%s　｜　%s" % (esc(C.DAY_MASTER_DESC), esc(C.DAYUN))
    out.append("<div class='sub'>%s</div>" % sub)

    # 顶部三块里程碑倒计时
    cards = []
    for md_date, md, mn, mt in C.MILESTONE_CARDS:
        cards.append(
            "<div class='m'><div class='md'>%s</div><div class='mn'>%s</div>"
            "<div class='mt'>%s</div><div class='mr'>还有 <b data-cd='%s'></b> 天</div></div>"
            % (esc(md), esc(mn), esc(mt), md_date.isoformat()))
    out.append("<div class='ms'>%s</div>" % "".join(cards))

    out.append("<div class='pbox'><div class='bar'><i id='bar'></i></div>"
               "<div class='ptext'>已翻 <b id='cnt'>0</b> / %d 天　—　点一下卡片，就算过完一天</div>"
               "<div class='zw' id='zw'></div></div>" % total)

    out.append("<div class='how'><b>怎么读</b>　① <b>宜/忌</b> 全按你的四柱推，不抄通书；"
               "② 鼠标停在词上＝白话动作；③ 日柱后：十神 → 日支与四柱的关系 → 建除；"
               "④ 金边卡＝节点日；⑤ 点卡片＝翻过去，正字多一笔。</div>")

    cur = None
    for d, r in rows:
        if r["mname"] != cur:
            if cur is not None:
                out.append("</div>")
            cur = r["mname"]
            out.append("<h2>%s 月 · %s</h2>" % (r["mname"], r["mlv"]))
            out.append("<div class='hn'>%s</div>" % esc(r["mprof"]))
            out.append("<div class='msub'>%s</div><div class='grid'>" % esc(r["mslogan"]))
        out.append(card(d, r, today))
    out.append("</div>")

    out.append(JS_TPL.replace("__KEY__", key).replace("__TOTAL__", str(total)))
    out.append("</div></body></html>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="私人黄历生成器")
    ap.add_argument("--start", help="起始日期 YYYY-MM-DD（默认取 config.START）")
    ap.add_argument("--end", help="结束日期 YYYY-MM-DD（默认取 config.END）")
    ap.add_argument("--today", help="把哪一天标成「今天」（默认系统当天）")
    ap.add_argument("--out", default="私人黄历.html", help="输出 HTML 路径")
    ap.add_argument("--check", action="store_true", help="只校验，不写文件")
    args = ap.parse_args()

    def parse(s, fallback):
        return dt.date.fromisoformat(s) if s else fallback

    start = parse(args.start, C.START)
    end = parse(args.end, C.END)
    today = parse(args.today, dt.date.today())

    if end < start:
        print("错误：end 早于 start")
        sys.exit(1)

    rows = build_rows(start, end)
    probs = validate(rows)

    if args.check:
        print("天数：%d　问题：%d" % (len(rows), len(probs)))
        for p in probs:
            print("  ", p)
        sys.exit(1 if probs else 0)

    html = render(rows, start, end, today)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print("已生成：%s" % out_path)
    print("范围：%s ~ %s　共 %d 天" % (start, end, len(rows)))
    print("今日高亮：%s" % today)
    print("校验：%s" % ("通过" if not probs else "发现 %d 个问题" % len(probs)))
    for p in probs[:10]:
        print("  ", p)


if __name__ == "__main__":
    main()
