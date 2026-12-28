// test only: gives every publication a previous VIX close, as the engine of 26 Dec 10:38 sends it live (engine_main.py 4130)
(()=>{const P=JSON.parse;window.__vixHook=0;JSON.parse=function(t,r){const o=P.call(this,t,r);try{if(o&&typeof o==='object'&&'vix' in o&&'vix_prev' in o&&o.vix_prev==null){o.vix_prev=14.57;window.__vixHook++;}}catch{}return o;};})();
