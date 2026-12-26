"""The last screen of a build is in the project folder even if the window closes right away (stand-in model, port 8790)."""
import glob, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
p = Page(f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit")
p.new('Save test'); assert p.wait(p.PLAN, 30)
p.build(); time.sleep(1); assert p.wait("document.querySelector('#run').hidden", 90)
for i in range(4): p.js(f"$$('#left .sc')[{i}].click();await w(200)")
p.close(); time.sleep(.5); f = max(glob.glob(H + "/../../projects-test/save-test-*/project.json"), key=os.path.getmtime); S = json.load(open(f))["screens"]
bad = [s["name"] for s in S if 'class="m ' not in s["html"]]; print("PASS" if not bad and len(S) == 4 else "FAIL", len(S), "screens, missing:", bad)
