/* Payoff calculator. The Component class is taken unchanged from the design files;
   js/dc-lite.js renders its template (the <template> inside [data-payoff-calculator]). */
(function () {
'use strict';
class Component extends DCLogic {
defLegs() {
return [
{id: 1, type: 'CE', side: 'SELL', strike: '6900', prem: '18', qty: '1'},
{id: 2, type: 'PE', side: 'SELL', strike: '6700', prem: '20', qty: '1'}
];
}
fmt(n) {
if (!isFinite(n)) return '-';
return (Math.round(n * 100) / 100).toLocaleString('en-US', {maximumFractionDigits: 2});
}
compute(spotStr, legs) {
const spot = parseFloat(spotStr);
if (!(spot > 0)) return {error: 'Enter a valid spot price greater than zero.'};
const L = [];
for (let i = 0; i < legs.length; i++) {
const l = legs[i];
const k = parseFloat(l.strike), p = parseFloat(l.prem), q = parseFloat(l.qty);
if (!(k > 0) || !(p >= 0) || !(q > 0)) return {error: 'Check the strike, premium and quantity for leg ' + (i + 1) + '.'};
L.push({t: l.type, sg: l.side === 'BUY' ? 1 : -1, k: k, p: p, q: q});
}
const pay = (S) => {
let a = 0;
L.forEach((l) => {
const iv = l.t === 'CE' ? Math.max(S - l.k, 0) : Math.max(l.k - S, 0);
a += l.sg * (iv - l.p) * l.q;
});
return a;
};
const ks = Array.from(new Set(L.map((l) => l.k))).sort((a, b) => a - b);
const pts = [0].concat(ks);
const vals = pts.map(pay);
let su = 0;
L.forEach((l) => { if (l.t === 'CE') su += l.sg * l.q; });
const maxP = su > 1e-9 ? 'Unlimited' : this.fmt(Math.max.apply(null, vals));
const maxL = su < -1e-9 ? 'Unlimited' : this.fmt(Math.min.apply(null, vals));
const be = [];
const add = (x) => { if (x > 0 && isFinite(x) && !be.some((b) => Math.abs(b - x) < 1e-6)) be.push(x); };
for (let i = 0; i < pts.length - 1; i++) {
const v0 = vals[i], v1 = vals[i + 1];
if (Math.abs(v0) < 1e-9) add(pts[i]);
if (v0 * v1 < 0) add(pts[i] - v0 * (pts[i + 1] - pts[i]) / (v1 - v0));
}
const last = vals.length - 1;
if (Math.abs(vals[last]) < 1e-9) add(pts[last]);
if (Math.abs(su) > 1e-9) { const x = pts[last] - vals[last] / su; if (x > pts[last] + 1e-9) add(x); }
be.sort((a, b) => a - b);
let net = 0;
L.forEach((l) => { net += -l.sg * l.p * l.q; });
const kmin = ks[0], kmax = ks[ks.length - 1];
const pad = Math.max(spot * 0.05, (kmax - kmin) * 0.35, 1);
const lo = Math.max(0, Math.min(spot, kmin) - pad);
const hi = Math.max(spot, kmax) + pad;
const N = 160;
const xs = [], ys = [];
for (let i = 0; i <= N; i++) { const x = lo + (hi - lo) * i / N; xs.push(x); ys.push(pay(x)); }
let ymin = Math.min(0, Math.min.apply(null, ys)), ymax = Math.max(0, Math.max.apply(null, ys));
if (ymax - ymin < 1e-9) { ymax = 1; ymin = -1; }
const yp = (ymax - ymin) * 0.12;
ymin -= yp; ymax += yp;
const W = 640, H = 360, ml = 64, mr = 20, mt = 18, mb = 40;
const X = (x) => ml + (x - lo) / (hi - lo) * (W - ml - mr);
const Y = (y) => mt + (ymax - y) / (ymax - ymin) * (H - mt - mb);
const r1 = (n) => Math.round(n * 10) / 10;
const line = xs.map((x, i) => r1(X(x)) + ',' + r1(Y(ys[i]))).join(' ');
const z = r1(Y(0));
const poly = (f) => xs.map((x, i) => r1(X(x)) + ',' + r1(Y(f(ys[i])))).join(' ') + ' ' + r1(X(hi)) + ',' + z + ' ' + r1(X(lo)) + ',' + z;
const xticks = [];
for (let i = 0; i <= 4; i++) { const v = lo + (hi - lo) * i / 4; xticks.push({label: Math.round(v).toLocaleString('en-US'), style: 'left:' + (X(v) / W * 100) + '%;top:' + ((H - mb + 8) / H * 100) + '%'}); }
const yticks = [];
for (let i = 0; i <= 4; i++) {
const v = ymin + (ymax - ymin) * i / 4;
yticks.push({label: this.fmt(v), gridStyle: 'left:' + (ml / W * 100) + '%;right:' + (mr / W * 100) + '%;top:' + (Y(v) / H * 100) + '%', labelStyle: 'right:' + (100 - (ml - 8) / W * 100) + '%;top:' + (Y(v) / H * 100) + '%'});
}
const markers = L.map((l, i) => ({
lineStyle: 'left:' + (X(l.k) / W * 100) + '%;top:' + (mt / H * 100) + '%;bottom:' + (mb / H * 100) + '%',
tagStyle: 'left:' + (X(l.k) / W * 100) + '%;top:' + ((mt + 2 + (i % 2) * 16) / H * 100) + '%',
label: (l.sg > 0 ? 'Buy ' : 'Sell ') + l.t + ' ' + l.k
}));
return {
ok: true, line: line, zeroY: z, ml: ml, xr: W - mr,
profitPoly: poly((v) => Math.max(v, 0)), lossPoly: poly((v) => Math.min(v, 0)),
spotX: r1(X(spot)), spotStyle: 'left:' + (X(spot) / W * 100) + '%;top:' + ((H - mb + 24) / H * 100) + '%',
xticks: xticks, yticks: yticks, markers: markers,
maxProfit: maxP, maxLoss: maxL,
breakeven: be.length ? be.map((b) => this.fmt(b)).join(' and ') : 'None',
net: (net >= 0 ? 'Net credit ' : 'Net debit ') + this.fmt(Math.abs(net)),
atSpot: this.fmt(pay(spot)),
atSpotPos: pay(spot) >= 0
};
}
renderVals() {
const S = this.state || {};
const spot = S.spot !== undefined ? S.spot : '6800';
const legs = S.legs || this.defLegs();
const applied = S.applied || {spot: '6800', legs: this.defLegs()};
const res = this.compute(applied.spot, applied.legs);
const setLeg = (i, k, v) => {
const cur = (this.state && this.state.legs) || this.defLegs();
this.setState({legs: cur.map((x, j) => (j === i ? Object.assign({}, x, {[k]: v}) : x))});
};
const legItems = legs.map((l, i) => ({
id: l.id, n: i + 1, type: l.type, side: l.side, strike: l.strike, prem: l.prem, qty: l.qty,
onType: (e) => setLeg(i, 'type', e.target.value),
onSide: (e) => setLeg(i, 'side', e.target.value),
onStrike: (e) => setLeg(i, 'strike', e.target.value),
onPrem: (e) => setLeg(i, 'prem', e.target.value),
onQty: (e) => setLeg(i, 'qty', e.target.value),
onRemove: () => {
const cur = (this.state && this.state.legs) || this.defLegs();
if (cur.length > 1) this.setState({legs: cur.filter((x, j) => j !== i)});
}
}));
return {
accent: this.props.accent || '#0F766E',
calc: Object.assign({}, res, {
hasError: !!res.error, error: res.error || '',
spot: spot, legs: legItems, canAdd: legs.length < 4, canRemove: legs.length > 1,
onSpot: (e) => this.setState({spot: e.target.value}),
onAdd: () => {
const cur = (this.state && this.state.legs) || this.defLegs();
if (cur.length < 4) this.setState({legs: cur.concat([{id: Date.now(), type: 'CE', side: 'BUY', strike: '', prem: '', qty: '1'}])});
},
onCalc: () => this.setState({applied: {spot: spot, legs: legs.map((x) => Object.assign({}, x))}}),
onReset: () => this.setState({spot: '6800', legs: this.defLegs(), applied: null})
})
};
}
}

DCLite.mountAll('[data-payoff-calculator]', Component);
})();
