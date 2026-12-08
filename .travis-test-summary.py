# Prints a per-module surefire summary and every skipped test with its reason,
# so the totals and skip report are the last output of each Travis job.
import glob
import os
import xml.etree.ElementTree as ET

keys = ("tests", "failures", "errors", "skipped")
tot = dict.fromkeys(keys, 0)
mods = {}
skips = []
for f in sorted(glob.glob("**/surefire-reports/TEST-*.xml", recursive=True)):
    r = ET.parse(f).getroot()
    mod = f.split("/target/")[0]
    m = mods.setdefault(mod, dict.fromkeys(keys, 0))
    for k in keys:
        v = int(r.get(k, 0) or 0)
        tot[k] += v
        m[k] += v
    for tc in r.iter("testcase"):
        s = tc.find("skipped")
        if s is not None:
            skips.append("%s / %s.%s: %s" % (mod, tc.get("classname"), tc.get("name"),
                                             s.get("message") or "(no message)"))
print("===== SEAL TEST SUMMARY (JDK %s) =====" % os.environ.get("JDK"))
for mod, m in sorted(mods.items()):
    print("%-50s Tests run: %d, Failures: %d, Errors: %d, Skipped: %d"
          % (mod, m["tests"], m["failures"], m["errors"], m["skipped"]))
print("TOTAL Tests run: %d, Failures: %d, Errors: %d, Skipped: %d, Passed: %d"
      % (tot["tests"], tot["failures"], tot["errors"], tot["skipped"],
         tot["tests"] - tot["failures"] - tot["errors"] - tot["skipped"]))
print("Skipped tests (%d):" % len(skips))
for s in skips:
    print("  SKIPPED " + s)
