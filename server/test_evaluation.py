import pytest
from evaluation import normalize, mock_evaluation, update_state
TEXT="请明确工作优先级，我今天不能加班"
LINE="其他同事都没意见"
GOALS=[{"id":"g1"}]
def judge():
    dims={"logic":80,"counter":90,"tact":70,"boundary":90,"expression":80,"reaction":None}
    return {"dimensions":dims,"evidence":[{"dimension":k,"quote":"请明确","reason":"明确请求"} for k in dims if k!="reaction"],"tactics":[{"tag":"群体施压","quote":"其他同事"}],"goalEvidence":[{"goalId":"g1","status":"met","quote":"不能加班"}],"skills":[{"id":"skill_8","quote":"不能加班"}],"risk":"low","uncertainty":False,"feedback":"继续明确期限","alternatives":[{"style":"坚定","text":"我今天无法加班，可以明早处理。"}]}
def test_weighted():
    r=normalize(judge(),TEXT,LINE,GOALS)
    assert r["score"]==82 and r["findFaultIndex"]==87
    assert r["dimensions"]["reaction"] is None
    s={"stance":50,"relationship":70,"goals":{},"scenario":{"goals":GOALS,"maxTurns":3},"revision":1,"outcome":None}
    assert update_state(s,r)["outcome"]=="目标达成"
@pytest.mark.parametrize("kind",["quote","reaction","goal","missing"])
def test_reject(kind):
    j=judge()
    if kind=="quote":j["evidence"][0]["quote"]="不存在"
    if kind=="reaction":j["dimensions"]["reaction"]=100
    if kind=="goal":j["goalEvidence"][0]["goalId"]="bad"
    if kind=="missing":j["evidence"].pop()
    with pytest.raises(ValueError):normalize(j,TEXT,LINE,GOALS)
def test_uncertain_does_not_win():
    j=judge();j["uncertainty"]=True
    s={"stance":50,"relationship":70,"goals":{},"scenario":{"goals":GOALS,"maxTurns":3},"revision":1,"outcome":None}
    r=update_state(s,normalize(j,TEXT,LINE,GOALS));assert not r["finished"] and r["stance"]==50
    assert mock_evaluation(TEXT)["source"]=="mock"
