(()=>{document.querySelectorAll('details.fold').forEach(d=>d.open=/trade|before|remarks|ind|money|books|evidence/.test(d.id));
document.querySelectorAll('.fold details').forEach(d=>d.open=false);return [...document.querySelectorAll('details.fold')].map(d=>d.id+':'+Math.round(d.getBoundingClientRect().height)).join(' ')})()
