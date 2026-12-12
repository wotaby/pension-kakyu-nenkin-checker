import json, random, subprocess, os, sys, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
SP_UP = [19340401, 19400401, 19410401, 19420401, 19430401]; SP_V = [0, 36000, 71900, 108000, 143900, 179900]
FU_UP = [19260401,19270401,19280401,19290401,19300401,19310401,19320401,19330401,19340401,19350401,19360401,19370401,19380401,19390401,19400401,19410401,19420401,19430401,19440401,19450401,19460401,19470401,19480401,19490401,19500401,19510401,19520401,19530401,19540401,19550401,19560401,19570401,19580401,19590401,19600401,19610401,19660401]
FU_V = [0,243100,236536,230216,223652,217088,210768,204204,197640,191320,184756,178192,171872,165308,158744,152424,145860,139296,132976,126412,119848,113528,106964,100400,94080,87516,80952,74632,68068,61504,55184,48760,42177,35839,29256,22673,16335,0]
MID_UP = [19470401,19480401,19490401,19500401,19510401]; MID_V = [180,192,204,216,228,0]
def tbl(up, v, x): return v[bisect.bisect_left(up, x)]
def valid(d):
    if not isinstance(d, (int, float)) or isinstance(d, bool) or d != d or d in (float('inf'), float('-inf')): return 0
    d = int(d); y, m, dd = d // 10000, d // 100 % 100, d % 100
    return d if 1900 <= y <= 2099 and 1 <= m <= 12 and 1 <= dd <= 31 else 0
def n(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool) or v != v or v in (float('inf'), float('-inf')): return 0
    return max(0, int(v // 1))
def rdiv(a, b): return (2 * a + b) // (2 * b)
def ref(p):
    sb, ob = valid(p.get('selfBirth')), valid(p.get('spouseBirth')); asof = valid(p.get('asOf')) or 20261211
    sM, mid, oM, kids = n(p.get('selfMonths')), n(p.get('selfMiddleMonths')), n(p.get('spouseMonths')), n(p.get('children'))
    basic, rem, dK, dB = n(p.get('basicMonthly')), n(p.get('remunMonthly')), n(p.get('deferKousei')), n(p.get('deferKiso'))
    fy = 20 if p.get('furikaeYears') is None else n(p.get('furikaeYears'))
    thr = tbl(MID_UP, MID_V, sb) if sb else 0
    self20 = sM >= 240 or (thr > 0 and mid >= thr); sp20 = oM >= 240
    seikei = bool(p.get('sameHousehold')) and (n(p.get('spouseRevenue')) < 8500000 or n(p.get('spouseIncome')) < 6555000 or bool(p.get('dropWithin5')))
    stop = min(basic, max(0, basic + rem - 650000) // 2); zf = basic > 0 and stop >= basic
    under = (asof < ob + 650000) if ob else False
    m65 = max(0, (ob // 10000 * 12 + ob // 100 % 100) - (sb // 10000 * 12 + sb // 100 % 100)) if (sb and ob) else 0
    sp = tbl(SP_UP, SP_V, sb) if sb else 0
    if not sb: rs = 'INVALID_SELF_BIRTH'
    elif not ob: rs = 'NO_SPOUSE'
    elif not self20: rs = 'SELF_UNDER_20YR'
    elif not seikei: rs = 'SEIKEI_NG'
    elif not under: rs = 'SPOUSE_OVER_65'
    elif sp20: rs = 'SPOUSE_OVER_20YR'
    elif p.get('spouseDisability'): rs = 'SPOUSE_DISABILITY'
    elif zf: rs = 'ZAIRO_FULL_STOP'
    else: rs = 'OK'
    sa = 243800 + sp if rs == 'OK' else 0
    ca = (min(2, kids) * 243800 + max(0, kids - 2) * 81300) if (sb and self20 and seikei and not zf) else 0
    nd = rdiv(sa * m65, 12); wd = rdiv(sa * max(0, m65 - dK), 12)
    fa = tbl(FU_UP, FU_V, ob) if (ob and not sp20 and self20 and seikei) else 0
    return dict(self_20yr=self20, spouse_20yr=sp20, seikei_ok=seikei, zairo_stop=stop, zairo_full_stop=zf, spouse_under65=under,
        months_to_spouse65=m65, special_addition=sp, spouse_reason=rs, spouse_kakyu_annual=sa, children_kakyu_annual=ca,
        kakyu_total_annual=sa + ca, kakyu_total_no_defer=nd, kakyu_total_with_defer=wd, kakyu_lost_by_defer=nd - wd,
        furikae_annual=fa, furikae_total=rdiv(fa * max(0, fy * 12 - dB), 12))
def run_js(cases):
    r = subprocess.run(['node', os.path.join(HERE, 'calc_cli.js')], input=json.dumps(cases), capture_output=True, text=True, check=True)
    return json.loads(r.stdout)
def base(**k):
    p = dict(selfBirth=19600501, spouseBirth=19650501, selfMonths=480, selfMiddleMonths=0, spouseMonths=120, spouseDisability=False,
        sameHousehold=True, spouseRevenue=1300000, spouseIncome=0, dropWithin5=False, children=0, basicMonthly=0, remunMonthly=0,
        deferKousei=0, deferKiso=0, furikaeYears=20, asOf=20261211)
    p.update(k); return p
total = fail = 0
def check(name, cond, info=''):
    global total, fail
    total += 1
    if not cond: fail += 1; print('FAIL', name, info)
# Design-doc cases T01-T08 (expected values per design doc section 7)
T = [
 ('T01', base(deferKousei=0), dict(spouse_kakyu_annual=423700, kakyu_total_no_defer=2118500, furikae_annual=16335, furikae_total=326700)),
 ('T02a', base(spouseBirth=19660402, spouseMonths=240), dict(spouse_kakyu_annual=0, spouse_reason='SPOUSE_OVER_20YR', furikae_annual=0)),
 ('T02b', base(spouseBirth=19660402, spouseMonths=239), dict(spouse_kakyu_annual=423700, furikae_annual=0)),
 ('T03', base(deferKousei=60), dict(kakyu_lost_by_defer=2118500, kakyu_total_with_defer=0)),
 ('T04', base(spouseMonths=240, children=3), dict(spouse_kakyu_annual=0, children_kakyu_annual=568900)),
 ('T05a', base(basicMonthly=150000, remunMonthly=650000), dict(zairo_stop=75000, zairo_full_stop=False, spouse_kakyu_annual=423700)),
 ('T05b', base(basicMonthly=150000, remunMonthly=850000), dict(zairo_stop=150000, zairo_full_stop=True, spouse_kakyu_annual=0, spouse_reason='ZAIRO_FULL_STOP')),
 ('T06', base(spouseRevenue=9000000, spouseIncome=7000000), dict(spouse_kakyu_annual=0, furikae_annual=0, spouse_reason='SEIKEI_NG')),
 ('T07a', base(selfBirth=19430401), dict(spouse_kakyu_annual=387700, special_addition=143900)),
 ('T07b', base(selfBirth=19430402), dict(spouse_kakyu_annual=423700, special_addition=179900)),
 ('T07c', base(spouseBirth=19660401), dict(furikae_annual=16335)),
 ('T07d', base(spouseBirth=19660402), dict(furikae_annual=0)),
 ('T08', base(selfBirth=19500501, selfMonths=228, selfMiddleMonths=228, spouseBirth=19560101), dict(self_20yr=True, spouse_kakyu_annual=0, spouse_reason='SPOUSE_OVER_65', furikae_annual=55184)),
 ('T08b-mid-short', base(selfBirth=19500501, selfMonths=100, selfMiddleMonths=215, spouseBirth=19560101), dict(self_20yr=False, furikae_annual=0)),
]
res = run_js([t[1] for t in T])
for (nm, p, exp), r in zip(T, res):
    for k, v in exp.items(): check(nm + ':' + k, r[k] == v, (r[k], v))
# Boundary dates (all special/furikae/middle table edges +/-1 day)
dates = []
for u in set(SP_UP + FU_UP + MID_UP):
    dates += [u - 1 if u % 100 > 1 else u, u, u + 1]
bc = []
for d in dates:
    bc.append(base(selfBirth=d, selfMonths=240)); bc.append(base(spouseBirth=d)); bc.append(base(selfBirth=d, selfMonths=0, selfMiddleMonths=228))
for p, r in zip(bc, run_js(bc)):
    e = ref(p)
    for k in e: check('bnd %s %s' % (k, (p['selfBirth'], p['spouseBirth'])), r[k] == e[k], (r[k], e[k]))
# 20-year / zairo threshold boundaries
tb = [base(spouseMonths=m) for m in (0, 239, 240, 241)] + [base(selfMonths=m) for m in (0, 239, 240)] + \
     [base(basicMonthly=b, remunMonthly=r) for b in (1, 100000, 300000) for r in (0, 349999, 350000, 350001, 1200000)]
for p, r in zip(tb, run_js(tb)):
    e = ref(p)
    for k in e: check('thr %s' % k, r[k] == e[k], (p, r[k], e[k]))
# Random
rnd = random.Random(20261211)
cases = []
for _ in range(1500):
    cases.append(base(selfBirth=rnd.choice([rnd.randint(19300101, 19700101), 19430401, 19430402]), spouseBirth=rnd.choice([0, rnd.randint(19250101, 19800101)]),
        selfMonths=rnd.randint(0, 540), selfMiddleMonths=rnd.randint(0, 300), spouseMonths=rnd.randint(0, 540), spouseDisability=rnd.random() < .1,
        sameHousehold=rnd.random() < .9, spouseRevenue=rnd.randint(0, 12000000), spouseIncome=rnd.randint(0, 10000000), dropWithin5=rnd.random() < .2,
        children=rnd.randint(0, 6), basicMonthly=rnd.choice([0, rnd.randint(0, 400000)]), remunMonthly=rnd.randint(0, 1000000),
        deferKousei=rnd.randint(0, 120), deferKiso=rnd.randint(0, 120), furikaeYears=rnd.randint(0, 40)))
for p, r in zip(cases, run_js(cases)):
    e = ref(p)
    for k in e: check('rand %s' % k, r[k] == e[k], (p, r[k], e[k]))
# Invalid inputs -> no NaN / no crash
bad = [dict(selfBirth='abc', spouseMonths=None, children='x'), dict(selfMonths=-5, deferKousei=-3, basicMonthly=-1), {}, dict(selfBirth=20261331, spouseBirth=99999999)]
for r in run_js(bad):
    check('no NaN', all(isinstance(v, (int, bool, str)) for v in r.values()), r)
print('TOTAL=%d FAIL=%d' % (total, fail)); sys.exit(1 if fail else 0)
