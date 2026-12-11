import csv, hashlib, json
FIELDS = ['start','end','speaker','voice_label','english','notes','mixed_candidate','twi_english_candidate','median_pitch_hz']

def stamp(t):
    h,r=divmod(max(0,int(float(t))),3600); m,s=divmod(r,60)
    return f'{h:02}:{m:02}:{s:02}'


def atomic_json(path, obj):
    tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(path)


def write_csv(path, rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,extrasaction='ignore'); w.writeheader(); w.writerows(rows)


def file_digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()


