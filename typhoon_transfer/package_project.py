from pathlib import Path
import tarfile,hashlib,json

HERE=Path(__file__).resolve().parent
LOCAL=HERE.parent
DUT=LOCAL/'full_sdm'
PDK=Path('E:/Qoder_proj/sky130_pdk')
BENCH=Path('E:/Qoder_proj/analog-design-bench')
entries=[]
def add(src,dest):
    src=Path(src)
    assert src.is_file(),src
    assert src.suffix.lower() not in {'.pem','.key'},src
    entries.append((src,dest))
for p in sorted(PDK.rglob('*')):
    if p.is_file():add(p,'pdk/'+p.relative_to(PDK).as_posix())
for p in sorted(DUT.iterdir()):
    if p.is_file() and p.suffix.lower() in {'.py','.m','.spi','.json','.md','.txt','.drawio','.png','.csv'}:
        add(p,'project/full_sdm/'+p.name)
for p in sorted((LOCAL/'matlab').glob('*.m')):add(p,'project/matlab/'+p.name)
add(LOCAL/'matlab/README.md','project/matlab/README.md')
add(LOCAL/'matlab/results/lowpower/lowpower_model.mat','project/matlab/results/lowpower/lowpower_model.mat')
for task in ['sky130-telescopic-cascode-ota-pvt-fix','sky130-bootstrap-sampler-fft','sky130-flash-adc-3bit-pvt']:
    for name in ['solution/circuit.spi','instruction.md','task.toml']:
        p=BENCH/'tasks'/task/name
        if p.is_file():add(p,'project/reference_tasks/'+task+'/'+name)
for name in ['LICENSE','LICENSES/CC-BY-NC-4.0.txt','LICENSES/Apache-2.0.txt']:add(BENCH/name,'project/reference_tasks/'+name)
# Compact, immutable ngspice reference data, rather than gigabytes of transient text.
active=json.loads((DUT/'ACTIVE_REVISION.json').read_text())
ref=Path(active['full_run_directory'])
for name in ['samples.csv','metrics.json','run_metadata.json','state_update_fit.json']:
    add(ref/name,'project/reference_ngspice/full_320/'+name)
candidate=Path(active['design_directory'])
add(candidate/'phase_comparison.json','project/reference_ngspice/phase_comparison.json')
for name in ['ota_characterization.json','ota1_pvt.json','model_equivalence.json']:
    if (DUT/'results'/name).exists():add(DUT/'results'/name,'project/reference_ngspice/'+name)

records=[{'path':dest,'bytes':src.stat().st_size,'sha256':hashlib.sha256(src.read_bytes()).hexdigest()} for src,dest in entries]
manifest={'format':1,'source_netlist_sha256':hashlib.sha256((DUT/'sdm3.spi').read_bytes()).hexdigest(),
 'files':records,'excluded':'Old candidate runs, Windows binaries, caches and large raw waveforms; compact final ngspice reference retained.'}
mf=HERE/'source_manifest.json';mf.write_text(json.dumps(manifest,indent=2))
archive=HERE/'sky130_sdm_migration.tar.gz'
with tarfile.open(archive,'w:gz',compresslevel=6) as tar:
    for src,dest in entries:tar.add(src,arcname=dest,recursive=False)
    tar.add(mf,arcname='manifests/source_manifest.json')
print(json.dumps({'archive':str(archive),'archive_bytes':archive.stat().st_size,'files':len(entries),
 'uncompressed_bytes':sum(x['bytes'] for x in records),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest()},indent=2))
