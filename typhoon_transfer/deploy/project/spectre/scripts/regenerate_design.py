#!/usr/bin/env python3
"""Portable rebuild from archived source; verify the generated electrical text.

Only the MATLAB-file loader and filesystem paths are adapted. The archived
Windows source is left untouched. Default output is a separate rebuild folder.
"""
from pathlib import Path
import argparse,importlib.util,sys,json,hashlib
ROOT=Path(__file__).resolve().parents[3]
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    full=ROOT/'project/full_sdm';out=a.output.resolve() if a.output else ROOT/'project/spectre/rebuild_check'
    out.mkdir(parents=True,exist_ok=True)
    source=(full/'build_sdm.py').read_text()
    source=source.replace('from scipy.io import loadmat','')
    old="    saved=loadmat(PROJECT/'matlab/results/lowpower/lowpower_model.mat',squeeze_me=True,struct_as_record=False)['r']\n    M=saved.ABCD;coeff=[M[0,3],M[1,0],M[2,1]];weights=[1,*M[3,:3]];G=sum(weights)"
    new="    M=json.loads((PROJECT/'spectre/model_targets.json').read_text())['ABCD']\n    coeff=[M[0][3],M[1][0],M[2][1]];weights=[1,*M[3][:3]];G=sum(weights)"
    assert old in source,'Archived generator changed; update the portable loader explicitly.'
    portable=out/'build_sdm_portable.py';portable.write_text(source.replace(old,new))
    sys.path.insert(0,str(full))
    spec=importlib.util.spec_from_file_location('portable_builder',str(portable));b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    b.ROOT=out;b.PROJECT=ROOT/'project';b.REF=ROOT/'project/reference_tasks';b.PDK=ROOT/'pdk/sky130/continuous/sky130.lib.spice'
    cfg=json.loads((full/'config.json').read_text())
    b.build(iref1=cfg['IREF_uA'][0],input_scale1=cfg['ota1_input_geometry_scale'],load_scale1=cfg['ota1_load_geometry_scale'],
      quant_scale=cfg['quantizer_geometry_scale_down'],small_clamp=cfg['sum_small_clamp'],ci_factors=cfg['ci_settling_compensation_factors'],
      off_clamp_scale=cfg['bootstrap_later_off_clamp_scale'],tail_strength=cfg['quantizer_tail_strength'],shift_phi2=cfg['integration_phase_shifted'])
    expected=(full/'sdm3.spi').read_text();actual=(out/'sdm3.spi').read_text()
    assert actual==expected,'Portable rebuild differs from the verified source circuit.'
    import compile_models as compiler
    compiler.ROOT=out;compiler.MODELS=ROOT/'pdk/sky130/continuous/models_fet.spice';compiler.compile_models()
    assert (out/'sdm3_fast.spi').read_text()==(full/'sdm3_fast.spi').read_text(),'Shared-model rebuild differs from the verified source.'
    result={'normalized_text_identical':True,'shared_model_text_identical':True,'note':'Only CRLF/LF differences are normalized for comparison.','output':str(out),
      'normalized_sha256':hashlib.sha256(actual.encode()).hexdigest()}
    (out/'rebuild_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
