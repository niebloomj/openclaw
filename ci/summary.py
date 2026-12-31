import glob, sys, xml.etree.ElementTree as ET
t=f=s=0; bad=[]; classes=[]
for p in glob.glob("apps/android/app/build/test-results/testPlayDebugUnitTest/*.xml"):
    r=ET.parse(p).getroot(); n=int(r.get("tests")); sk=int(r.get("skipped"))
    t+=n; s+=sk; classes.append((r.get("name"), n, int(r.get("failures"))+int(r.get("errors")), sk))
    for c in r.findall("testcase"):
        for e in c.findall("failure")+c.findall("error"):
            f+=1; bad.append(c.get("classname")+"."+c.get("name")+": "+(e.get("message") or "")[:300])
for c in sorted(classes): print("CLASS %s tests=%d failed=%d skipped=%d" % c)
for b in bad: print("FAILED " + b)
print("TOTAL classes=%d tests=%d failed=%d skipped=%d" % (len(classes), t, f, s))
