import sqlite3, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch
DB, OUT = sys.argv[1], sys.argv[2]
for f in fm.findSystemFonts():
    if "Inter" in f: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family":"Inter","axes.edgecolor":"#d0d0d0","axes.linewidth":0.8,
  "xtick.color":"#666666","ytick.color":"#666666","axes.labelcolor":"#666666","text.color":"#191919"})
TXT, SUB, GRID, BLUE, RED, GREY = "#191919","#666666","#e8e8e8","#257de0","#dc3c3d","#b8b8b8"
con=sqlite3.connect(DB); q=lambda s: con.execute(s).fetchall()

won_rev=q("select sum(close_value) from deals where deal_stage='Won'")[0][0]
wr=q("select 100.0*sum(deal_stage='Won')/count(*) from deals where deal_stage in ('Won','Lost')")[0][0]
cyc_w,cyc_l=[r[0] for r in q("select avg(cycle_days) from deals where deal_stage in ('Won','Lost') group by deal_stage order by deal_stage desc")]
open_n=q("select count(*) from deals where deal_stage='Engaging'")[0][0]
stalled,stalled_val=q("select count(*), sum(pr.sales_price) from deals d join products pr using(product) where d.days_open>90")[0]
age=q("select case when days_open<=30 then '0-30 days' when days_open<=90 then '31-90 days' else '90+ days' end b,count(*) from deals where deal_stage='Engaging' group by 1 order by min(days_open)")
cyc=q("select case when cycle_days<=30 then '0-30' when cycle_days<=60 then '31-60' when cycle_days<=90 then '61-90' else '90+' end b,count(*),100.0*sum(deal_stage='Won')/count(*) from deals where deal_stage in ('Won','Lost') group by 1 order by min(cycle_days)")
reps=q("""select t.sales_agent,t.regional_office,count(*) filter (where d.deal_stage in ('Won','Lost')),
 100.0*count(*) filter (where d.deal_stage='Won')/nullif(count(*) filter (where d.deal_stage in ('Won','Lost')),0),
 coalesce(sum(d.close_value) filter (where d.deal_stage='Won'),0), count(*) filter (where d.days_open>90)
 from sales_teams t join deals d on d.sales_agent=t.sales_agent group by 1,2 order by 5 desc limit 10""")
prod=q("select product,sum(case when deal_stage='Won' then close_value else 0 end),100.0*sum(deal_stage='Won')/count(*) from deals where deal_stage in ('Won','Lost') group by 1 order by 2 desc")
qtr=q("select close_quarter,sum(case when deal_stage='Won' then close_value else 0 end),100.0*sum(deal_stage='Won')/count(*) from deals where deal_stage in ('Won','Lost') group by 1 order by 1")

fig=plt.figure(figsize=(19.2,10.8),dpi=100,facecolor="white")
fig.text(0.03,0.95,"Where B2B deals stall",fontsize=30,weight="bold",va="top")
fig.text(0.03,0.905,"Sales pipeline review  ·  8,800 opportunities engaged Oct 2016 to Dec 2017  ·  35 reps, 3 regional offices, 7 products",fontsize=14,color=SUB,va="top")
fig.text(0.97,0.95,"Data: Maven Analytics, CRM Sales Opportunities (public domain, fictional company)\nOpen-deal age measured at Dec 31, 2017, the last date in the data",fontsize=11,color=SUB,va="top",ha="right",linespacing=1.5)

def money(v):
    return f"${v/1e6:.1f}M" if v>=1e6 else f"${v/1e3:.0f}K"
kpis=[("Won revenue",money(won_rev),"4,238 deals won",TXT),
      ("Win rate",f"{wr:.1f}%","of 6,711 closed deals",TXT),
      ("Average sales cycle",f"{cyc_w:.0f} days",f"won deals (lost deals: {cyc_l:.0f} days)",TXT),
      ("Open deals",f"{open_n:,}","still in Engaging",TXT),
      ("Stalled 90+ days",f"{stalled:,}",f"{100*stalled/open_n:.0f}% of open deals  ·  {money(stalled_val)} at list price",RED)]
w=0.94/5
for i,(lab,val,sub,col) in enumerate(kpis):
    x=0.03+i*w
    ax=fig.add_axes([x,0.70,w-0.012,0.16]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0,0),1,1,boxstyle="round,pad=0,rounding_size=0.06",transform=ax.transAxes,
        facecolor="#f6f6f6",edgecolor=(RED if col==RED else "#f6f6f6"),linewidth=1.5))
    ax.text(0.06,0.80,lab,fontsize=14,color=SUB,transform=ax.transAxes)
    ax.text(0.06,0.38,val,fontsize=34,weight="bold",color=col,transform=ax.transAxes)
    ax.text(0.06,0.12,sub,fontsize=11.5,color=SUB,transform=ax.transAxes)

def style(ax,title,sub=None):
    ax.set_title(title,loc="left",fontsize=16,weight="bold",pad=(30 if sub else 12),color=TXT)
    if sub: ax.text(0,1.02,sub,transform=ax.transAxes,fontsize=12,color=SUB,va="bottom")
    for s in ("top","right","left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0,labelsize=12)

# Row 2 left: open deals by age
ax=fig.add_axes([0.10,0.40,0.37,0.22])
labs=[a[0] for a in age][::-1]; vals=[a[1] for a in age][::-1]
cols=[RED if l=="90+ days" else GREY for l in labs]
ax.barh(labs,vals,color=cols,height=0.55)
for y,v in enumerate(vals): ax.text(v+15,y,f"{v:,}",va="center",fontsize=13,color=TXT,weight=("bold" if labs[y]=="90+ days" else "normal"))
ax.set_xlim(0,max(vals)*1.12); ax.xaxis.set_visible(False); ax.spines["bottom"].set_visible(False)
style(ax,"Open deals by days in Engaging","Almost every open deal has sat for more than 90 days")

# Row 2 right: win rate by cycle length
ax=fig.add_axes([0.53,0.40,0.44,0.22])
ramp=["#84b9f3","#519ced","#257de0","#1757ac"]
xs=[c[0]+" days" for c in cyc]; ys=[c[2] for c in cyc]
ax.bar(xs,ys,color=ramp,width=0.55)
for i,(c,y) in enumerate(zip(cyc,ys)): ax.text(i,y+1.2,f"{y:.0f}%",ha="center",fontsize=13,color=TXT,weight="bold"); ax.text(i,3,f"{c[1]:,} deals",ha="center",fontsize=10.5,color="white")
ax.set_ylim(0,85); ax.yaxis.set_visible(False)
style(ax,"Win rate by sales cycle length (closed deals)","Deals that close inside 30 days are mostly quick losses")

# Row 3 left: rep table
ax=fig.add_axes([0.03,0.04,0.40,0.29]); ax.axis("off")
ax.set_title("Top 10 reps by won revenue",loc="left",fontsize=16,weight="bold",pad=12,color=TXT)
hdr=["Rep","Office","Closed","Win rate","Won revenue","Stalled"]; xp=[0.0,0.36,0.55,0.70,0.86,0.99]; al=["left","left","right","right","right","right"]
for h,x,a in zip(hdr,xp,al): ax.text(x,0.95,h,fontsize=12,color=SUB,ha=a,transform=ax.transAxes,weight="bold")
ax.plot([0,0.99],[0.91,0.91],color=GRID,lw=1,transform=ax.transAxes)
for i,r in enumerate(reps):
    y=0.83-i*0.087
    cells=[r[0],r[1],f"{r[2]:,}",f"{r[3]:.1f}%",money(r[4]) if r[4]>=1e6 else f"${r[4]/1e3:,.0f}K",f"{r[5]:,}"]
    for c,x,a,j in zip(cells,xp,al,range(6)):
        ax.text(x,y,c,fontsize=12.5,ha=a,transform=ax.transAxes,color=(RED if j==5 and r[5]>=80 else TXT),weight=("bold" if j==5 and r[5]>=80 else "normal"))
ax.text(0,-0.04,"Red: 80 or more stalled deals",fontsize=10.5,color=SUB,transform=ax.transAxes)

# Row 3 middle: product revenue
ax=fig.add_axes([0.575,0.04,0.17,0.27])
pl=[p[0] for p in prod][::-1]; pv=[p[1] for p in prod][::-1]; pw=[p[2] for p in prod][::-1]
ax.barh(pl,pv,color=BLUE,height=0.6)
for y,(v,w_) in enumerate(zip(pv,pw)): ax.text(v+4e4,y,f"{money(v)}  ·  {w_:.0f}%",va="center",fontsize=11,color=TXT)
ax.set_xlim(0,max(pv)*1.55); ax.xaxis.set_visible(False); ax.spines["bottom"].set_visible(False)
style(ax,"Won revenue by product","Label: revenue  ·  win rate")

# Row 3 right: quarter trend
ax=fig.add_axes([0.80,0.08,0.17,0.23])
ql=[r[0].replace("2017-","")+f"\n{r[2]:.0f}% win" for r in qtr]; qv=[r[1] for r in qtr]
ax.bar(ql,qv,color=BLUE,width=0.55)
for i,(v,w_) in enumerate(zip(qv,[r[2] for r in qtr])):
    ax.text(i,v+6e4,money(v),ha="center",fontsize=12,weight="bold",color=TXT)
ax.set_ylim(0,max(qv)*1.2); ax.yaxis.set_visible(False)
style(ax,"Won revenue by quarter, 2017","Q1 covers March only")
fig.savefig(OUT,dpi=100,facecolor="white")
print("saved",OUT)
