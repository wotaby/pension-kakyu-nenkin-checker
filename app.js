(function(){
'use strict';
var KEY='pension_kakyu_nenkin_checker_v1',D=KakyuCalc.defaults();
var $=function(i){return document.getElementById(i)};
var NUM=['selfMonths','selfMiddleMonths','spouseMonths','spouseRevenue','spouseIncome','children','basicMonthly','remunMonthly','deferKousei','deferKiso','furikaeYears'];
var CHK=['spouseDisability','sameHousehold','dropWithin5'],DATE=['selfBirth','spouseBirth'];
var MSG={OK:'支給対象',INVALID_SELF_BIRTH:'本人の生年月日を入力してください',NO_SPOUSE:'配偶者なし',SELF_UNDER_20YR:'本人の厚生年金が20年（240月）未満（中高齢特例も不該当）',
 SEIKEI_NG:'生計維持要件を満たしません',SPOUSE_OVER_65:'配偶者が65歳以上（加給年金は対象外・振替加算へ）',SPOUSE_OVER_20YR:'配偶者の厚生年金が20年（240月）以上のため停止',
 SPOUSE_DISABILITY:'配偶者が障害年金を受給中のため停止',ZAIRO_FULL_STOP:'在職老齢年金で老齢厚生年金が全額停止のため停止'};
function fmt(v){return Number(v).toLocaleString('ja-JP')+'円'}
function d2s(n){if(!n)return'';var s=String(n);return s.slice(0,4)+'-'+s.slice(4,6)+'-'+s.slice(6,8)}
function s2d(s){return s?Number(String(s).replace(/-/g,'')):0}
function toForm(p){
 NUM.forEach(function(k){$(k).value=p[k]});CHK.forEach(function(k){$(k).checked=!!p[k]});DATE.forEach(function(k){$(k).value=d2s(p[k])});
}
function fromForm(){
 var p={asOf:20261211};
 NUM.forEach(function(k){var v=$(k).value;p[k]=v===''?0:Number(v)});
 CHK.forEach(function(k){p[k]=$(k).checked});DATE.forEach(function(k){p[k]=s2d($(k).value)});
 return p;
}
function save(p){try{localStorage.setItem(KEY,JSON.stringify(p))}catch(e){}}
function load(){try{var s=localStorage.getItem(KEY);if(s){var p=JSON.parse(s);if(p&&typeof p.selfMonths==='number')return p}}catch(e){}return null}
function render(){
 var p=fromForm();save(p);var r=KakyuCalc.calculate(p),h='';
 var ok=r.spouse_reason==='OK';
 h+='<div class="card'+(ok?'':' warn')+'"><b>配偶者加給年金：'+fmt(r.spouse_kakyu_annual)+'／年</b><br>'+MSG[r.spouse_reason]+(ok?'（基本243,800円＋特別加算'+fmt(r.special_addition)+'）':'')+'</div>';
 h+='<div class="card"><b>子の加給年金：'+fmt(r.children_kakyu_annual)+'／年</b><br>加給年金 合計 '+fmt(r.kakyu_total_annual)+'／年</div>';
 h+='<div class="card'+(r.kakyu_lost_by_defer>0?' warn':'')+'"><b>繰下げによる加給年金の消滅額：'+fmt(r.kakyu_lost_by_defer)+'</b><br>配偶者が65歳になるまで '+r.months_to_spouse65+'か月／繰下げなし '+fmt(r.kakyu_total_no_defer)+' → 繰下げ'+Number(p.deferKousei)+'か月 '+fmt(r.kakyu_total_with_defer)+'</div>';
 h+='<div class="card"><b>振替加算：'+fmt(r.furikae_annual)+'／年（'+Number(p.furikaeYears)+'年で '+fmt(r.furikae_total)+'）</b><br>'+(r.furikae_annual>0?'配偶者が65歳以降に支給（老齢基礎年金の繰下げ待機中は停止）':'対象外（生年月日・配偶者の20年要件・生計維持要件のいずれかで不該当）')+'</div>';
 if(r.zairo_full_stop)h+='<div class="card warn"><b>在職老齢年金（基準65万円）で老齢厚生年金が全額停止 → 加給年金も全額停止</b></div>';
 h+='<table><tr><th>項目</th><th>判定</th></tr><tr><td>本人の20年要件</td><td>'+(r.self_20yr?'満たす':'満たさない')+'</td></tr><tr><td>配偶者の20年要件</td><td>'+(r.spouse_20yr?'満たす（停止）':'満たさない')+'</td></tr><tr><td>生計維持要件</td><td>'+(r.seikei_ok?'満たす':'満たさない')+'</td></tr><tr><td>在職による停止額（月額）</td><td>'+fmt(r.zairo_stop)+'</td></tr></table>';
 $('out').innerHTML=h;
}
function init(){toForm(load()||D);$('f').addEventListener('input',render);$('f').addEventListener('change',render);
 $('reset').addEventListener('click',function(){toForm(D);render()});render()}
init();
})();
