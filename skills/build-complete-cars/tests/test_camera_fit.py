"""Portable synthetic regression scenarios for the bounded camera fitter.

Run directly with Python plus NumPy/SciPy; all generated files are temporary.
This verifies local numerical behavior, not hidden geometry or real-photo fidelity.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
from scipy.spatial.transform import Rotation

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/camera_fit.py'

def main():
    with tempfile.TemporaryDirectory(prefix='car-camera-tests-') as run_dir:
        ROOT = Path(run_dir)
        rng = np.random.default_rng(12345)
        XYZ = rng.uniform([-8, -5, 0], [8, 5, 12], (40, 3))
        C = np.array([14., -35., 14.])
        forward = (np.array([0., 0., 6.]) - C)
        forward /= np.linalg.norm(forward)
        right = np.cross(forward, [0., 0., 1.])
        right /= np.linalg.norm(right)
        down = np.cross(forward, right)
        R = np.array([right, down, forward])
        camera = (XYZ - C) @ R.T
        UV = camera[:, :2] / camera[:, 2:3] * [1300., 1250.] + [790., 470.]
        SEED_C = C + [1., 1., -0.5]
        SEED_R = Rotation.from_euler('xyz', [1.5, -2., 1.], degrees=True).as_matrix() @ R
        base = {
         'schema_version':'1.0',
         'scope':{'scene_revision':'synthetic-001','contract_version':'fixture-1','dependency_digest':'synthetic-geometry-known'},
         'world':{'frame_id':'building_world','units':'m','axes':'blender_right_handed_z_up','provenance':'Synthetic fixed measured coordinates'},
         'image':{'frame_id':'synthetic_source','size_px':[1600,1000],'source_frame_id':'synthetic_source','source_size_px':[1600,1000],
                  'crop_xywh_px':[0,0,1600,1000],'mapping':'crop_then_resize_half_pixel','pixel_convention':'opencv_integer_centers'},
         'intrinsics':{'frame_id':'synthetic_source','image_size_px':[1600,1000],'fx_px':1300.,'fy_px':1250.,'cx_px':790.,'cy_px':470.,
                       'distortion_model':'none','provenance':'Known synthetic pinhole projection'},
         'landmarks':[{'id':f'p{i:02d}','world':xyz.tolist(),'image_px':uv.tolist(),'role':'fit' if i<28 else 'holdout'} for i,(xyz,uv) in enumerate(zip(XYZ,UV))],
         'pose_seed':{'camera_center_world':SEED_C.tolist(),'world_to_cv_rotation_matrix':SEED_R.tolist()},
         'bounds':{'camera_center_world':{'lower':(C-8).tolist(),'upper':(C+8).tolist()},'rotation_delta_degrees':[10.,10.,10.]},
         'solver':{'robust_scale_px':1.,'outlier_threshold_px':4.,'min_depth_world':0.1,'starts':7,'seed':321,'max_nfev':600},
         'tolerance':{'fit_inlier_rmse_px':1.,'holdout_rmse_px':1.,'holdout_max_px':2.,'max_fit_outlier_fraction':0.20}
        }
        assert np.all(UV >= 0) and np.all(UV < [1600,1000])
        results = []

        def run(name, data, expected='pass', code=0):
            input_path, output_path = ROOT / f'{name}.json', ROOT / f'{name}_result.json'
            input_path.write_text(json.dumps(data, indent=2))
            output_path.unlink(missing_ok=True)
            proc = subprocess.run([sys.executable,str(SCRIPT),'--input',str(input_path),'--output',str(output_path),'--operation-id',name], capture_output=True,text=True)
            assert proc.returncode == code, (name,proc.returncode,proc.stdout,proc.stderr)
            report = json.loads(output_path.read_text())
            assert report['check']['status']==expected,(name, report['check'],report['diagnostics'])
            results.append({'case':name,'exit':proc.returncode,'check':report['check']['status'],'issues':report['issues'],
                            'metrics':report['check']['measurements']})
            return report

        exact = run('exact_nonplanar',base)
        assert np.linalg.norm(np.array(exact['candidate']['camera_center_world'])-C)<1e-7
        assert Rotation.from_matrix(np.array(exact['candidate']['world_to_cv_rotation_matrix']) @ R.T).magnitude()<1e-8

        no_tolerance=copy.deepcopy(base)
        no_tolerance.pop('tolerance')
        run('no_tolerance',no_tolerance,'unverified')

        noisy=copy.deepcopy(base)
        for p in noisy['landmarks']:
            p['image_px']=(np.array(p['image_px'])+rng.normal(0,0.22,2)).tolist()
        noisy['landmarks'][2]['image_px']=(np.array(noisy['landmarks'][2]['image_px'])+[65.,-40.]).tolist()
        noisy['landmarks'][13]['image_px']=(np.array(noisy['landmarks'][13]['image_px'])+[-50.,30.]).tolist()
        robust=run('noise_and_outliers',noisy)
        assert set(robust['check']['measurements']['fit_outlier_ids'])=={'p02','p13'}
        assert np.linalg.norm(np.array(robust['candidate']['camera_center_world'])-C)<0.1

        wrong=copy.deepcopy(base)
        wrong['landmarks'][30]['image_px']=(np.array(wrong['landmarks'][30]['image_px'])+[20.,-10.]).tolist()
        wrong_report=run('heldout_wrong_annotation',wrong,'fail')
        assert np.allclose(exact['candidate']['camera_center_world'],wrong_report['candidate']['camera_center_world'],atol=1e-12,rtol=0)

        crop=copy.deepcopy(base)
        crop['image'].update(frame_id='crop_resize',size_px=[900,500],crop_xywh_px=[200,100,1200,800])
        for p in crop['landmarks']:
            p['image_px']=((np.array(p['image_px'])-[200.,100.]+0.5)*[0.75,0.625]-0.5).tolist()
        cropped=run('cropped_nonuniform_resize',crop)
        assert np.linalg.norm(np.array(cropped['candidate']['camera_center_world'])-C)<1e-7
        assert np.allclose(cropped['candidate']['target_intrinsic_matrix_px'],[[975,0,442.375],[0,781.25,231.0625],[0,0,1]])

        planar=copy.deepcopy(base)
        for p in planar['landmarks']:
            p['world'][1]=0.
        run('coplanar_rejected',planar,'blocked',2)
        line=copy.deepcopy(base)
        for i,p in enumerate(line['landmarks']):
            p['world']=[float(i),0.,0.]
        run('collinear_rejected',line,'blocked',2)
        cluster=copy.deepcopy(base)
        for i,p in enumerate(cluster['landmarks']):
            p['image_px']=[750.+i*.001,400.+i*.00001]
        run('image_cluster_rejected',cluster,'blocked',2)
        duplicate=copy.deepcopy(base)
        duplicate['landmarks'][30]['world']=duplicate['landmarks'][0]['world']
        run('duplicate_holdout_rejected',duplicate,'blocked',2)
        bad_frame=copy.deepcopy(crop)
        bad_frame['intrinsics']['frame_id']='other_photo'
        run('wrong_frame_rejected',bad_frame,'blocked',2)
        bad_crop=copy.deepcopy(crop)
        bad_crop['image']['crop_xywh_px']=[500,100,1200,800]
        run('crop_outside_source_rejected',bad_crop,'blocked',2)
        bad_rotation=copy.deepcopy(base)
        bad_rotation['pose_seed']['world_to_cv_rotation_matrix'][0][0] *=2
        run('nonrigid_seed_rejected',bad_rotation,'blocked',2)
        bad_units=copy.deepcopy(base)
        bad_units['world']['units']='Blender units'
        run('unknown_units_rejected',bad_units,'blocked',2)
        nan=copy.deepcopy(base)
        nan['intrinsics']['fx_px']=float('nan')
        run('nonfinite_rejected',nan,'blocked',2)
        behind=copy.deepcopy(base)
        behind['pose_seed']['world_to_cv_rotation_matrix']=(Rotation.from_euler('y',180,degrees=True).as_matrix() @ R).tolist()
        run('behind_seed_rejected',behind,'blocked',2)
        heldout_behind=copy.deepcopy(base)
        heldout_behind['landmarks'][30]['world']=(C - 5*R[2]+[1.,0.,0.]).tolist()
        run('behind_heldout_rejected',heldout_behind,'fail')

        # Same observation problem in centimeters: geometry, center and depth/bounds
        # change together; projected pixels and rigid rotation must remain unchanged.
        cm=copy.deepcopy(base)
        cm['world']['units']='cm'
        for p in cm['landmarks']:
            p['world']=(np.array(p['world'])*100).tolist()
        cm['pose_seed']['camera_center_world']=(SEED_C*100).tolist()
        for side in ('lower','upper'):
            cm['bounds']['camera_center_world'][side]=(np.array(cm['bounds']['camera_center_world'][side])*100).tolist()
        cm['solver']['min_depth_world']*=100
        cm_report=run('centimeter_frame',cm)
        assert np.linalg.norm(np.array(cm_report['candidate']['camera_center_world'])/100-C)<1e-7

        # Wrong supplied focal is allowed as supplied data, but independent residuals
        # must fail; metadata cannot prove that an intrinsics matrix is true.
        wrong_k=copy.deepcopy(base)
        wrong_k['intrinsics']['fx_px']*=1.15
        wrong_k['intrinsics']['fy_px']*=1.15
        run('incorrect_intrinsics_residuals',wrong_k,'fail')

        # Existing output, input-path collision, and symlink targets remain byte exact.
        input_path=ROOT/'exact_nonplanar.json'
        output_path=ROOT/'exact_nonplanar_result.json'
        for target in (output_path,input_path):
            before=target.read_bytes()
            proc=subprocess.run([sys.executable,str(SCRIPT),'--input',str(input_path),'--output',str(target),'--operation-id','collision'],capture_output=True,text=True)
            assert proc.returncode==2 and target.read_bytes()==before
        link=ROOT/'report_link.json'
        link.unlink(missing_ok=True)
        link.symlink_to(input_path)
        before=input_path.read_bytes()
        proc=subprocess.run([sys.executable,str(SCRIPT),'--input',str(input_path),'--output',str(link),'--operation-id','symlink'],capture_output=True,text=True)
        assert proc.returncode==2 and input_path.read_bytes()==before and link.is_symlink()
        results.append({'case':'no_clobber_input_existing_symlink','result':'pass'})

        truth={'camera_center_world':C.tolist(),'world_to_cv_rotation_matrix':R.tolist(),'xyz':XYZ.tolist(),'uv':UV.tolist()}
        (ROOT/'truth.json').write_text(json.dumps(truth,indent=2))
        (ROOT/'test_results.json').write_text(json.dumps(results,indent=2))
        print(json.dumps({'cases':len(results),'result':'pass','max_exact_error_px':exact['check']['measurements']['holdout_all']['maximum_px'],
                          'noise_outlier_metrics':robust['check']['measurements']},indent=2))

if __name__ == '__main__':
    main()
