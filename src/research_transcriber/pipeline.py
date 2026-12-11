import hashlib, json, re, wave
from pathlib import Path
from .config import ROOT
from .storage import stamp, atomic_json, write_csv, file_digest
from .exporter import export
from .speakers import diarize, attribution, pitch_estimates
from .models import candidates

def run(cfg, log, progress, stop):
    import numpy as np
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio
    source=Path(cfg['audio']); out=Path(cfg['output']); out.mkdir(parents=True,exist_ok=True)
    if not source.is_file():raise ValueError('Select an existing audio file.')
    log('Checking source and settings...')
    identity={k:v for k,v in cfg.items() if k not in ('token','audio','output')}; identity['sha256']=file_digest(source)
    key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()[:14]
    folder=out/(source.stem+'_'+key); folder.mkdir(exist_ok=True)
    cp=folder/'checkpoint.json'; state=json.loads(cp.read_text(encoding='utf-8')) if cp.exists() else {'next':0,'rows':[]}
    log('Output folder: '+str(folder)); log('Decoding audio locally...')
    audio=decode_audio(str(source),sampling_rate=16000); duration=len(audio)/16000
    if duration<=0:raise ValueError('No audio decoded.')
    device=cfg['device']; turns={'exclusive':[],'regular':[]}; estimates={}
    if cfg['diarize']:
        if not cfg['token']:raise ValueError('Speaker diarization requires a Hugging Face token. See README.')
        dp=folder/'diarization.json'
        if dp.exists():turns=json.loads(dp.read_text(encoding='utf-8'))
        else:
            wav=folder/'speaker_input.wav'
            with wave.open(str(wav),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000);f.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
            turns=diarize(wav,cfg['token'],device,log);atomic_json(dp,turns);wav.unlink(missing_ok=True)
        if cfg['pitch']: estimates=pitch_estimates(audio,turns['exclusive'])
    if stop.is_set():return folder
    log('Loading Whisper '+cfg['model']+' on '+device+'...')
    model=WhisperModel(cfg['model'],device=device,compute_type='int8' if device=='cpu' else 'float16',download_root=str(ROOT/'models'/'faster-whisper'))
    kasa=nebula=None
    if cfg['hybrid']:
        log('Loading optional Twi models; both outputs are review candidates, not verified translations.')
        kasa=candidates('Kennethdot/kasanoma_whisper',cfg['token'],device,'transcribe')
        nebula=candidates('adwumatech-ai/nebula-st-whisper-twi-en',cfg['token'],device)
    offset=cfg['offset']; rows=state['rows']; start=int(state['next']); chunk=300*16000
    log(f'Audio duration {stamp(duration)}; resuming at {stamp(start/16000)}.')
    for i in range(start,len(audio),chunk):
        if stop.is_set():break
        # Short overlapping context around each five-minute checkpoint; midpoint ownership prevents most duplicates.
        left=max(0,i-2*16000); right=min(len(audio),i+chunk+2*16000); base=left/16000
        segs,_=model.transcribe(audio[left:right],task='translate',beam_size=5,vad_filter=True,condition_on_previous_text=False,multilingual=True)
        new=[]
        for s in segs:
            a=max(0,base+s.start); b=min(duration,base+s.end)
            if not i/16000 <= (a+b)/2 < min(len(audio),i+chunk)/16000:continue
            text=s.text.strip()
            if not text:continue
            sid,mixed=attribution(a,b,turns['exclusive']); _,overlap=attribution(a,b,turns['regular']); voice,hz=estimates.get(sid,('Speaker (voice uncertain)',''))
            notes=[]
            if s.avg_logprob < -0.8 or s.no_speech_prob>0.5 or s.compression_ratio>2.4:notes.append('Low-confidence speech; check audio')
            if mixed or overlap:notes.append('Multiple speakers may occur in this segment')
            if re.search('[ɛɔƐƆ]',text):notes.append('Possible untranslated Twi; review')
            r=dict(start=round(a+offset,3),end=round(b+offset,3),speaker=sid,voice_label=voice,english=text,notes='; '.join(notes),median_pitch_hz=hz,mixed_candidate='',twi_english_candidate='')
            if kasa and b-a<=28:
                clip=audio[int(a*16000):int(b*16000)]
                if len(clip)>1600:
                    r['mixed_candidate']=kasa(clip);r['twi_english_candidate']=nebula(clip)
                    r['notes']+='; ' if r['notes'] else '';r['notes']+='Compare alternative model outputs in review CSV; Twi translation unverified'
            elif kasa:r['notes']+='; Twi candidate skipped (segment too long)'
            new.append(r)
        rows.extend(new);state={'next':min(i+chunk,len(audio)),'rows':rows};atomic_json(cp,state)
        write_csv(folder/'review.csv',rows);export(rows,folder,source.stem,state['next']<len(audio))
        progress(100*state['next']/len(audio));log(f'Checkpoint saved: {stamp(state["next"]/16000)} / {stamp(duration)}')
    if not rows:log('No speech output yet.');return folder
    # Re-export even when the checkpoint was already complete.
    if not (folder/'review.csv').exists():write_csv(folder/'review.csv',rows)
    export(rows,folder,source.stem,state['next']<len(audio));return folder


