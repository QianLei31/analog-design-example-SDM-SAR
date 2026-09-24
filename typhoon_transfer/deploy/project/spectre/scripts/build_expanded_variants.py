"""Eight frozen module-group counterfactuals for SNDR/HD3 attribution."""
from pathlib import Path
import re,json,hashlib,difflib
from build_ideal_variants import ROOT,HERE,OTA,SW
CASES=['ideal_ota1','ideal_all_otas','ideal_samplers','ideal_comparator_cores','ideal_feedback_switches','ideal_all_sc_switches','ideal_otas_and_sc','ideal_analog_chain']
VA='''`include "constants.vams"
`include "disciplines.vams"
module ideal_cmp_core_v1(clk,sp,sn,rp,rn,op,on,vdd,vss);
inout clk,sp,sn,rp,rn,op,on,vdd,vss;
electrical clk,sp,sn,rp,rn,op,on,vdd,vss;
parameter real td=1n, tr=100p;
integer bp,bn;
analog begin
 @(initial_step) begin bp=1; bn=1; end
 @(cross(V(clk,vss)-0.9,+1)) begin
  if (V(sp,sn)>=V(rp,rn)) begin bp=1; bn=0; end
  else begin bp=0; bn=1; end
 end
 @(cross(V(clk,vss)-0.9,-1)) begin bp=1; bn=1; end
 V(op,vss) <+ V(vdd,vss)*transition(bp,td,tr,tr);
 V(on,vss) <+ V(vdd,vss)*transition(bn,td,tr,tr);
end
endmodule
'''
TG='''subckt ideal_tg_ablation (a b en enb vdd vss)
S (a b en vss) relay vt1=0.89 vt2=0.91 rclosed=1 ropen=1e12 isnoisy=no
ends ideal_tg_ablation
'''
def block_pattern(name):return r'^subckt '+re.escape(name)+r' \([^\n]+\)\n.*?^ends '+re.escape(name)+r'[^\S\r\n]*$'
def replace_block(text,name,replacement):
 text,n=re.subn(block_pattern(name),lambda m:replacement,text,flags=re.M|re.S);assert n==1,(name,n);return text
def edit_switches(text,name,predicate):
 found=re.search(block_pattern(name),text,flags=re.M|re.S);assert found
 lines=found[0].splitlines();count=0
 for i,line in enumerate(lines):
  m=re.match(r'^(X\S+) (\([^\n]+\)) (tg|tgsmall)[ \t]*$',line)
  if m and predicate(m[1]):lines[i]=m[1]+' '+m[2]+' ideal_tg_ablation';count+=1
 assert count>0,(name,predicate)
 return replace_block(text,name,'\n'.join(lines)),count
def main():
 dest=HERE/'ideal_variants';dest.mkdir(exist_ok=True);va=dest/'ideal_cmp_core_v1.va';va.write_text(VA)
 original=(HERE/'models/sky130_sdm_tt.scs').read_text();basehash=hashlib.sha256((HERE/'models/sky130_sdm_tt.scs').read_bytes()).hexdigest();records={}
 for case in CASES:
  text=original;changes=[]
  otas=['ota1'] if case=='ideal_ota1' else (['ota1','ota2','ota3'] if case in ['ideal_all_otas','ideal_otas_and_sc','ideal_analog_chain'] else [])
  for name in otas:text=replace_block(text,name,OTA.format(name=name));changes.append(name)
  allsc=case in ['ideal_all_sc_switches','ideal_otas_and_sc','ideal_analog_chain']
  if case=='ideal_samplers' or allsc:
   for name in ['boot_switch','boot_switch2','boot_switch3']:text=replace_block(text,name,SW.format(name=name));changes.append(name)
  if case=='ideal_feedback_switches':
   text,n=edit_switches(text,'int1',lambda x:bool(re.fullmatch(r'X(?:VP|VN|NP|NN)\d+',x)));assert n==28
   text+='\n'+TG;changes.append('28 first-stage feedback-reference switches')
  if allsc:
   for name in ['int1','int2','int3','csum']:
    text,n=edit_switches(text,name,lambda x:True);changes.append('%s: %d analog TG switches'%(name,n))
   text+='\n'+TG
  ahdl=[]
  if case in ['ideal_comparator_cores','ideal_analog_chain']:
   text=replace_block(text,'cmp4','subckt cmp4 (clk sp sn rp rn op on vdd vss)\nXIDEAL (clk sp sn rp rn op on vdd vss) ideal_cmp_core_v1\nends cmp4')
   text=text.replace('simulator lang=spectre\n','simulator lang=spectre\nahdl_include "'+str(va)+'"\n',1)
   ahdl=[{'path':str(va),'sha256':hashlib.sha256(va.read_bytes()).hexdigest()}];changes.append('7 clocked comparator cores; ladder/SR latches/encoder retained')
  file=dest/(case+'.scs');file.write_text(text)
  (dest/(case+'.diff')).write_text(''.join(difflib.unified_diff(original.splitlines(True),text.splitlines(True),fromfile='original_tt.scs',tofile=file.name)))
  records[case]={'file':str(file),'replaced_subcircuits':changes,'baseline_sha256':basehash,'variant_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'ahdl_files':ahdl,
   'unchanged':'All capacitors, external clocks/references/input and unselected blocks. Digital phase generator/DWA remain transistor-level even in ideal_analog_chain.',
   'interpretation':'Group ablation also changes loading and settling. Comparator core samples at clk rising 0.9V, delays by1ns, edges100ps, precharges both outputs on falling edge.'}
 (dest/'manifest.json').write_text(json.dumps(records,indent=2));print(json.dumps({k:v['replaced_subcircuits'] for k,v in records.items()},indent=2))
if __name__=='__main__':main()
