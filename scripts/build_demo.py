"""Build the same standalone demo for direct use and GitHub Pages."""
from pathlib import Path
import re,sys

ROOT=Path(__file__).resolve().parents[1]
def build():
    def read(name):return (ROOT/'dist'/name).read_text(encoding='utf-8')
    def inline(name):
        code=re.sub(r'^import[^\n]+\n','',read(name),flags=re.M)
        return re.sub(r'^export\s+','',code,flags=re.M)
    data=read('demo-data.json')
    app=inline('app.js').replace("await (await fetch('demo-data.json')).json()",'structuredClone(BUNDLED_DEMO)')
    # Explicitly select browser-only mode; server boot failures must not expose cached demo data.
    app=app.replace('const STATIC_BROWSER_DEMO = false;','const STATIC_BROWSER_DEMO = true;')
    script='const BUNDLED_DEMO = '+data+';\n'+inline('core.js')+'\nconst e=escapeHtml;\n'+inline('workspace.js')+'\n'+inline('pilot.js')+'\n'+inline('pilot-report.js')+'\n'+inline('accounts.js')+'\n'+inline('provenance.js')+'\n'+app
    html=read('index.html')
    html=re.sub(r'  <link rel="icon"[^\n]+\n','',html)
    html=html.replace('  <link rel="stylesheet" href="styles.css">','  <style>'+read('styles.css')+'\n'+read('refinements.css')+'</style>')
    html=html.replace('  <link rel="stylesheet" href="refinements.css">','')
    return html.replace('  <script type="module" src="app.js"></script>','  <script type="module">'+script.replace('</script','<\\/script')+'</script>')
if __name__=='__main__':
    html=build()
    for relative in ('Pharma_Evidence_Demo.html','docs/index.html'):
        target=ROOT/relative
        if '--check' in sys.argv:
            if target.read_text(encoding='utf-8')!=html:raise SystemExit('Rebuild required: '+relative)
        else:
            target.parent.mkdir(exist_ok=True);target.write_text(html,encoding='utf-8')
    print('Standalone demo and GitHub Pages are in sync.')
