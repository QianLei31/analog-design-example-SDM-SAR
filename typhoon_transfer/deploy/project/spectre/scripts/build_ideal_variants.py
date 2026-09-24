"""Project-local module ablation models; never modify original PDK/DUT."""
from pathlib import Path
import json,re,hashlib,difflib
ROOT=Path(__file__).resolve().parents[3]
HERE=ROOT/'project/spectre'
OTA='''subckt {name} (vss iref vdd vinn vinp vocm voutn voutp)
// Diagnostic linear OTA: Adiff=1e6; no poles/slew/clipping/parasitics.
// Ideal common-mode loop forces output mean to vocm.
EPLUS (voutp vocm vinp vinn) vcvs gain=5e5
EMINUS (voutn vocm vinn vinp) vcvs gain=5e5
// DC termination only for the external reference-current source.
RBIAS (iref vss) resistor r=20000
ends {name}'''
SW='''subckt {name} (vdd vss enb vin vout)
// Diagnostic sampler: linear 1-ohm ON, 1e12-ohm OFF; enb active low.
// Entire bootstrap driver and sampling MOS removed, including their loading.
SAMPLE (vin vout vdd enb) relay vt1=0.89 vt2=0.91 rclosed=1 ropen=1e12 isnoisy=no
ends {name}'''
CASES={'ideal_ota1':['ota1'],'ideal_all_otas':['ota1','ota2','ota3'],
       'ideal_samplers':['boot_switch','boot_switch2','boot_switch3']}
def build():
    source=HERE/'models/sky130_sdm_tt.scs';text=source.read_text();sha=hashlib.sha256(source.read_bytes()).hexdigest()
    dest=HERE/'ideal_variants';dest.mkdir(exist_ok=True);records={}
    for case,names in CASES.items():
        out=text
        for name in names:
            pattern=r'^subckt '+re.escape(name)+r' \([^\n]+\)\n.*?^ends '+re.escape(name)+r'[^\S\r\n]*$'
            replacement=(OTA if name.startswith('ota') else SW).format(name=name)
            out,n=re.subn(pattern,lambda m:replacement,out,flags=re.M|re.S);assert n==1,(name,n)
        file=dest/(case+'.scs');file.write_text(out)
        (dest/(case+'.diff')).write_text(''.join(difflib.unified_diff(text.splitlines(True),out.splitlines(True),fromfile='original_tt.scs',tofile=file.name)))
        records[case]={'file':str(file),'replaced_subcircuits':names,'baseline_sha256':sha,'variant_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
          'unchanged':'All model cards, capacitors, other blocks, references and external clock/input settings. No retuning of settling-compensation capacitors.',
          'interpretation':'Module ablation changes parasitic loading and, for OTA replacement, gain/bandwidth/CMFB/settling. SNDR changes identify block-group sensitivity, not a unique device mechanism.'}
    (dest/'manifest.json').write_text(json.dumps(records,indent=2));print(json.dumps(records,indent=2))
    return dest
if __name__=='__main__':build()
