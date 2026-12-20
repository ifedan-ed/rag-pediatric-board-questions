"""Generate manuscript figures from the original August records. Requires matplotlib."""
import csv,math
from pathlib import Path
from decimal import Decimal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator
root=Path(__file__).resolve().parents[1]
out=root/'results'
out.mkdir(exist_ok=True)
with (root/'data/answers.csv').open() as f:
    data={(r['model'],r['qid'],r['condition']):r for r in csv.DictReader(f) if r['run']=='august_2026'}
assert len(data)==6000
stats={}
for m in sorted(set(k[0] for k in data)):
    rows=[[data[m,q,c] for c in ('direct','retrieval')] for model,q,arm in data if model==m and arm=='direct']
    assert len(rows)==300
    d,r=[sum(int(x['correct']) for x in col) for col in zip(*rows)]
    a,b=[sum(x['correct']=='1' and y['correct']=='0' for x,y in pairs) for pairs in (rows,[(y,x) for x,y in rows])]
    p=min(1,2*sum(math.comb(a+b,i) for i in range(min(a,b)+1))/2**(a+b))
    u,v=[sum(Decimal(x['cost_usd']) for x in col)*1000/n for col,n in zip(zip(*rows),(d,r))]
    stats[m]=dict(model=m,direct_n=d,retrieval_n=r,lost=a,gained=b,adjusted_p=min(1,p*10),direct_usd=u,retrieval_usd=v,ratio=v/u)
with (out/'figure_values.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=next(iter(stats.values())))
    w.writeheader()
    w.writerows(stats.values())
plt.rcParams.update({'font.size':8.7,'font.family':'DejaVu Sans','text.color':'#172d40','axes.labelcolor':'#172d40','xtick.color':'#334659','ytick.color':'#172d40'})
blue,red,gray='#005b8f','#ac402f','#384855'
for fig in (1,2,3):
    order=sorted(stats,key=lambda k:-stats[k]['direct_usd' if fig==3 else 'direct_n'])
    f=plt.figure(figsize=(7.2,4.8 if fig==2 else 4.4))
    ax=f.add_axes([.261,.15,.46,.725])
    ax.set_ylim(9.6,-.6)
    ax.set_yticks(range(10),order)
    ax.tick_params(length=0,pad=5)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#d9e1e6',lw=.55)
    if fig==3:
        ax.set_xscale('log')
        ax.set_xticks([.1,.2,.5,1,2,5,10],['0.10','0.20','0.50','1','2','5','10'])
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xlim(.069,14)
    elif fig==2:
        ax.set_xlim(-37,37)
        ax.set_xticks(range(-30,31,10),[str(abs(i)) for i in range(-30,31,10)])
        ax.axvline(0,color=gray,lw=.8)
    else:
        ax.set_xlim(59,96)
        ax.set_xticks(range(60,96,5))
    ax.set_xlabel(['Accuracy (%)','Number of answers','US dollars per 1000 correct answers (log scale)'][fig-1],labelpad=7)
    legend=['Direct','With retrieval'] if fig!=2 else ['Correct to incorrect','Incorrect to correct']
    handles=[Line2D([],[],color='none',marker='o' if fig!=2 else 's',mec=c,mfc='white' if fig!=2 and i==0 else c,ms=5.5,mew=1.3) for i,c in enumerate([red if fig==2 else gray,blue])]
    ax.legend(handles,legend,loc='lower center',bbox_to_anchor=(.5,1.015),ncol=2,frameon=False,handlelength=.8,columnspacing=1.4,fontsize=8)
    cols=[['Direct','RAG','Δ pp'],['Lost','Gained','Adj P'],['Direct','RAG','Ratio']][fig-1]
    positions=[1.168,1.355,1.55]
    for x,label in zip(positions,cols):
        ax.text(x,-1.03,label,ha='right',va='center',transform=ax.get_yaxis_transform(),fontsize=8.2,weight='bold')
    for i,m in enumerate(order):
        s=stats[m]
        if i%2==0: ax.axhspan(i-.5,i+.5,color='#f2f6f8',lw=0,zorder=-2,xmin=0,xmax=1.57,clip_on=False)
        if fig==2:
            a,b,p=s['lost'],s['gained'],s['adjusted_p']
            ax.barh(i,-a,.53,color=red)
            ax.barh(i,b,.53,color=blue)
            values=[a,b,'>.99' if p>.99 else f'{p:.2f}'.lstrip('0')]
        else:
            if fig==1:
                a,b=s['direct_n']/3,s['retrieval_n']/3
                values=[f'{a:.1f}',f'{b:.1f}',f'{b-a:+.1f}' if b!=a else '0.0']
            else:
                a,b=float(s['direct_usd']),float(s['retrieval_usd'])
                values=[f'{a:.2f}',f'{b:.2f}',f'{b/a:.1f}×']
            ax.plot([a,b],[i-.117,i+.117],color='#768d9d',lw=1.25)
            ax.plot(a,i-.117,'o',mfc='white',mec=gray,mew=1.2,ms=5)
            ax.plot(b,i+.117,'o',color=blue,ms=5)
        for x,v in zip(positions,values):
            ax.text(x,i,str(v),ha='right',va='center',transform=ax.get_yaxis_transform(),fontsize=8.3)
    f.savefig(out/f'fig{fig}_rev2.png',dpi=600,facecolor='white')
    plt.close(f)
