export type Scenario = {id:string; scene:string; npcId:string; title:string; difficulty:number; opening:string; playerRole:string; facts:string[]; goals:{id:string;description:string}[]; skillHint:string; maxTurns:number;custom?:boolean;temperament?:'calm'|'pushy'|'indirect';source?:'manual'|'ai-assisted'};
export type NPC = {id:string;name:string;color:string;tactic:string};
export type Profile={name:string;avatar:string;identity:string};
export type Dimension='logic'|'counter'|'tact'|'boundary'|'expression'|'reaction';
export const DIMENSIONS:Record<Dimension,string>={logic:'逻辑',counter:'有效反击',tact:'分寸',boundary:'边界',expression:'表达',reaction:'反应'};
export type Turn={text:string;score:number|null;feedback:string;npc:string;expression:string;dimensions?:Record<Dimension,number|null>;evidence?:{dimension:Dimension;quote:string;reason:string}[];tactics?:{tag:string;quote:string}[];skills?:{id:string;quote:string}[];alternatives?:{style:string;text:string}[];findFaultIndex?:number;risk?:string;uncertainty?:boolean;source?:'ai'|'mock'};
export type RemoteState={stance:number;relationship:number;goals:Record<string,string>;finished:boolean;outcome:string|null};
export type Game={scenario:Scenario;round:number;phase:'player'|'busy'|'finished';npc:string;history:Turn[];mode:'demo'|'remote';sessionId?:string;revision:number;stance:number;relationship:number;outcome?:string};
export function begin(s:Scenario,mode:Game['mode']='demo'):Game {
 return {scenario:s,round:1,phase:'player',npc:s.opening,history:[],mode,revision:0,stance:50,relationship:70};
}
export function demoTurn(g:Game,text:string):Turn {
 const clear=/明确|请问|可以|希望|需要|不方便|不愿|不同意|不接受|不喝|不能|优先|分工|边界|事实|拒绝|不借|不行|不想/.test(text);
 const abusive=/滚开|废物|傻逼|去死/.test(text);
 const score=abusive?25:clear?78:55;
 return {text,score,source:'mock',uncertainty:true,dimensions:{logic:score,counter:score,tact:score,boundary:score,expression:score,reaction:null},findFaultIndex:score,feedback:abusive?'演示规则：避免人身攻击。':clear?'演示规则：出现明确诉求的关键词，可以进一步给出具体条件。':'演示规则：尝试说明具体诉求或边界。并非真实AI评价。',npc:g.scenario.custom&&g.scenario.temperament?{calm:'我听到了，你能具体说说你的考虑吗？',pushy:'那你能不能明确告诉我，你准备怎么处理？',indirect:'你的意思是，这件事还有别的安排吗？'}[g.scenario.temperament]:clear?'那你具体希望怎么安排？':'所以你打算怎么办？',expression:clear?'surprised':'annoyed'};
}
export function resolve(g:Game,t:Turn,finished?:boolean,remote?:RemoteState):Game {
 if(g.phase!=='busy')throw Error('INVALID_PHASE');
 const history=[...g.history,t];const end=finished??g.round>=g.scenario.maxTurns;
 return {...g,history,round:end?g.round:g.round+1,revision:g.revision+1,npc:t.npc,phase:end?'finished':'player',stance:remote?.stance??g.stance,relationship:remote?.relationship??g.relationship,outcome:end?(remote?.outcome||'完成模拟'):undefined};
}
export function average(g:Game):number|null {
 const a=g.history.filter(t=>t.score!==null).map(t=>t.score as number);return a.length?Math.round(a.reduce((x,y)=>x+y,0)/a.length):null;
}

export function dimensionAverage(g:Game,key:Dimension):number|null{const scores=g.history.map(t=>t.dimensions?.[key]).filter((x):x is number=>typeof x==='number');return scores.length?Math.round(scores.reduce((a,b)=>a+b,0)/scores.length):null;}
export type Progress={xp:number;completed:string[];skillScenes:Record<string,string[]>;dailyDate:string;dailyCount:number};
export function emptyProgress():Progress{return {xp:0,completed:[],skillScenes:{},dailyDate:'',dailyCount:0};}
export function levelOf(xp:number){let level=1;let rest=Math.max(0,xp);while(rest>=100+50*(level-1)){rest-=100+50*(level-1);level++;}return {level,rest,next:100+50*(level-1)};}
export function award(p:Progress,g:Game,day:string):{progress:Progress;gain:number}{
 if(g.scenario.custom||g.phase!=='finished'||!g.history.length||g.outcome==='主动结束')return {progress:p,gain:0};
 const dailyCount=p.dailyDate===day?p.dailyCount:0;
 const next:Progress={xp:p.xp,completed:[...p.completed],skillScenes:{...p.skillScenes},dailyDate:day,dailyCount};
 // A previously simulated stage can later provide genuine AI skill evidence.
 for(const t of g.history){
  if(t.source!=='ai'||t.uncertainty||t.risk==='high')continue;
  for(const skill of t.skills||[]){
   if(!/^skill_[1-9]$/.test(skill.id)||!skill.quote||!t.text.includes(skill.quote))continue;
   const scenes=next.skillScenes[skill.id]||[];
   if(!scenes.includes(g.scenario.id))next.skillScenes[skill.id]=[...scenes,g.scenario.id];
  }
 }
 if(p.completed.includes(g.scenario.id)||dailyCount>=10)return {progress:next,gain:0};
 next.completed.push(g.scenario.id);next.dailyCount++;
 const gain=20+(g.outcome==='目标达成'?40:0);next.xp+=gain;
 return {progress:next,gain};
}

export const TRAINING=[{name:'坚定拒绝',ids:['family_01','family_05','social_01','social_03','social_07']},{name:'职场边界',ids:['office_01','office_04','office_07','office_09','office_10']},{name:'逻辑反问',ids:['office_02','office_06','social_04','social_08']},{name:'关系与分寸',ids:['family_03','family_07','family_09','social_02','social_06']},{name:'证据与谈判',ids:['office_03','office_05','office_08','social_05']},{name:'高压组合挑战',ids:['office_10','family_10','social_10']}];
export type DraftInput={scene:string;npcId:string;temperament:'calm'|'pushy'|'indirect';incident:string;opening:string;goal:string;difficulty:number;useAI:boolean};
export function manualScenario(v:DraftInput):Scenario{const fields=[v.incident,v.opening,v.goal].map(s=>s.trim());if(!fields.every(Boolean)||fields[0].length>500||fields[1].length>220||fields[2].length>100)throw Error('请填写匿名背景、开场台词和目标');if(fields.some(s=>/[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|1[3-9]\d{9}|\d{17}[\dXx]/.test(s)))throw Error('请删除联系方式或证件号码');return {id:'custom_local',scene:v.scene,npcId:v.npcId,temperament:v.temperament,title:'我的专属演练',difficulty:v.difficulty,opening:fields[1],facts:[fields[0]],goals:[{id:'g1',description:fields[2]}],playerRole:'自定义情景角色',skillHint:'明确合理诉求，允许拒绝或结束',maxTurns:v.difficulty>=4?5:3,custom:true,source:'manual'};}

export type Activity={days:string[];dailyDone:string[];arenaBest:number;arenaRuns:number};
export function emptyActivity():Activity{return {days:[],dailyDone:[],arenaBest:0,arenaRuns:0};}
export function utcDay(date=new Date()):string{return date.toISOString().slice(0,10);}
function validDay(s:unknown):s is string{if(typeof s!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(s))return false;const d=new Date(s+'T00:00:00Z');return Number.isFinite(d.getTime())&&utcDay(d)===s;}
export function restoreActivity(raw:unknown):Activity{const v=raw as Partial<Activity>|null;const clean=(a:unknown)=>Array.isArray(a)?Array.from(new Set(a.filter(validDay))).sort().slice(-366):[];const int=(x:unknown)=>typeof x==='number'&&Number.isSafeInteger(x)&&x>=0?x:0;return {days:clean(v?.days),dailyDone:clean(v?.dailyDone),arenaBest:int(v?.arenaBest),arenaRuns:int(v?.arenaRuns)};}
export function dailyScenario(scenarios:Scenario[],day:string):Scenario|undefined{if(!validDay(day))throw Error('invalid day');const pool=scenarios.filter(s=>!s.custom).slice().sort((a,b)=>a.id.localeCompare(b.id));if(!pool.length)return undefined;const offset=Math.floor(Date.parse(day+'T00:00:00Z')/86400000);return pool[((offset%pool.length)+pool.length)%pool.length];}
export function streak(a:Activity,day:string):number{if(!validDay(day))return 0;const days=new Set(a.days);let t=Date.parse(day+'T00:00:00Z');if(!days.has(day))t-=86400000;let n=0;while(days.has(utcDay(new Date(t)))){n++;t-=86400000;}return n;}
export function recordPractice(a:Activity,g:Game,day:string,dailyId?:string):Activity{if(g.scenario.custom||g.phase!=='finished'||!g.history.length||g.outcome==='主动结束'||!validDay(day))return a;return restoreActivity({...a,days:[...a.days,day],dailyDone:dailyId===g.scenario.id?[...a.dailyDone,day]:a.dailyDone});}
export type Arena={seed:string;index:number;completed:number;ids:string[];active:boolean};
export function beginArena(scenarios:Scenario[],seed:string):Arena{const pool=scenarios.filter(s=>!s.custom).slice().sort((a,b)=>a.difficulty-b.difficulty||a.id.localeCompare(b.id));let h=2166136261;for(const c of seed)h=Math.imul(h^c.charCodeAt(0),16777619);const ids:string[]=[];for(let difficulty=1;difficulty<=5;difficulty++){const group=pool.filter(s=>s.difficulty===difficulty);if(group.length){const offset=(h>>>0)%group.length;for(let i=0;i<group.length;i++)ids.push(group[(offset+i)%group.length].id);}}return {seed,index:0,completed:0,ids,active:ids.length>0};}
export function advanceArena(a:Arena,g:Game):Arena{if(!a.active||g.scenario.id!==a.ids[a.index]||g.phase!=='finished'||!g.history.length)return a;if(g.outcome==='主动结束')return {...a,active:false};const index=a.index+1;return {...a,index,completed:a.completed+1,active:index<a.ids.length};}
export function achievements(p:Progress,a:Activity,day:string){const s=streak(a,day),skills=Object.values(p.skillScenes).filter(x=>x.length>=3).length;return [{name:'初入江湖',value:p.completed.length,target:1},{name:'十场历练',value:p.completed.length,target:10},{name:'三日不辍',value:s,target:3},{name:'七日修炼',value:s,target:7},{name:'每日一茬',value:a.dailyDone.length,target:1},{name:'擂台新秀',value:a.arenaBest,target:3},{name:'技能有成',value:skills,target:3},{name:'百炼成才',value:p.xp,target:1000}];}
export function safeReport(g:Game):string{if(g.scenario.custom||g.phase!=='finished'||!g.history.length||g.outcome==='主动结束')throw Error('该战报不可分享');const ai=g.history.every(t=>t.source==='ai');const avg=average(g);return ['《大家一起来找茬》练习战报',ai?'AI参考评价':'规则演示（非AI）','完成 '+g.history.length+' 回合',avg===null?'综合分：未测':'综合分：'+avg,'嘴上不吃亏，做人有分寸。'].join('\n');}
