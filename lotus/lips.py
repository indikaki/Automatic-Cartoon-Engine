"""Estimate lip poses from timed Sinhala syllables and the recorded audio."""
import array, math, wave

def marks(text):
    vowels="අආඇඈඉඊඋඌඑඒඓඔඕඖ"
    small="ාැෑිීුූෙේෛොෝෞෘ්"
    points=[]
    for i,ch in enumerate(text):
        if ch not in vowels and not "ක"<=ch<="ෆ":continue
        nxt=text[i+1:i+2]
        vowel=ch if ch in vowels else nxt if nxt and nxt in small else "අ"
        if ch in "මපබභ":points.append(("seal",.34))
        if vowel=="්":continue
        kind="round" if vowel in "ඔඕඋඌුූොෝෞ" else "wide" if vowel in "එඒඉඊඇඈෙේිීැෑ" else "open"
        points.append((kind,1.45 if vowel in "ාීූෝේෑආඊඌඕඒ" else 1.))
    return points or [("open",1.)]

def poses(path,count,cues,lines):
    jaw=[0.]*count
    shape=[0.]*count
    if not path:return jaw,shape
    with wave.open(str(path)) as w:
        for i in range(count):
            a=array.array("h",w.readframes(1600))
            jaw[i]=math.sqrt(sum(x*x for x in a)/1600)
    for (_,begin,end),line in zip(cues,lines):
        ids=range(max(0,math.ceil(begin*30)),min(count,math.ceil(end*30)))
        if not ids:continue
        ref=max(550,sorted(jaw[i] for i in ids)[int(len(ids)*.83)])
        energy=[min(1.,max(0.,(jaw[i]/ref-.042)*1.16))**.64 for i in ids]
        weights=[.6+.4*a if a>.025 else 0 for a in energy]
        labels=marks(line["text"])
        factor=sum(w for _,w in labels)/max(.01,sum(weights))
        pos=j=0
        for i,amp,weight in zip(ids,energy,weights):
            pos+=weight*factor*.5
            while j+1<len(labels) and pos>=labels[j][1]:
                pos-=labels[j][1];j+=1
            tag=labels[j][0]
            jaw[i]=amp*dict(seal=0.,round=.78,wide=.64,open=1.)[tag]
            shape[i]=dict(seal=0.,round=-1.,wide=1.,open=0.)[tag] if amp else 0.
            pos+=weight*factor*.5
    def smooth(a):
        return [round(.2*a[max(0,i-1)]+.6*x+.2*a[min(count-1,i+1)],4) for i,x in enumerate(a)]
    return smooth([min(1.,x) for x in jaw]),smooth(shape)
