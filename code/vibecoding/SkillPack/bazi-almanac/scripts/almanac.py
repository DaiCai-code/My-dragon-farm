# -*- coding: utf-8 -*-
"""私人黄历 · 算法层

流程（每天的宜忌就是这么推出来的）：
  1  日柱：公历日 → 干支（丙申日、戊辰日……）
  2  日干 → 十神 → 第一层宜忌（今天对你这个日主是帮还是耗）
  3  日支 → 与四柱的关系（冲 / 伏吟 / 害 / 合局）→ 第二层宜忌
  4  月令 → 第三层（✕ 月只守、◎ 月放开）
  5  建除十二神 → 第四层（传统那套「建除满平定执破危成收开闭」）
  6  去重、补位、截断，并保证「宜」和「忌」里不出现同一个词

优先级：月令 > 十神 > 日支关系 > 建除
"""

import datetime as dt

import config as C

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"


def gz_of(d):
    """公历日 → 日干支。基准：1900-01-01 为甲戌日（干支序号 10）。"""
    i = (10 + (d - dt.date(1900, 1, 1)).days) % 60
    return GAN[i % 10] + ZHI[i % 12]


def month_of(d):
    for m in C.MONTHS:
        if m[2] <= d < m[3]:
            return m
    return C.MONTHS[0] if d < C.MONTHS[0][2] else C.MONTHS[-1]


def rel_of(dz):
    """日支与四柱地支的关系。返回的字符串就是 config 里 REL_Y/REL_J 的键。"""
    y = ZHI.index(C.PILLAR_ZHI["year"])
    m = ZHI.index(C.PILLAR_ZHI["month"])
    d = ZHI.index(C.PILLAR_ZHI["day"])
    h = ZHI.index(C.PILLAR_ZHI["hour"])
    if dz == (y + 6) % 12:
        return "冲年支（禄）"
    if dz == (d + 6) % 12:
        return "冲日支（申）"
    if dz == (m + 6) % 12:
        return "冲月支（丑）"
    if dz == (h + 6) % 12:
        return "冲时支（辰）"
    if dz in C.HE_SHUI:
        return "合水局（官杀）"
    if dz in C.HE_JIN:
        return "合金局（财）"
    if dz == d:
        return "日支伏吟"
    if dz == y:
        return "年支伏吟"
    if dz == m:
        return "月支伏吟"
    if dz in C.HAI_DZ:
        return "午害丑"
    return "平"


def jc_of(dz, mz):
    """建除十二神：(日支 - 月支) % 12"""
    return C.JC[(dz - mz) % 12]


def _dedup(seq):
    out = []
    for w in seq:
        if w not in out:
            out.append(w)
    return out


def build_day(d):
    """算一天的完整数据。"""
    m = month_of(d)
    mname, mlv, _ms, _me, mz, mprof, mslogan, mwhy = m
    gz = gz_of(d)
    dg = GAN.index(gz[0])
    dz = ZHI.index(gz[1])
    ss, ten = C.SS[dg]
    rel = rel_of(dz)
    jc = jc_of(dz, mz)

    is_hol = C.HOLIDAY[0] <= d <= C.HOLIDAY[1]

    # 破日：全年最「不宜」的一天，单独一条路
    if jc == "破":
        return dict(date=d, gz=gz, ss=ss, ten=ten, rel=rel, jc=jc,
                    yi=list(C.JC_Y["破"]), ji=["诸事不宜"], why=C.WHY_PO,
                    mname=mname, mlv=mlv, mprof=mprof, mslogan=mslogan, hol=is_hol)

    y1 = list(C.THEN_Y[ten])
    j1 = list(C.THEN_J[ten])
    y2 = list(C.REL_Y[rel])
    j2 = list(C.REL_J[rel])

    if mlv == "✕":
        j2 += ["开市", "诉讼"]
        y2 += ["祭祀", "祈福", "安床", "扫舍"]
    elif mlv == "◎":
        y2 += ["开市", "投递", "见贵"]
    elif mlv == "○":
        y2 += ["出行", "会亲友"]

    yi = _dedup(y1 + y2)
    blocked = set(j1) | set(j2)
    for w in C.JC_Y[jc]:
        if w not in yi and w not in blocked:
            yi.append(w)

    ji = _dedup(j1 + j2)
    for w in C.JC_J[jc]:
        if w not in ji and w not in yi:
            ji.append(w)

    # 密度补位：每天至少 7 宜 / 5 忌，接近专业黄历
    for w in C.PAD_Y:
        if len(yi) >= 7:
            break
        if w not in yi and w not in ji:
            yi.append(w)
    for w in C.PAD_J:
        if len(ji) >= 5:
            break
        if w not in ji and w not in yi:
            ji.append(w)

    # ◎ 月：传统忌「开市」压不住月令，放开投递
    if mlv == "◎":
        ji = [w for w in ji if w != "开市"]

    # 宜忌互斥 + 截断
    jset = set(ji)
    yi = [w for w in yi if w not in jset]
    yi = yi[:9]
    ji = ji[:7]
    if not yi:
        yi = ["祭祀", "安床"]

    why = C.WHY_TEN[ten] + C.WHY_REL.get(rel, "") + mwhy

    return dict(date=d, gz=gz, ss=ss, ten=ten, rel=rel, jc=jc,
                yi=yi, ji=ji, why=why,
                mname=mname, mlv=mlv, mprof=mprof, mslogan=mslogan, hol=is_hol)


def build_rows(start=None, end=None):
    start = start or C.START
    end = end or C.END
    rows, d = [], start
    while d <= end:
        rows.append((d, build_day(d)))
        d += dt.timedelta(days=1)
    return rows


def validate(rows):
    """返回问题清单（空 = 通过）。校验三件事：
       ① 宜、忌都不为空；② 同一天里宜忌没有同一个词；③ 数量在合理区间。
    """
    problems = []
    for d, r in rows:
        if not r["yi"]:
            problems.append((d, "宜为空"))
        if not r["ji"]:
            problems.append((d, "忌为空"))
        inter = set(r["yi"]) & set(r["ji"])
        if inter:
            problems.append((d, "宜忌同词：" + "、".join(sorted(inter))))
        if len(r["yi"]) > 9 or len(r["ji"]) > 7:
            problems.append((d, "数量超限 %d/%d" % (len(r["yi"]), len(r["ji"]))))
    return problems


if __name__ == "__main__":
    rows = build_rows()
    probs = validate(rows)
    print("天数：", len(rows))
    print("问题：", len(probs))
    for p in probs[:10]:
        print("  ", p)
    for d, r in rows[:2]:
        print(d, r["gz"], r["ss"], r["jc"], r["rel"])
        print("   宜", r["yi"])
        print("   忌", r["ji"])
        print("   why", r["why"])
