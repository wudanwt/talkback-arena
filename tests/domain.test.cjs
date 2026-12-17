const assert=require('node:assert/strict');
const fs=require('node:fs');
const {TRAINING,manualScenario,begin,demoTurn,resolve,award,emptyProgress}=require(process.argv[2]);
const ids=new Set(JSON.parse(fs.readFileSync('content/scenarios.json')).map(s=>s.id));
assert.equal(TRAINING.length,6);
for(const group of TRAINING){assert(group.ids.length);assert(group.ids.every(id=>ids.has(id)));}
const input={scene:'office',npcId:'boss',temperament:'calm',incident:'新增临时任务',opening:'今天完成',goal:'明确优先级',difficulty:2,useAI:false};
assert.throws(()=>manualScenario({...input,incident:'13812345678'}));
assert.throws(()=>manualScenario({...input,goal:' '}));
const scenario=manualScenario(input);
let g=begin(scenario);
for(let i=0;i<3;i++){const t=demoTurn(g,'明确优先级');assert(t.npc.includes('具体说说'));g=resolve({...g,phase:'busy'},t);}
assert.equal(g.phase,'finished');assert.equal(award(emptyProgress(),g,'2026-12-17').gain,0);
console.log('domain checks passed');
