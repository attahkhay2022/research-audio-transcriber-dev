import csv, os, queue, threading, traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from .config import ROOT
from .pipeline import run
from .exporter import export

class App:
    def __init__(self,root):
        self.root=root;root.title('Research Audio Transcriber');root.geometry('820x690');root.minsize(700,580)
        self.q=queue.Queue(); self.stop=threading.Event(); self.worker=None;self.last=None
        f=ttk.Frame(root,padding=18);f.pack(fill='both',expand=True);f.columnconfigure(1,weight=1)
        ttk.Label(f,text='Research Audio Transcriber',font=('Segoe UI',20,'bold')).grid(row=0,column=0,columnspan=3,sticky='w')
        ttk.Label(f,text='Local English transcription • Twi review candidates • Word export').grid(row=1,column=0,columnspan=3,sticky='w',pady=(0,14))
        self.audio=tk.StringVar();self.output=tk.StringVar(value=str(ROOT/'output'));self.model=tk.StringVar(value='medium');self.device=tk.StringVar(value='cpu');self.token=tk.StringVar(value=os.getenv('HF_TOKEN',''));self.offset=tk.StringVar(value='0');self.diar=tk.BooleanVar(value=False);self.hybrid=tk.BooleanVar(value=False);self.pitch=tk.BooleanVar(value=False)
        def field(r,name,var,browse=None,secret=False):
            ttk.Label(f,text=name).grid(row=r,column=0,sticky='w',pady=4);ttk.Entry(f,textvariable=var,show='*' if secret else '').grid(row=r,column=1,sticky='ew',padx=8)
            if browse:ttk.Button(f,text='Browse',command=browse).grid(row=r,column=2)
        field(2,'Audio file',self.audio,lambda:self.pick(self.audio,False));field(3,'Output folder',self.output,lambda:self.pick(self.output,True))
        for r,name,var,opts in [(4,'Whisper model',self.model,['small','medium','large-v3','base']),(5,'Hardware',self.device,['cpu','cuda'])]:
            ttk.Label(f,text=name).grid(row=r,column=0,sticky='w',pady=4);ttk.Combobox(f,textvariable=var,values=opts,state='readonly').grid(row=r,column=1,sticky='ew',padx=8)
        field(6,'Timestamp offset (seconds)',self.offset);field(7,'HF token (optional)',self.token,secret=True)
        for r,var,label in [(8,self.diar,'Identify speakers (optional installation + HF token)'),(9,self.pitch,'Estimate male/female voice labels using pitch (requires speakers)'),(10,self.hybrid,'Generate English–Twi and Twi-English review candidates (optional installation)')]:ttk.Checkbutton(f,text=label,variable=var).grid(row=r,column=0,columnspan=3,sticky='w',pady=3)
        self.bar=ttk.Progressbar(f,maximum=100);self.bar.grid(row=11,column=0,columnspan=3,sticky='ew',pady=10)
        self.log=tk.Text(f,height=9,wrap='word',state='disabled');self.log.grid(row=12,column=0,columnspan=3,sticky='nsew');f.rowconfigure(12,weight=1)
        b=ttk.Frame(f);b.grid(row=13,column=0,columnspan=3,sticky='ew',pady=10)
        self.start=ttk.Button(b,text='Start / resume',command=self.launch);self.start.pack(side='left');ttk.Button(b,text='Stop after checkpoint',command=self.stop.set).pack(side='left',padx=5);ttk.Button(b,text='Export reviewed CSV',command=self.review).pack(side='left',padx=5);ttk.Button(b,text='Open output',command=self.open_output).pack(side='right')
        ttk.Label(f,text='Draft outputs require audio verification. Model downloads need internet on first use.',wraplength=750).grid(row=14,column=0,columnspan=3,sticky='w')
        root.after(100,self.poll);root.protocol('WM_DELETE_WINDOW',self.close)
    def pick(self,var,directory):
        p=filedialog.askdirectory() if directory else filedialog.askopenfilename(filetypes=[('Audio / video','*.mp3 *.wav *.m4a *.mp4 *.flac *.ogg *.aac *.webm'),('All files','*.*')]);
        if p:var.set(p)
    def launch(self):
        if self.worker and self.worker.is_alive():return
        try:
            cfg=dict(audio=self.audio.get(),output=self.output.get(),model=self.model.get(),device=self.device.get(),token=self.token.get().strip(),offset=float(self.offset.get()),diarize=self.diar.get(),pitch=self.pitch.get(),hybrid=self.hybrid.get())
            if cfg['offset']<0 or not Path(cfg['audio']).is_file():raise ValueError('Choose an audio file and nonnegative offset.')
            if cfg['pitch'] and not cfg['diarize']:raise ValueError('Enable speaker identification for pitch estimates.')
        except Exception as e:messagebox.showerror('Settings',str(e));return
        self.stop.clear();self.start.config(state='disabled');self.bar['value']=0
        def work():
            try:self.q.put(('done',run(cfg,lambda m:self.q.put(('log',m)),lambda v:self.q.put(('progress',v)),self.stop)))
            except Exception:self.q.put(('error',traceback.format_exc().replace(cfg['token'],'[REDACTED]') if cfg['token'] else traceback.format_exc()))
        self.worker=threading.Thread(target=work,daemon=True);self.worker.start()
    def poll(self):
        try:
            while True:
                k,v=self.q.get_nowait()
                if k=='progress':self.bar['value']=v;continue
                if k=='done':self.last=v;v='Stopped or completed. Check output files and draft status: '+str(v);self.start.config(state='normal')
                if k=='error':self.start.config(state='normal');v='ERROR: '+v
                self.log.config(state='normal');self.log.insert('end',str(v)+'\n');self.log.see('end');self.log.config(state='disabled')
        except queue.Empty:pass
        self.root.after(100,self.poll)
    def open_output(self):
        p=self.last or Path(self.output.get());p.mkdir(parents=True,exist_ok=True);os.startfile(str(p))
    def review(self):
        p=filedialog.askopenfilename(filetypes=[('Review CSV','*.csv')]);
        if not p:return
        try:
            with open(p,encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
            for r in rows:
                if float(r['end'])<float(r['start']):raise ValueError('Invalid time range.')
            rows.sort(key=lambda r:float(r['start']));folder=Path(p).parent
            cp=folder/'checkpoint.json'; partial=True
            # Reviewed export is labelled draft; coverage is not assumed complete.
            export(rows,folder,folder.name,partial,prefix='Reviewed_Transcript');messagebox.showinfo('Exported',str(folder/'Reviewed_Transcript.docx'))
        except Exception as e:messagebox.showerror('Export error',str(e))
    def close(self):
        if self.worker and self.worker.is_alive() and not messagebox.askyesno('Exit','A job is active. Exit now? Only completed checkpoints are saved.'):return
        self.root.destroy()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()
