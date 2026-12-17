"""Versioned, deterministic scoring; model output is evidence, not a state update."""
from pathlib import Path
import json, math, re
ROOT=Path(__file__).resolve().parents[1]
RUBRIC=json.loads((ROOT/"content/rubric.json").read_text())
WEIGHTS=RUBRIC["weights"]
SKILL_DEFS=[s for s in json.loads((ROOT/"content/skills.json").read_text()) if s["branch"]!="master"]
SKILLS={s["id"] for s in SKILL_DEFS}
def bounded_text(x,n):
    if not isinstance(x,str) or not x.strip() or len(x)>n:raise ValueError("invalid text")
    return x
def score(dimensions):
    valid=[(dimensions[k],w) for k,w in WEIGHTS.items() if dimensions[k] is not None]
    return math.floor(sum(v*w for v,w in valid)/sum(w for _,w in valid)+.5) if valid else None
def check_quote(quote,source):
    return isinstance(quote,str) and bool(quote.strip()) and len(quote)<=200 and quote in source
def normalize(judge, text, npc_line, goals):
    if not isinstance(judge,dict):raise ValueError("invalid judge")
    raw=judge.get("dimensions")
    if not isinstance(raw,dict) or set(raw)!=set(WEIGHTS):raise ValueError("dimensions missing")
    dims={}
    for k in WEIGHTS:
        v=raw[k]
        if k=="reaction":
            if v is not None:raise ValueError("reaction not measured")
        elif type(v) is not int or not 0<=v<=100:raise ValueError("invalid score")
        dims[k]=v
    evidence=[]
    ev=judge.get("evidence")
    if not isinstance(ev,list) or len(ev)>12:raise ValueError("invalid evidence")
    for e in ev:
        if not isinstance(e,dict) or e.get("dimension") not in WEIGHTS or e["dimension"]=="reaction" or not check_quote(e.get("quote"),text):raise ValueError("invalid quote")
        evidence.append({"dimension":e["dimension"],"quote":e["quote"],"reason":bounded_text(e.get("reason"),180)})
    if {e["dimension"] for e in evidence} != set(WEIGHTS)-{"reaction"}:raise ValueError("evidence missing")
    tactics=[]
    for t in judge.get("tactics",[]):
        if not isinstance(t,dict) or not check_quote(t.get("quote"),npc_line):raise ValueError("invalid npc quote")
        tactics.append({"tag":bounded_text(t.get("tag"),24),"quote":t["quote"]})
        if len(tactics)>5:raise ValueError("too many tactics")
    valid_goals={g["id"] for g in goals}
    goal_evidence=[]
    for g in judge.get("goalEvidence",[]):
        if not isinstance(g,dict) or g.get("goalId") not in valid_goals or g.get("status") not in ("partial","met") or not check_quote(g.get("quote"),text):raise ValueError("invalid goal")
        goal_evidence.append({"goalId":g["goalId"],"status":g["status"],"quote":g["quote"]})
        if len(goal_evidence)>len(valid_goals) or len({x["goalId"] for x in goal_evidence})!=len(goal_evidence):raise ValueError("duplicate goal")
    skill_evidence=[]
    for item in judge.get("skills",[]):
        if not isinstance(item,dict) or item.get("id") not in SKILLS or not check_quote(item.get("quote"),text):raise ValueError("invalid skill")
        if item["id"] not in {x["id"] for x in skill_evidence}:skill_evidence.append({"id":item["id"],"quote":item["quote"]})
        if len(skill_evidence)>3:raise ValueError("too many skills")
    risk=judge.get("risk")
    if risk not in ("low","medium","high"):raise ValueError("invalid risk")
    alternatives=judge.get("alternatives")
    if not isinstance(alternatives,list) or not 1<=len(alternatives)<=2:raise ValueError("invalid alternatives")
    alternatives=[{"style":bounded_text(a.get("style"),24),"text":bounded_text(a.get("text"),220)} for a in alternatives]
    uncertainty=judge.get("uncertainty")
    if type(uncertainty) is not bool:raise ValueError("uncertainty required")
    return {"score":score(dims),"dimensions":dims,"evidence":evidence,"tactics":tactics,"goalEvidence":goal_evidence,"skills":skill_evidence,"risk":risk,"uncertainty":uncertainty,"alternatives":alternatives,"feedback":bounded_text(judge.get("feedback"),500),"findFaultIndex":math.floor(.5*dims["counter"]+.3*dims["logic"]+.2*dims["boundary"]+.5),"rubricVersion":RUBRIC["version"],"source":"ai"}
def mock_evaluation(text):
    bad=bool(re.search("滚开|废物|傻逼|去死",text))
    clear=bool(re.search("明确|请问|可以|希望|需要|不方便|不愿|不同意|不接受|不喝|不能|优先|分工|边界|事实|拒绝|不借|不行|不想",text))
    value=25 if bad else 78 if clear else 55
    return {"score":value,"dimensions":{k:None if k=="reaction" else value for k in WEIGHTS},"evidence":[],"tactics":[],"goalEvidence":[],"skills":[],"risk":"high" if bad else "low","uncertainty":True,"alternatives":[],"feedback":"规则模拟（非AI）："+("避免人身攻击。" if bad else "尝试把明确诉求转为具体条件。" if clear else "尝试清晰表达自己的诉求。"),"findFaultIndex":value,"rubricVersion":RUBRIC["version"],"source":"mock"}
def update_state(s,t):
    dims=t["dimensions"];clamp=lambda x:max(0,min(100,x))
    if not t["uncertainty"] and t["source"]=="ai":
        s["stance"]=clamp(s["stance"]+math.floor((dims["boundary"]-50)/10+.5))
        s["relationship"]=clamp(s["relationship"]+math.floor((dims["tact"]-65)/10+.5)-(8 if t["risk"]=="high" else 0))
        if t["risk"]!="high":
            for g in t["goalEvidence"]:
                if g["status"]=="met" or s["goals"].get(g["goalId"])!="met":s["goals"][g["goalId"]]=g["status"]
    s["finished"]=s["revision"]>=s["scenario"]["maxTurns"] or (bool(s["goals"]) and all(s["goals"].get(g["id"])=="met" for g in s["scenario"]["goals"]))
    if s["finished"]:
        s["outcome"]="完成模拟" if t["source"]=="mock" else "目标达成" if all(s["goals"].get(g["id"])=="met" for g in s["scenario"]["goals"]) else "部分达成" if s["goals"] else "目标尚未解决"
    return {k:s[k] for k in ("stance","relationship","goals","finished","outcome")}
