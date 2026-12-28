// change-only lines -> whole objects. [0,x] = take x; [1,{key:change},[gone keys]] = object; [2,{index:change}] = list.
export function patch(old,d){
  if(d[0]===0)return d[1];
  if(d[0]===1){const o={...old};for(const k of d[2])delete o[k];for(const k in d[1])o[k]=patch(o[k],d[1][k]);return o;}
  const a=old.slice();for(const i in d[1])a[i]=patch(a[i],d[1][i]);return a;
}
