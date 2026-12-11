

def candidates(model_id, token, device, task=None):
    import torch
    from transformers import WhisperProcessor, WhisperForConditionalGeneration
    p=WhisperProcessor.from_pretrained(model_id,token=token or None)
    m=WhisperForConditionalGeneration.from_pretrained(model_id,token=token or None).to(device).eval()
    def run(audio):
        x=p.feature_extractor(audio,sampling_rate=16000,return_tensors='pt').input_features.to(device)
        kw={'max_new_tokens':200}
        if task: kw['task']=task
        with torch.inference_mode(): y=m.generate(x,**kw)
        return p.batch_decode(y,skip_special_tokens=True)[0].strip()
    return run


