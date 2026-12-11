// Update the existing Wokwi drawing to match the firmware's GPIO and polarity.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const file = path.join(root, 'diagram.json');
const backup = path.join(root, 'anh-bao-cao', 'so-do', 'diagram_truoc_doi_chieu.json');
fs.mkdirSync(path.dirname(backup), {recursive:true});
if (!fs.existsSync(backup)) fs.copyFileSync(file, backup);
const d = JSON.parse(fs.readFileSync(backup, 'utf8'));
const board = d.parts.find(p => p.id === 'esp');
board.type = 'wokwi-esp32-devkit-v1';
d.parts = d.parts.filter(p => !['relay1','vcc1'].includes(p.id));
Object.assign(d.parts.find(p => p.id === 'led_alarm').attrs, {color:'red',label:'DO / GPIO32 / LOW = ON'});
Object.assign(d.parts.find(p => p.id === 'led_armed').attrs, {label:'XANH / GPIO33 / CUA MO'});
d.parts.push({type:'wokwi-slide-switch',id:'sw_arm',top:20,left:-270,attrs:{value:'1',label:'ARM (LOW) / DISARM'}});
d.connections = d.connections.filter(c => !c.slice(0,2).some(s => /^(relay1|vcc1):/.test(s)));
const mapPort = s => s.replace(/^esp:TX$/, 'esp:TX0').replace(/^esp:RX$/, 'esp:RX0').replace(/^esp:5V$/, 'esp:VIN').replace(/^esp:GND\.3$/, 'esp:GND.2').replace(/^esp:(\d+)$/, 'esp:D$1');
d.connections = d.connections.map(c => {
  c[0]=mapPort(c[0]); c[1]=mapPort(c[1]);
  if (c[0]==='esp:D2' && c[1]==='r_alarm:1') c[0]='esp:3V3';
  if (c[0]==='esp:D4' && c[1]==='r_armed:1') c[0]='esp:3V3';
  if (c[0]==='led_alarm:C' && c[1]==='bb1:bn.5') {c[1]='esp:D32'; c[2]='red'; c[3]=['v20','h-440'];}
  if (c[0]==='led_armed:C' && c[1]==='bb1:bn.9') {c[1]='esp:D33'; c[2]='green'; c[3]=['v35','h-470'];}
  return c;
});
d.connections.push(['esp:VIN','servo1:V+','red',['h-20','v520']],['esp:D26','sw_arm:2','purple',['v80']],['sw_arm:1','bb1:bn.10','black',['v-30']]);
d.connections.push(['bb1:bn.1','bb1:tn.1','black',['h-30']]);
fs.writeFileSync(file,JSON.stringify(d,null,2)+'\n');
fs.copyFileSync(file,path.join(root,'anh-bao-cao','so-do','diagram_da_doi_chieu.json'));
console.log('Updated diagram.json; LEDs use a simplified current-sink circuit equivalent to active-LOW PNP logic.');
