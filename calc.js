(function(root){
'use strict';
var SPOUSE_BASE=243800,CHILD_1_2=243800,CHILD_3_PLUS=81300,ZAIRO=650000,DEFAULT_ASOF=20261211;
var SPECIAL=[[19340401,0],[19400401,36000],[19410401,71900],[19420401,108000],[19430401,143900]];
var SPECIAL_MAX=179900;
var FURIKAE=[[19260401,0],[19270401,243100],[19280401,236536],[19290401,230216],[19300401,223652],[19310401,217088],[19320401,210768],
[19330401,204204],[19340401,197640],[19350401,191320],[19360401,184756],[19370401,178192],
[19380401,171872],[19390401,165308],[19400401,158744],[19410401,152424],[19420401,145860],
[19430401,139296],[19440401,132976],[19450401,126412],[19460401,119848],[19470401,113528],
[19480401,106964],[19490401,100400],[19500401,94080],[19510401,87516],[19520401,80952],
[19530401,74632],[19540401,68068],[19550401,61504],[19560401,55184],[19570401,48760],
[19580401,42177],[19590401,35839],[19600401,29256],[19610401,22673],[19660401,16335]];
var MIDDLE=[[19470401,180],[19480401,192],[19490401,204],[19500401,216],[19510401,228]];
function ymd(v){
  if(typeof v!=='number'||!isFinite(v))return 0;
  v=Math.floor(v);var y=Math.floor(v/10000),m=Math.floor(v/100)%100,d=v%100;
  return(y>=1900&&y<=2099&&m>=1&&m<=12&&d>=1&&d<=31)?v:0;
}
function nn(v){return(typeof v==='number'&&isFinite(v))?Math.max(0,Math.floor(v)):0}
function rd(n,d){return Math.floor((2*n+d)/(2*d))}
function lookup(tbl,v,dflt){for(var i=0;i<tbl.length;i++){if(v<=tbl[i][0])return tbl[i][1]}return dflt}
function idx(d){return Math.floor(d/10000)*12+Math.floor(d/100)%100}
function defaults(){return{selfBirth:19600501,spouseBirth:19650501,selfMonths:480,selfMiddleMonths:0,spouseMonths:120,spouseDisability:false,
  sameHousehold:true,spouseRevenue:1300000,spouseIncome:0,dropWithin5:false,children:0,basicMonthly:0,remunMonthly:0,
  deferKousei:0,deferKiso:0,furikaeYears:20,asOf:DEFAULT_ASOF}}
function calculate(p){
  p=p||{};
  var sb=ymd(p.selfBirth),ob=ymd(p.spouseBirth),asOf=ymd(p.asOf)||DEFAULT_ASOF;
  var sM=nn(p.selfMonths),sMid=nn(p.selfMiddleMonths),oM=nn(p.spouseMonths),kids=nn(p.children);
  var basic=nn(p.basicMonthly),rem=nn(p.remunMonthly),dK=nn(p.deferKousei),dB=nn(p.deferKiso);
  var fy=(p.furikaeYears===undefined||p.furikaeYears===null)?20:nn(p.furikaeYears);
  var thr=sb?lookup(MIDDLE,sb,0):0;
  var self20=sM>=240||(thr>0&&sMid>=thr);
  var spouse20=oM>=240;
  var seikei=!!p.sameHousehold&&(nn(p.spouseRevenue)<8500000||nn(p.spouseIncome)<6555000||!!p.dropWithin5);
  var stop=Math.min(basic,Math.floor(Math.max(0,basic+rem-ZAIRO)/2));
  var zfull=basic>0&&stop>=basic;
  var under65=ob?asOf<ob+650000:false;
  var m65=(sb&&ob)?Math.max(0,idx(ob)-idx(sb)):0;
  var special=sb?lookup(SPECIAL,sb,SPECIAL_MAX):0;
  var reason='OK';
  if(!sb)reason='INVALID_SELF_BIRTH';else if(!ob)reason='NO_SPOUSE';else if(!self20)reason='SELF_UNDER_20YR';
  else if(!seikei)reason='SEIKEI_NG';else if(!under65)reason='SPOUSE_OVER_65';else if(spouse20)reason='SPOUSE_OVER_20YR';
  else if(p.spouseDisability)reason='SPOUSE_DISABILITY';else if(zfull)reason='ZAIRO_FULL_STOP';
  var spouseAnnual=reason==='OK'?SPOUSE_BASE+special:0;
  var childAnnual=(sb&&self20&&seikei&&!zfull)?Math.min(2,kids)*CHILD_1_2+Math.max(0,kids-2)*CHILD_3_PLUS:0;
  var noDefer=rd(spouseAnnual*m65,12),withDefer=rd(spouseAnnual*Math.max(0,m65-dK),12);
  var fAnnual=(ob&&!spouse20&&self20&&seikei)?lookup(FURIKAE,ob,0):0;
  var fTotal=rd(fAnnual*Math.max(0,fy*12-dB),12);
  return{self_20yr:self20,spouse_20yr:spouse20,seikei_ok:seikei,zairo_stop:stop,zairo_full_stop:zfull,spouse_under65:under65,
    months_to_spouse65:m65,special_addition:special,spouse_reason:reason,spouse_kakyu_annual:spouseAnnual,
    children_kakyu_annual:childAnnual,kakyu_total_annual:spouseAnnual+childAnnual,kakyu_total_no_defer:noDefer,
    kakyu_total_with_defer:withDefer,kakyu_lost_by_defer:noDefer-withDefer,furikae_annual:fAnnual,furikae_total:fTotal};
}
var api={calculate:calculate,defaults:defaults};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.KakyuCalc=api;
})(typeof window!=='undefined'?window:this);
