export type Scenario = {id:string; scene:string; npcId:string; title:string; difficulty:number; opening:string; playerRole:string; facts:string[]; goals:{id:string;description:string}[]; skillHint:string; maxTurns:number};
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
 return {text,score,source:'mock',uncertainty:true,dimensions:{logic:score,counter:score,tact:score,boundary:score,expression:score,reaction:null},findFaultIndex:score,feedback:abusive?'演示规则：避免人身攻击。':clear?'演示规则：出现明确诉求的关键词，可以进一步给出具体条件。':'演示规则：尝试说明具体诉求或边界。并非真实AI评价。',npc:clear?'那你具体希望怎么安排？':'所以你打算怎么办？',expression:clear?'surprised':'annoyed'};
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
 if(g.phase!=='finished'||!g.history.length||g.outcome==='主动结束')return {progress:p,gain:0};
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
