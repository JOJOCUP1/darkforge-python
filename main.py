import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import wave, random, threading

SR=44100
N=16
TRACKS=['Kick','Clap','Hat','Acid']
DEFAULT=[[0,4,8,12],[4,12],[2,6,10,14],[0,3,6,10,14]]

class Studio:
    def __init__(self,root):
        self.root=root; root.title('DARKFORGE — Techno Studio'); root.geometry('940x550'); root.configure(bg='#15151e')
        self.bpm=tk.IntVar(value=145); self.bars=tk.IntVar(value=16); self.pattern=[set(a) for a in DEFAULT]
        self.buttons=[]; self.playing=False; self.audio=None
        tk.Label(root,text='DARKFORGE  /  TECHNO STUDIO',fg='#e5d5ff',bg='#15151e',font=('Segoe UI',20,'bold')).pack(pady=(18,5))
        header=tk.Frame(root,bg='#15151e');header.pack(pady=8)
        for label,var,lo,hi in [('BPM',self.bpm,100,180),('Bars',self.bars,4,64)]:
            tk.Label(header,text=label,fg='white',bg='#15151e').pack(side='left',padx=(15,5))
            tk.Spinbox(header,from_=lo,to=hi,textvariable=var,width=6).pack(side='left')
        grid=tk.Frame(root,bg='#15151e');grid.pack(padx=20,pady=20)
        for r,name in enumerate(TRACKS):
            tk.Label(grid,text=name,width=9,anchor='w',fg='#eee',bg='#15151e',font=('Segoe UI',11)).grid(row=r,column=0,padx=6,pady=9)
            line=[]
            for s in range(N):
                b=tk.Button(grid,width=3,height=2,relief='flat',command=lambda r=r,s=s:self.toggle(r,s))
                b.grid(row=r,column=s+1,padx=2,pady=5);line.append(b)
            self.buttons.append(line)
        self.refresh()
        actions=tk.Frame(root,bg='#15151e');actions.pack(pady=12)
        for label,fn in [('Generate',self.generate),('Play',self.play),('Stop',self.stop),('Export WAV',self.export)]:
            tk.Button(actions,text=label,command=fn,bg='#8f64d6',fg='white',activebackground='#ac8be3',relief='flat',font=('Segoe UI',11,'bold'),padx=15,pady=9).pack(side='left',padx=8)
        self.status=tk.Label(root,text='Ready • Original procedural synthesis • No samples required',fg='#a5a0b5',bg='#15151e');self.status.pack(pady=12)
        root.protocol('WM_DELETE_WINDOW',self.close)
    def toggle(self,r,s):
        if s in self.pattern[r]:self.pattern[r].remove(s)
        else:self.pattern[r].add(s)
        self.refresh()
    def refresh(self):
        for r in range(4):
            for s in range(N):self.buttons[r][s].configure(bg='#aa7df0' if s in self.pattern[r] else ('#333341' if s%4==0 else '#24242e'))
    def generate(self):
        self.pattern=[{0,4,8,12},{4,12},{2,6,10,14},{s for s in range(16) if random.random()<.36}]
        if random.random()<.5:self.pattern[2].add(random.choice([3,7,11,15]))
        self.refresh();self.status.configure(text='New pattern generated')
    def render(self):
        bpm=max(100,min(180,int(self.bpm.get())));bars=max(4,min(64,int(self.bars.get())))
        beat=60/bpm; step=beat/4;total=int(bars*4*beat*SR)
        out=np.zeros(total,dtype=np.float64)
        rng=np.random.default_rng(42)
        def add(start,sound):
            ix=int(start*SR)
            if ix>=total:return
            end=min(total,ix+len(sound));out[ix:end]+=sound[:end-ix]
        def kick():
            dur=.42;t=np.arange(int(dur*SR))/SR
            phase=2*np.pi*(47*t+ (115-47)*(.035/(2*np.pi))*2*np.pi*(1-np.exp(-t/.035)))
            return .72*np.sin(phase)*np.exp(-t*12)
        def clap():
            t=np.arange(int(.22*SR))/SR;noise=rng.standard_normal(len(t))
            return .17*noise*np.exp(-t*25)*(np.sin(2*np.pi*35*t)**2+.3)
        def hat():
            t=np.arange(int(.09*SR))/SR;noise=rng.standard_normal(len(t));high=np.concatenate(([0],np.diff(noise)))
            return .09*high*np.exp(-t*50)
        def acid(step_index):
            t=np.arange(int(.20*SR))/SR;notes=[87.31,103.83,116.54,130.81,155.56]
            f=notes[(step_index//3)%len(notes)]
            saw=2*((f*t)%1)-1
            return .13*saw*np.exp(-t*13)
        k=kick()
        for bar in range(bars):
            for s in range(N):
                pos=(bar*16+s)*step
                if s in self.pattern[0]:add(pos,k)
                if s in self.pattern[1]:add(pos,clap())
                if s in self.pattern[2]:add(pos,hat())
                if s in self.pattern[3]:add(pos,acid(s))
        # Simple rumble: delayed low-pass filtered kick with sidechain-like ducking
        rumble=np.zeros_like(out)
        for delay,amp in [(int(.12*SR),.17),(int(.22*SR),.12)]:
            rumble[delay:]+=out[:-delay]*amp
        # low-pass one-pole on rumble
        alpha=2*np.pi*115/(SR+2*np.pi*115)
        filtered=np.empty_like(rumble);z=0.0
        for i,v in enumerate(rumble):
            z+=alpha*(v-z);filtered[i]=z
        out+=filtered
        out=np.tanh(out*1.4)
        peak=max(np.max(np.abs(out)),1e-9)
        return (out/peak*.90*32767).astype('<i2')
    def play(self):
        if self.playing:return
        try:
            import simpleaudio
        except ImportError:
            messagebox.showinfo('Audio playback','Install playback support with: pip install simpleaudio\nWAV export works without it.');return
        def work():
            try:
                data=self.render();self.audio=simpleaudio.play_buffer(data.tobytes(),1,2,SR)
                self.playing=True;self.audio.wait_done()
            except Exception as e:self.root.after(0,lambda:messagebox.showerror('Playback',str(e)))
            finally:self.playing=False
        threading.Thread(target=work,daemon=True).start()
    def stop(self):
        if self.audio:self.audio.stop()
        self.playing=False
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension='.wav',filetypes=[('WAV Audio','*.wav')],initialfile='darkforge_techno.wav')
        if not path:return
        self.status.configure(text='Rendering WAV...');self.root.update_idletasks()
        try:
            data=self.render()
            with wave.open(path,'wb') as f:
                f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(data.tobytes())
            self.status.configure(text='Exported: '+path)
            messagebox.showinfo('Export complete','Saved WAV file:\n'+path)
        except Exception as e:messagebox.showerror('Export error',str(e))
    def close(self):self.stop();self.root.destroy()
if __name__=='__main__':
    root=tk.Tk();Studio(root);root.mainloop()
