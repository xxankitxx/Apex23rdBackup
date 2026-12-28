'use strict';
// Audit 213 (score): the new words of the six-row score, as the installed model writes them.
global.window={};require('D:/ApexOptions/apex/static/insight-model.js');const E=window.ApexEvidence;
const a={pending:false,counter:false,rows:[{quality:1,setup:{v:1,state:'confirmed',ce:25350,pe:25400}}]};
console.log('AVWAP setup, small line :',E.setupNote(a));
const b=E.assess({anchor:{quality:1,value:60},stocks:{quality:.94,value:31},flow:{quality:1,value:31.6},position:{quality:.95,value:9.3},structure:{quality:.3,value:3.5},sellers:{quality:1,value:0}},true,true);
console.log('four badges             :',JSON.stringify(E.dials({...b,side:'CE',strike:25400,qty:520,bidQty:600}).map(d=>d.k+': '+d.text)));
console.log('sentence under the score:',E.supportText(b));
console.log('title word for Mixed    :',E.directionWord({...b,direction:'open',net:12,coverage:80}),'|',E.directionWord({...b,direction:'for'}),'|',E.directionWord({...b,direction:'against'}));
console.log('title word 25 Dec       :',E.gradeWord('Mixed'));
