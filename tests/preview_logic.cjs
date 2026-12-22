// DOM stub tests the actual embedded script without pretending to run a browser.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(__dirname+'/../preview/ProfitIQ.html','utf8');
const elements={year:{value:'2026'},branch:{value:'0',options:[],get selectedOptions(){return [this.options.find(o=>String(o.value)===String(this.value))]},add(o){this.options.push(o)}},nav:{},page:{}};
const context=vm.createContext({document:{getElementById:id=>elements[id]},Option:function(text,value){this.text=text;this.value=value},console});
vm.runInContext(html.match(/<script>([\s\S]*)<\/script>/)[1],context);
let n=0;
for(const year of ['All','2024','2025','2026'])for(let branch=0;branch<9;branch++)for(let p=0;p<8;p++){
 elements.year.value=year;elements.branch.value=String(branch);
 vm.runInContext('current='+p+';render()',context);
 assert.equal((elements.page.innerHTML.match(/class="tile"/g)||[]).length,4);
 assert(!/NaN|undefined|Infinity/.test(elements.page.innerHTML));
 n++;
}
vm.runInContext('current=6;change=0;render()',context);const before=elements.page.innerHTML;
vm.runInContext('change=20;render()',context);assert.notEqual(before,elements.page.innerHTML);
console.log('PASS: '+n+' page/filter render combinations; scenario change; no non-finite outputs. DOM stub only, not browser visual testing.');
