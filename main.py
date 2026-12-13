import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import wave, math, random, threading
import numpy as np
SR=22050

def synth(bpm=145,minutes=3,style='Hybrid',seed=42):
    rng=np.random.default_rng(seed); beats=int(minutes*60*bpm/60); spb=60/bpm; n=int(beats*spb*SR)
    out=np.zeros(n,dtype=np.float32)
    def add(pos, sound, gain=1):
        start=int(pos*SR)
        if start>=n:return
        end=min(n,start+len(sound));out[start:end]+=sound[:end-start]*gain
    t=np.arange(int(.42*SR))/SR
    kick=np.sin(2*np.pi*(47*t+90*(1-np.exp(-t*32))/32))*np.exp(-t*17)
    kick+=(rng.standard_normal(len(t))*.13*np.exp(-t*65))
    ht=np.arange(int(.095*SR))/SR
    hat=rng.standard_normal(len(ht))*np.exp(-ht*45)
    clap_t=np.arange(int(.16*SR))/SR
    clap=rng.standard_normal(len(clap_t))*np.exp(-clap_t*25)
    clap=np.concatenate(([0],np.diff(clap)))
    acid_t=np.arange(int(.24*SR))/SR
    freqs=[87.31,103.83,130.81,155.56,174.61]
    acid=[]
    for f in freqs:
        phase=(f*acid_t)%1
        saw=2*phase-1
        # simple moving average softens the bright waveform
        smooth=np.convolve(saw,np.ones(12)/12,'same')
        acid.append((smooth*np.exp(-acid_t*13)).astype(np.float32))
    for b in range(beats):
        progress=b/max(1,beats)
        section=min(4,int(progress*5))
        intensity=[.45,.68,.85,1,.55][section]
        if style=='Hypnotic':intensity*=.8
        if style=='Hard':intensity=min(1,intensity*1.2)
        add(b*spb,kick,.48*intensity)
        if b%4 in (1,3) and section>0:add(b*spb,clap,.075*intensity)
        if section>0:
            add((b+.5)*spb,hat,.09*intensity)
            if section>=2 and b%2==0:add((b+.75)*spb,hat,.04*intensity)
        if section>=1 and b%2==0:
            note=(b//2+seed)%len(acid)
            add((b+.25)*spb,acid[note],(.10 if style=='Hypnotic' else .14)*intensity)
        if section>=2 and b%4==0:
            # decaying sub rumble underneath kick
            rt=np.arange(int(.35*SR))/SR
            rum=np.sin(2*np.pi*43*rt)*np.exp(-rt*9)
            add((b+.3)*spb,rum,.12*intensity)
    # gentle saturation and peak normalization
    out=np.tanh(out*1.5)
    peak=np.max(np.abs(out))
    if peak:out=out/peak*.9
    return (out*32767).astype('<i2')

class App:
 def __init__(self,root):
    self.root=root;root.title('DARKFORGE 2.0 — Techno Generator');root.geometry('550x420');root.configure(bg='#15151d')
    self.bpm=tk.IntVar(value=145);self.minutes=tk.IntVar(value=3);self.style=tk.StringVar(value='Hybrid');self.seed=tk.IntVar(value=42)
    tk.Label(root,text='DARKFORGE 2.0',font=('Segoe UI',24,'bold'),fg='white',bg='#15151d').pack(pady=18)
    tk.Label(root,text='Offline Hypnotic × Hard Techno Generator',fg='#b7a5dc',bg='#15151d').pack()
    panel=tk.Frame(root,bg='#15151d');panel.pack(pady=22)
    for i,(label,var,values) in enumerate([('Style',self.style,['Hybrid','Hypnotic','Hard']),('BPM',self.bpm,[135,140,145,150,155,160]),('Minutes',self.minutes,[3,4,5,6,7,8]),('Seed',self.seed,[1,7,42,99,123,777])]):
        tk.Label(panel,text=label,fg='white',bg='#15151d').grid(row=i,column=0,padx=12,pady=9,sticky='w')
        ttk.Combobox(panel,textvariable=var,values=values,width=19).grid(row=i,column=1,padx=12,pady=9)
    self.btn=tk.Button(root,text='GENERATE + EXPORT WAV',command=self.start,bg='#8e64d6',fg='white',font=('Segoe UI',12,'bold'),padx=18,pady=10)
    self.btn.pack(pady=10)
    self.status=tk.Label(root,text='Ready • No paid API required',fg='#bbb',bg='#15151d');self.status.pack(pady=5)
 def start(self):
    try:
        bpm=int(self.bpm.get());minutes=int(self.minutes.get());seed=int(self.seed.get())
        if not 100<=bpm<=200 or not 1<=minutes<=10:raise ValueError()
    except ValueError:messagebox.showerror('Invalid values','BPM 100–200, duration 1–10 minutes.');return
    path=filedialog.asksaveasfilename(defaultextension='.wav',filetypes=[('WAV audio','*.wav')],initialfile='DARKFORGE_track.wav')
    if not path:return
    self.btn.config(state='disabled');self.status.config(text='Generating... this may take a minute')
    def worker():
        try:
            pcm=synth(bpm,minutes,self.style.get(),seed)
            with wave.open(path,'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(pcm.tobytes())
            self.root.after(0,lambda:self.status.config(text='Saved: '+path))
        except Exception as e:self.root.after(0,lambda:messagebox.showerror('Error',str(e)))
        finally:self.root.after(0,lambda:self.btn.config(state='normal'))
    threading.Thread(target=worker,daemon=True).start()
if __name__=='__main__':
 root=tk.Tk();App(root);root.mainloop()
