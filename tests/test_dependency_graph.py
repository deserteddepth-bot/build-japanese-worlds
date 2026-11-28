#!/usr/bin/env python3
"""Run the dependency and dependency-aware gate regressions.

Usage: python tests/test_dependency_graph.py
Requires only Python's standard library. All fixtures are temporary.
"""
import copy
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / 'scripts' / 'dependency_graph.py'
EVIDENCE = REPO_ROOT / 'scripts' / 'evidence_tools.py'


def run_checks(work):
    spec = importlib.util.spec_from_file_location('dag', SCRIPT)
    dag = importlib.util.module_from_spec(spec)
    # Keep imports from leaving bytecode in the source checkout.
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(dag)
    finally:
        sys.dont_write_bytecode = previous
    cases = []

    def put(name, value):
        path = work / name
        path.write_text(json.dumps(value), encoding='utf-8')
        return path

    def check(name, function):
        function()
        cases.append(name)

    def raises(function):
        try:
            function()
        except (ValueError, OSError):
            return
        raise AssertionError('Expected rejection')

    texture = put('texture.json', {'surface': 'original'})
    probe = put('probe.json', {'shape': 'shape-A', 'run': 'one'})
    definition = {'schema_version': '1.0', 'graph_id': 'fixture', 'targets': ['projection'], 'nodes': [
        {'id':'shape', 'kind':'json', 'path':'probe.json', 'pointer':'/shape'},
        {'id':'camera', 'kind':'value', 'value':{'x':1}},
        {'id':'projection', 'kind':'derived', 'depends_on':['shape','camera'], 'value':{'method':'test1'}},
        {'id':'texture','kind':'file','path':'texture.json'},
        {'id':'appearance','kind':'derived','depends_on':['texture','shape']}]}
    graph = put('graph.json', definition)
    base = dag.evaluate_graph(graph)
    baseline = put('snapshot.json', base)

    def stable():
        other = dag.evaluate_graph(graph)
        assert base == other and base['status'] == 'ready'
    check('repeated_hashes_stable', stable)

    def metadata():
        put('probe.json', {'shape':'shape-A','run':'new UUID'})
        other = dag.evaluate_graph(graph)
        assert base['dependency_digest'] == other['dependency_digest']
        assert not dag.verify_snapshot(baseline, base['dependency_digest'])[0]
    check('selected_json_ignores_run_metadata', metadata)

    def unrelated():
        put('texture.json', {'surface':'changed'})
        other = dag.evaluate_graph(graph)
        delta = dag.compare(base, other)
        assert delta['directly_changed'] == ['texture']
        assert delta['affected'] == ['appearance','texture']
        assert delta['same_target_digest']
        assert not dag.verify_snapshot(baseline, base['dependency_digest'])[0]
    check('unrelated_change_preserves_target_branch', unrelated)

    def dependent():
        put('probe.json', {'shape':'shape-B','run':'two'})
        other = dag.evaluate_graph(graph)
        delta = dag.compare(base, other)
        assert 'projection' in delta['affected'] and 'camera' in delta['unchanged']
        assert not delta['same_target_digest']
        assert dag.verify_snapshot(baseline, base['dependency_digest'])[0]
    check('relevant_change_invalidates_descendants_and_old_snapshot', dependent)
    put('probe.json', {'shape':'shape-A','run':'three'})
    put('texture.json', {'surface':'original'})

    def missing():
        probe.unlink()
        result = dag.evaluate_graph(graph)
        assert result['status'] == 'blocked' and result['dependency_digest'] is None
        delta = dag.compare(result, result)
        assert 'shape' in delta['blocked'] and 'shape' not in delta['unchanged']
        put('probe.json', {'shape':'shape-A','run':'four'})
    check('missing_source_blocks_target_and_cannot_be_reused', missing)

    def offbranch_missing():
        texture.unlink()
        result = dag.evaluate_graph(graph)
        assert result['status'] == 'ready'
        assert next(n for n in result['nodes'] if n['id']=='appearance')['status']=='blocked'
        put('texture.json', {'surface':'original'})
    check('missing_unselected_branch_does_not_invalidate_target', offbranch_missing)

    def invalid_spec(name, mutate):
        value = copy.deepcopy(definition)
        mutate(value)
        path = put(name+'.json', value)
        raises(lambda: dag.evaluate_graph(path))

    check('cycle_rejected', lambda: invalid_spec('cycle', lambda d: d['nodes'][0].update(depends_on=['projection'])))
    check('duplicate_ids_rejected', lambda: invalid_spec('duplicates', lambda d: d['nodes'].append(d['nodes'][0])))
    check('unknown_parent_rejected', lambda: invalid_spec('unknown', lambda d: d['nodes'][2].update(depends_on=['absent'])))
    check('misspelled_dependency_field_rejected', lambda: invalid_spec('typo', lambda d: d['nodes'][0].update(depend_on=['camera'])))
    check('empty_graph_rejected', lambda: invalid_spec('empty', lambda d: d.update(nodes=[])))
    check('duplicate_targets_rejected', lambda: raises(lambda: dag.evaluate_graph(graph,['projection','projection'])))
    check('missing_target_rejected', lambda: raises(lambda: dag.evaluate_graph(graph,['absent'])))
    check('nonfinite_value_rejected', lambda: invalid_spec('nan', lambda d: d['nodes'][1].update(value=float('nan'))))

    def duplicate_keys():
        path = work/'duplicate_keys.json'
        path.write_text('{"a":1,"a":2}', encoding='utf-8')
        raises(lambda: dag.load_json(path))
    check('duplicate_json_keys_rejected', duplicate_keys)

    def pointers():
        assert dag.json_pointer({'a/b':{'~key':[3]}}, '/a~1b/~0key/0') == 3
        for pointer in ['/missing','/a~2b','/~','/a~1b/~0key/01','/a~1b/~0key/9']:
            raises(lambda: dag.json_pointer({'a/b':{'~key':[3]}},pointer))
    check('json_pointer_escaping_and_absent_fields', pointers)

    def missing_pointer():
        put('probe.json', {'other':1})
        result = dag.evaluate_graph(graph)
        assert result['status']=='blocked'
        put('probe.json', {'shape':'shape-A'})
    check('missing_pointer_blocks_instead_of_empty_success', missing_pointer)

    def ordering():
        value = copy.deepcopy(definition)
        value['nodes'].reverse()
        value['nodes'][2]['depends_on'].reverse()
        path = put('reordered.json', value)
        assert dag.evaluate_graph(path)['dependency_digest'] == base['dependency_digest']
    check('declaration_order_does_not_change_digest', ordering)

    def cli(output, baseline_path=None, script=SCRIPT):
        args=[sys.executable,'-B',str(script),'--graph',str(graph),'--output',str(output),
              '--scene-revision','r1','--contract-version','c1']
        if baseline_path: args += ['--baseline',str(baseline_path)]
        return subprocess.run(args,capture_output=True,text=True)

    fresh = work/'cli_snapshot.json'
    check('cli_snapshot_complete', lambda: (lambda r: (r.returncode==0 or (_ for _ in ()).throw(AssertionError(r.stderr))))(cli(fresh, baseline)))

    def no_clobber():
        before=dag.file_hash(fresh)
        assert cli(fresh).returncode==1 and dag.file_hash(fresh)==before
        script_copy = work / SCRIPT.name
        shutil.copyfile(SCRIPT, script_copy)
        for source in [graph,probe,texture,script_copy]:
            before=dag.file_hash(source)
            assert cli(source, script=script_copy).returncode==1 and dag.file_hash(source)==before
    check('cli_existing_and_indirect_inputs_protected', no_clobber)

    context=json.loads(fresh.read_text())
    points=put('points.json',{'coordinate_space':'normalized','frame_id':'f1','image_size':[100,100],
                            'points':[{'id':'a','xy':[0.3,0.4],'visibility':'visible','weight':1}]})
    report=work/'measurement.json'
    result=subprocess.run([sys.executable,'-B',str(EVIDENCE),'landmarks','--reference',str(points),'--candidate',str(points),
                          '--context',str(fresh),'--check-id','projection','--max-rmse','0.01','--output',str(report)],capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    contract=put('contract.json',{'schema_version':'2.0','stage_id':'fixture','scope':context['scope'],
        'dependency_snapshot':'cli_snapshot.json','required_checks':[{'id':'projection','method_id':'normalized_landmark_error',
        'tolerance':{'max_rmse':0.01},'allow_not_applicable':False}]})

    def gate(name):
        output=work/name
        result=subprocess.run([sys.executable,'-B',str(EVIDENCE),'gate','--contract',str(contract),'--reports',str(report),
                               '--output',str(output)],capture_output=True,text=True)
        return result,json.loads(output.read_text())

    def gate_fresh():
        result,data=gate('fresh_gate.json')
        assert result.returncode==0,(result.stdout,result.stderr,data)
        assert data['stage']['readiness']=='ready' and data['dependency_check']['status']=='current'
    check('gate_recomputes_fresh_declared_inputs',gate_fresh)

    def gate_stale():
        put('probe.json',{'shape':'shape-C'})
        result,data=gate('stale_gate.json')
        assert result.returncode==2 and data['stage']['readiness']=='not_ready'
        assert data['dependency_check']['status']=='stale_or_blocked'
        put('probe.json',{'shape':'shape-A'})
    check('gate_blocks_unchanged_report_with_changed_nested_input',gate_stale)

    def gate_irrelevant():
        put('texture.json',{'unrelated':True})
        result,data=gate('unrelated_gate.json')
        assert result.returncode==0 and data['stage']['readiness']=='ready'
        put('texture.json',{'surface':'original'})
    check('gate_reuses_unaffected_target',gate_irrelevant)

    def gate_missing():
        probe.unlink()
        result,data=gate('missing_gate.json')
        assert result.returncode==2 and data['stage']['readiness']=='not_ready'
        put('probe.json',{'shape':'shape-A'})
    check('gate_missing_nested_input_not_ready',gate_missing)

    def gate_collision():
        for output in [graph,probe,fresh]:
            before=dag.file_hash(output)
            result=subprocess.run([sys.executable,'-B',str(EVIDENCE),'gate','--contract',str(contract),'--reports',str(report),
                                  '--output',str(output)],capture_output=True,text=True)
            assert result.returncode==1 and dag.file_hash(output)==before,(output,result.stderr)
    check('gate_indirect_input_output_collision_protected',gate_collision)

    return {'passed': len(cases), 'cases': cases}


def main():
    with tempfile.TemporaryDirectory(prefix='build-japanese-worlds-dependency-') as directory:
        summary = run_checks(pathlib.Path(directory))
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
