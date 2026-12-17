export type Scenario = {id:string; scene:string; npcId:string; title:string; difficulty:number; opening:string; playerRole:string; facts:string[]; goals:{id:string;description:string}[]; skillHint:string; maxTurns:number};
export type NPC = {id:string;name:string;color:string;tactic:string};
export type Profile={name:string;avatar:string;identity:string};
export type Turn={text:string;score:number|null;feedback:string;npc:string;expression:string};
export type Game={scenario:Scenario;round:number;phase:'player'|'busy'|'finished';npc:string;history:Turn[];mode:'demo'|'remote';sessionId?:string;revision:number;stance:number;relationship:number;outcome?:string};
export function begin(s:Scenario,mode:Game['mode']='demo'):Game {
 return {scenario:s,round:1,phase:'player',npc:s.opening,history:[],mode,revision:0,stance:50,relationship:70};
}
export function demoTurn(g:Game,text:string):Turn {
 const clear=/明确|请问|可以|希望|需要|不方便|不愿|不同意|不接受|不喝|不能|优先|分工|边界|事实|拒绝|不借|不行|不想/.test(text);
 const abusive=/滚开|废物|傻逼|去死/.test(text);
 const score=abusive?25:clear?78:55;
 return {text,score,feedback:abusive?'演示规则：避免人身攻击。':clear?'演示规则：出现明确诉求的关键词，可以进一步给出具体条件。':'演示规则：尝试说明具体诉求或边界。并非真实AI评价。',npc:clear?'那你具体希望怎么安排？':'所以你打算怎么办？',expression:clear?'surprised':'annoyed'};
}
export function resolve(g:Game,t:Turn,finished?:boolean):Game {
 if(g.phase!=='busy')throw Error('INVALID_PHASE');
 const history=[...g.history,t];const end=finished??g.round>=g.scenario.maxTurns;
 return {...g,history,round:end?g.round:g.round+1,revision:g.revision+1,npc:t.npc,phase:end?'finished':'player',stance:Math.max(0,Math.min(100,g.stance+Math.round(((t.score??50)-50)/10))),outcome:end?'完成演练':undefined};
}
export function average(g:Game):number|null {
 const a=g.history.filter(t=>t.score!==null).map(t=>t.score as number);return a.length?Math.round(a.reduce((x,y)=>x+y,0)/a.length):null;
}
