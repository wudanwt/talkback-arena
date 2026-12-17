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

const {emptyActivity,recordPractice,dailyScenario,streak,beginArena,advanceArena,achievements,safeReport,restoreActivity}=require(process.argv[2]);
const pool=JSON.parse(fs.readFileSync('content/scenarios.json'));
const day='2026-12-17';const daily=dailyScenario(pool,day);
assert.equal(daily.id,dailyScenario([...pool].reverse(),day).id);
assert.notEqual(daily.id,dailyScenario(pool,'2026-12-18').id);
let game=begin(daily);for(let i=0;i<daily.maxTurns;i++)game=resolve({...game,phase:'busy'},demoTurn(game,'明确条件'));
let activity=recordPractice(emptyActivity(),game,day,daily.id);
activity=recordPractice(activity,game,day,daily.id);
assert.equal(activity.dailyDone.length,1);assert.equal(streak(activity,day),1);
activity=recordPractice(activity,game,'2026-12-18');
assert.equal(streak(activity,'2026-12-18'),2);assert.equal(streak(activity,'2026-12-20'),0);
assert.equal(recordPractice(activity,g,day).days.length,2);
assert.equal(restoreActivity({days:['2026-02-30',day,day]}).days.length,1);
assert(!safeReport(game).includes(game.history[0].text));assert(safeReport(game).includes('非AI'));assert.throws(()=>safeReport(g));
let arena=beginArena(pool,'test');assert.equal(new Set(arena.ids).size,pool.length);
const first=pool.find(s=>s.id===arena.ids[0]);let aGame=begin(first);for(let i=0;i<first.maxTurns;i++)aGame=resolve({...aGame,phase:'busy'},demoTurn(aGame,'明确条件'));
arena=advanceArena(arena,aGame);assert.equal(arena.completed,1);assert.equal(advanceArena(arena,aGame).completed,1);
assert.equal(achievements(emptyProgress(),activity,day).length,8);
