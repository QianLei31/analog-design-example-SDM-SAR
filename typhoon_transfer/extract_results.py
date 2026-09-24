from pathlib import Path
import tarfile,json
here=Path(__file__).resolve().parent
dest=here/'results';dest.mkdir(exist_ok=True)
with tarfile.open(here/'validation_results.tar.gz','r:gz') as src:
    for m in src.getmembers():
        target=(dest/m.name).resolve()
        assert target.is_relative_to(dest.resolve()),m.name
        assert m.isfile() or m.isdir(),m.name
    src.extractall(dest)
summary=json.loads((dest/'project/spectre/results/validation_summary.json').read_text())
assert not any(r['status']=='running' for r in summary['runs'])
clean=[r for r in summary['runs'] if r['case']=='full' and r['status']=='complete']
assert clean and clean[-1]['corrected_samples']['count']==12
assert clean[-1]['corrected_samples']['all_codes_rail_valid']
print('Local report:',dest/'STATUS.md')
print('Original source integrity:',(dest/'manifests/final_source_verification.json').read_text())
print('Clean completed transient:',clean[-1]['tag'],clean[-1]['elapsed_s'])
