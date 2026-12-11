import wave

def diarize(wav, token, device, log):
    import torch, numpy as np
    from pyannote.audio import Pipeline
    log('Loading speaker diarization model (first run downloads weights).')
    pipe=Pipeline.from_pretrained('pyannote/speaker-diarization-community-1',token=token)
    if pipe is None: raise RuntimeError('Speaker model unavailable: accept model terms and check token.')
    pipe.to(torch.device(device))
    # Pass waveform in memory to avoid platform-specific torchcodec decoder issues.
    with wave.open(str(wav),'rb') as f: x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('float32')/32768
    out=pipe({'waveform':torch.from_numpy(x).unsqueeze(0),'sample_rate':16000})
    def turns(a): return [[float(t.start),float(t.end),str(s)] for t,_,s in a.itertracks(yield_label=True)]
    return {'exclusive':turns(out.exclusive_speaker_diarization),'regular':turns(out.speaker_diarization)}


def attribution(a,b,turns):
    scores={}
    for x,y,s in turns:
        overlap=max(0,min(b,y)-max(a,x))
        if overlap: scores[s]=scores.get(s,0)+overlap
    if not scores:return 'Unknown',False
    order=sorted(scores,key=scores.get,reverse=True)
    return order[0],len(order)>1 and scores[order[1]]>0.2


def pitch_estimates(audio, turns):
    import numpy as np, parselmouth
    values={}
    for a,b,s in turns:
        if b-a<1 or len(values.get(s,[]))>=25:continue
        sample=audio[int(a*16000):int(min(b,a+5)*16000)]
        if len(sample)<16000:continue
        p=parselmouth.Sound(sample,sampling_frequency=16000).to_pitch(pitch_floor=65,pitch_ceiling=400)
        x=p.selected_array['frequency']; x=x[x>0]
        if len(x)>20:values.setdefault(s,[]).append(float(np.median(x)))
    result={}
    for s,v in values.items():
        if len(v)<3:continue
        med=float(np.median(v)); label='Speaker (voice uncertain)'
        if np.percentile(v,75)<145:label='Speaker Male (estimated)'
        elif np.percentile(v,25)>205:label='Speaker Female (estimated)'
        result[s]=(label,round(med,1))
    return result


