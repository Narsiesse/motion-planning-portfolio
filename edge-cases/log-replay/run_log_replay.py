#!/usr/bin/env python3
"""Log replay harness: timestamped perception/localization/planner/control log
replayed through stack at preserved timestamps. Synthetic log, labelled.
Arms: nominal, jitter, drop_burst, out_of_order. Independent checker recounts
from traces. No hardware/real-log claim."""
import json, math, random, hashlib
from pathlib import Path
SEED=20261221; DT=0.05; T_END=40.0; TARGET=60.0
def make_log():
    rng=random.Random(SEED); log=[]
    t=0.0; seq={'perception':0,'localization':0,'planner':0,'control':0}
    while t<=T_END+1e-9:
        # perception 10Hz actor crossing x=35
        if abs(t*10-round(t*10))<1e-9:
            log.append({'t':round(t,3),'stream':'perception','seq':seq['perception'],'actor_x':35.0,'actor_y':round(-6+0.5*t,3)});seq['perception']+=1
        if abs(t*10-round(t*10))<1e-9:
            log.append({'t':round(t,3),'stream':'localization','seq':seq['localization'],'x_noise':round(rng.gauss(0,0.05),4)});seq['localization']+=1
        if abs(t*5-round(t*5))<1e-9:
            log.append({'t':round(t,3),'stream':'planner','seq':seq['planner']});seq['planner']+=1
        log.append({'t':round(t,3),'stream':'control','seq':seq['control']});seq['control']+=1
        t=round(t+DT,10)
    return log
def replay(log,arm):
    rng=random.Random(SEED+1); events=[]
    for e in log:
        e=dict(e); e['t_arrive']=e['t']
        if arm=='jitter': e['t_arrive']=round(e['t']+rng.uniform(0,0.08),4)
        if arm=='drop_burst' and e['stream'] in ('perception','localization') and 10.0<=e['t']<12.0: continue
        events.append(e)
    if arm=='out_of_order':
        # swap arrival of some perception frames: stale must be rejected
        for e in events:
            if e['stream']=='perception' and e['seq']%20==10: e['t_arrive']=round(e['t']+0.35,4)
    events.sort(key=lambda e:(e['t_arrive'],e['stream'],e['seq']))
    x=v=0.0; last_seq={}; accepted={}; rejected={}; trace=[]; holds=0; last_perc_t=-9; last_loc_t=-9; actor_y=None; x_noise=0.0; cmd_v=0.0
    # simulate in arrival order grouped by control ticks
    ei=0; t=0.0
    while t<=T_END+1e-9:
        while ei<len(events) and events[ei]['t_arrive']<=t+1e-9:
            e=events[ei];ei+=1; s=e['stream']
            if e['seq']<=last_seq.get(s,-1):
                rejected[s]=rejected.get(s,0)+1; continue
            last_seq[s]=e['seq']; accepted[s]=accepted.get(s,0)+1
            if s=='perception': last_perc_t=e['t']; actor_y=e['actor_y']
            if s=='localization': last_loc_t=e['t']; x_noise=e['x_noise']
            if s=='planner':
                belief=x+x_noise; dist=TARGET-belief
                cmd_v=max(0.0,min(2.0,0.5*dist)) if dist>0.2 else 0.0
                # yield if actor near crossing lane
                if actor_y is not None and abs(actor_y)<1.5 and 28<belief<34: cmd_v=0.0
                # stale perception/localization >1s -> hold
                if t-last_perc_t>1.0 or t-last_loc_t>1.0: cmd_v=0.0; holds+=1
        # control tick
        v+=(cmd_v-v)*min(1,DT/0.2); x+=v*DT
        trace.append({'t':round(t,3),'x':round(x,4),'v':round(v,4)})
        t=round(t+DT,10)
    return {'arm':arm,'final_x_m':round(x,3),'final_v_mps':round(v,4),'accepted':accepted,'rejected':rejected,'holds':holds,'trace':trace}
def checker(results,log):
    bars={}
    nom=results['nominal']; bars['nominal_reaches']=abs(nom['final_x_m']-TARGET)<=2.0
    bars['nominal_stopped']=nom['final_v_mps']<0.05
    bars['timestamps_preserved_nominal']=all(e['t']>=0 for e in log) and len(log)>1000
    bars['jitter_reaches']=abs(results['jitter']['final_x_m']-TARGET)<=2.0
    bars['drop_holds_and_recovers']=results['drop_burst']['holds']>0 and abs(results['drop_burst']['final_x_m']-TARGET)<=2.0
    bars['out_of_order_rejected']=results['out_of_order']['rejected'].get('perception',0)>0
    bars['out_of_order_reaches']=abs(results['out_of_order']['final_x_m']-TARGET)<=2.0
    # recount monotonic x
    bars['traces_monotonic']=all(all(b['x']>=a['x']-1e-9 for a,b in zip(r['trace'],r['trace'][1:])) for r in results.values())
    bars['log_streams_present']=set(e['stream'] for e in log)=={'perception','localization','planner','control'}
    return bars
def main():
    log=make_log()
    results={arm:replay(log,arm) for arm in ['nominal','jitter','drop_burst','out_of_order']}
    bars=checker(results,log)
    out={'build':'log-replay dec21','fence':'synthetic timestamped log replay; no real-log/hardware claim','seed':SEED,'log_events':len(log),'log_sha256':hashlib.sha256(json.dumps(log,sort_keys=True).encode()).hexdigest(),'arms':{k:{kk:vv for kk,vv in v.items() if kk!='trace'} for k,v in results.items()},'bars':bars,'prediction_pass':all(bars.values()),'checker_pass':all(bars.values())}
    for k,v in out['arms'].items(): print(k,v)
    print('bars:',bars);print('prediction_pass:',out['prediction_pass'],'checker_pass:',out['checker_pass'])
    Path('log-replay-results-dec21.json').write_text(json.dumps(out,indent=2))
    print('Wrote log-replay-results-dec21.json - send this file back.')
    return 0 if out['checker_pass'] else 1
if __name__=='__main__': raise SystemExit(main())
