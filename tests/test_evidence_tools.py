#!/usr/bin/env python3
"""Run the landmark, silhouette-mask, and evidence-gate regressions.

Usage: python tests/test_evidence_tools.py
Requires Pillow (python -m pip install Pillow). All fixtures are temporary.
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOL = REPO_ROOT / 'scripts' / 'evidence_tools.py'


def run_checks(root):
    results=[]
    def write(name,data):
        path=root/name
        path.write_text(json.dumps(data),encoding='utf-8')
        return path
    def call(label, command, expected, *args):
        output=root/(label+'.json')
        proc=subprocess.run([sys.executable,'-B',str(TOOL),command,*map(str,args),'--output',str(output)],capture_output=True,text=True)
        assert proc.returncode==expected,(label,proc.returncode,proc.stdout,proc.stderr)
        data=json.loads(output.read_text())
        results.append({'case':label,'exit_code':proc.returncode})
        return output,data
    scope={'scene_revision':'r1','contract_version':'2.0','dependency_digest':'a'*64}
    ctx=write('context.json',scope)
    base={'coordinate_space':'normalized','frame_id':'approved-crop-1','image_size':[100,100],
          'points':[{'id':'a','xy':[.1,.1]},{'id':'b','xy':[.8,.8]}]}
    ref=write('ref.json',base)
    cand=write('candidate.json',{**base,'points':[{'id':'a','xy':[.13,.14]},{'id':'b','xy':[.83,.84]}]})
    landmark_args=['--reference',ref,'--candidate',cand,'--context',ctx,'--check-id','projection']
    lp, ld=call('landmarks_known', 'landmarks',0,*landmark_args,'--max-rmse','.06')
    assert math.isclose(ld['check']['measurements']['rmse'],.05,abs_tol=1e-12)
    assert ld['check']['measurements']['matched_count']==2
    call('landmarks_fail','landmarks',2,*landmark_args,'--max-rmse','.04')
    call('landmarks_no_tolerance','landmarks',3,*landmark_args)
    missing=write('missing.json',{**base,'points':base['points'][:1]})
    call('landmarks_missing','landmarks',3,'--reference',ref,'--candidate',missing,'--max-rmse','1')
    changed_frame=write('changed_frame.json',{**base,'frame_id':'different-crop'})
    call('landmarks_wrong_frame','landmarks',1,'--reference',ref,'--candidate',changed_frame)
    duplicate=write('duplicate.json',{**base,'points':[base['points'][0],base['points'][0]]})
    call('landmarks_duplicate','landmarks',1,'--reference',ref,'--candidate',duplicate)
    nan=root/'nan.json'; nan.write_text('{"coordinate_space":NaN}', encoding='utf-8')
    call('landmarks_nan','landmarks',1,'--reference',nan,'--candidate',cand)

    image=Image.new('L',(64,64),0)
    ImageDraw.Draw(image).rectangle((8,8,23,23),fill=255)
    refmask=root/'ref_mask.png'; image.save(refmask)
    same=root/'same_mask.png'; image.save(same)
    shifted=Image.new('L',(64,64),0)
    ImageDraw.Draw(shifted).rectangle((16,8,31,23),fill=255)
    shiftpath=root/'shift_mask.png'; shifted.save(shiftpath)
    maskargs=['--reference',refmask,'--candidate',same,'--context',ctx,'--check-id','silhouette']
    mp,md=call('masks_identity','masks',0,*maskargs,'--min-iou','.95')
    assert md['check']['measurements']['iou']==1
    sp,sd=call('masks_known_shift','masks',0,'--reference',refmask,'--candidate',shiftpath,'--min-iou','.3')
    assert math.isclose(sd['check']['measurements']['iou'],1/3)
    call('masks_shift_fail','masks',2,'--reference',refmask,'--candidate',shiftpath,'--min-iou','.95')
    blank=root/'blank.png'; Image.new('L',(64,64),0).save(blank)
    call('masks_blank_union','masks',3,'--reference',blank,'--candidate',blank,'--min-iou','0')
    ignore=root/'ignore.png'; Image.new('L',(64,64),255).save(ignore)
    call('masks_ignored_all','masks',3,*maskargs,'--ignore',ignore,'--min-iou','0')
    small=root/'small.png'; Image.new('L',(32,32),255).save(small)
    call('masks_dimension_mismatch','masks',1,'--reference',refmask,'--candidate',small)

    contract=write('gate_contract.json',{'schema_version':'2.0','stage_id':'G1','scope':scope,
    'required_checks':[{'id':'projection','method_id':'normalized_landmark_error','tolerance':{'max_rmse':.06}},
                       {'id':'silhouette','method_id':'binary_silhouette_iou','tolerance':{'min_iou':.95}}]})
    gp,gd=call('gate_ready','gate',0,'--contract',contract,'--reports',lp,mp)
    assert gd['stage']['readiness']=='ready'
    call('gate_missing','gate',2,'--contract',contract,'--reports',lp)
    call('gate_duplicate','gate',2,'--contract',contract,'--reports',lp,lp,mp)
    stale=write('stale_report.json',{**ld,'scope':{**scope,'scene_revision':'r0'}})
    call('gate_stale','gate',2,'--contract',contract,'--reports',stale,mp)
    loose=json.loads(json.dumps(ld)); loose['check']['tolerance']['max_rmse']=.99
    loosep=write('looser_report.json',loose)
    call('gate_looser_tolerance','gate',2,'--contract',contract,'--reports',loosep,mp)
    wrong_method=json.loads(json.dumps(ld)); wrong_method['check']['method']['id']='different'
    wrongp=write('wrong_method.json',wrong_method)
    call('gate_wrong_method','gate',2,'--contract',contract,'--reports',wrongp,mp)
    notrun=json.loads(json.dumps(ld)); notrun['run']['status']='not_run'
    notrunp=write('notrun.json',notrun)
    call('gate_not_executed','gate',2,'--contract',contract,'--reports',notrunp,mp)
    original=cand.read_bytes(); cand.write_bytes(original+b' ')
    call('gate_changed_artifact','gate',2,'--contract',contract,'--reports',lp,mp)
    cand.write_bytes(original)
    noartifact=json.loads(json.dumps(ld)); noartifact['inputs']=[]; noartifact['evidence']=[]
    nop=write('noartifact.json',noartifact)
    call('gate_no_artifacts','gate',2,'--contract',contract,'--reports',nop,mp)
    return {'passed': len(results), 'cases': results}


def main():
    with tempfile.TemporaryDirectory(prefix='build-japanese-worlds-evidence-') as directory:
        summary = run_checks(Path(directory))
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
