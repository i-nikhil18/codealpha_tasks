"""Task 3: Visualize historical development in 142 countries."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs'; OUT.mkdir(exist_ok=True)
df=pd.read_csv(ROOT/'data'/'gapminder.csv')
assert not df.isna().any().any() and not df.duplicated(['country','year']).any()
assert (df[['pop','lifeExp','gdpPercap']]>0).all().all()
first,last=int(df.year.min()),int(df.year.max())
start=df[df.year==first]; end=df[df.year==last]
# Every country counts equally in this average; population is not a weight.
trend=df.groupby(['continent','year'],as_index=False).lifeExp.mean()
world=df.groupby('year').lifeExp.mean()
comparison=trend.pivot(index='continent',columns='year',values='lifeExp')[[first,last]]
comparison['gain']=comparison[last]-comparison[first]
comparison.sort_values('gain',ascending=False).to_csv(OUT/'continent_summary.csv')
colors={'Africa':'#D97706','Americas':'#2563EB','Asia':'#0D9488','Europe':'#7C3AED','Oceania':'#DB2777'}
fig,axs=plt.subplots(2,2,figsize=(13,9),layout='constrained')
fig.suptitle(f'Global development | {first}–{last}',fontsize=22,fontweight='bold')
for name,g in trend.groupby('continent'):
    axs[0,0].plot(g.year,g.lifeExp,marker='o',ms=3,label=name,color=colors[name])
axs[0,0].set(title='01  Life expectancy trends',ylabel='Mean life expectancy (years)',xlabel='Year'); axs[0,0].legend(fontsize=8,ncol=2)
for name,g in end.groupby('continent'):
    axs[0,1].scatter(g.gdpPercap,g.lifeExp,s=22,alpha=.7,color=colors[name],label=name)
axs[0,1].set(xscale='log',title=f'02  Income and life expectancy | {last}',xlabel='GDP per capita (log scale)',ylabel='Life expectancy (years)')
order=comparison.sort_values('gain'); axs[1,0].barh(order.index,order.gain,color=[colors[c] for c in order.index]); axs[1,0].bar_label(axs[1,0].containers[0],fmt='%.1f',padding=3); axs[1,0].set(title='03  Gains in mean life expectancy',xlabel='Years gained'); axs[1,0].set_xlim(0,order.gain.max()*1.2)
india=df[df.country=='India']; axs[1,1].plot(india.year,india.lifeExp,color='#0D9488',marker='o',label='India'); axs[1,1].plot(world.index,world.values,color='#64748B',ls='--',label='All countries (mean)'); axs[1,1].set(title='04  India compared with all countries',xlabel='Year',ylabel='Life expectancy (years)'); axs[1,1].legend(fontsize=9)
for ax in axs.flat:
    ax.spines[['top','right']].set_visible(False); ax.grid(alpha=.18,axis='y'); ax.set_axisbelow(True)
fig.savefig(OUT/'development_dashboard.png',dpi=170); plt.close(fig)
# Interactive dashboard: hover, zoom and export; Plotly JS embedded for offline use.
fig=make_subplots(rows=2,cols=2,subplot_titles=('Life expectancy by continent',f'Income vs life expectancy ({last})','Life expectancy gains','India vs all-country mean'),horizontal_spacing=.13,vertical_spacing=.17)
for name,g in trend.groupby('continent'):
    fig.add_trace(go.Scatter(x=g.year,y=g.lifeExp,name=name,legendgroup=name,mode='lines+markers',line=dict(color=colors[name])),row=1,col=1)
for name,g in end.groupby('continent'):
    fig.add_trace(go.Scatter(x=g.gdpPercap,y=g.lifeExp,text=g.country,name=name,legendgroup=name,showlegend=False,mode='markers',marker=dict(color=colors[name],opacity=.7),hovertemplate='%{text}<br>GDP per capita: %{x:,.0f}<br>Life expectancy: %{y:.1f}<extra></extra>'),row=1,col=2)
fig.add_trace(go.Bar(x=order.gain,y=order.index,orientation='h',marker_color=[colors[c] for c in order.index],text=order.gain.round(1),textposition='auto',showlegend=False),row=2,col=1)
fig.add_trace(go.Scatter(x=india.year,y=india.lifeExp,name='India',line=dict(color='#0D9488')),row=2,col=2)
fig.add_trace(go.Scatter(x=world.index,y=world.values,name='All-country mean',line=dict(color='#64748B',dash='dash')),row=2,col=2)
fig.update_xaxes(title_text='Year',row=1,col=1); fig.update_yaxes(title_text='Years',row=1,col=1)
fig.update_xaxes(type='log',title_text='GDP per capita (log scale)',row=1,col=2); fig.update_yaxes(title_text='Years',row=1,col=2)
fig.update_xaxes(title_text='Years gained',row=2,col=1); fig.update_xaxes(title_text='Year',row=2,col=2); fig.update_yaxes(title_text='Years',row=2,col=2)
fig.update_layout(title=f'Global development | {first}–{last} • {df.country.nunique()} countries',template='plotly_white',height=780,margin=dict(t=100,b=55,l=75,r=40),legend=dict(orientation='h',y=-.16))
fig.write_html(OUT/'interactive_dashboard.html',include_plotlyjs=True,full_html=True)
# Additional animated scatter for exploring change over time.
anim=px.scatter(df,x='gdpPercap',y='lifeExp',size='pop',color='continent',hover_name='country',animation_frame='year',animation_group='country',log_x=True,range_x=[df.gdpPercap.min()*.8,df.gdpPercap.max()*1.3],range_y=[20,85],size_max=55,color_discrete_map=colors,title='Income, longevity and population over time',labels={'gdpPercap':'GDP per capita (log scale)','lifeExp':'Life expectancy (years)','pop':'Population'})
anim.write_html(OUT/'animated_development.html',include_plotlyjs=True,full_html=True)
leader=comparison.gain.idxmax(); india_start=india.iloc[0].lifeExp; india_end=india.iloc[-1].lifeExp
report=f'''# Visualization findings\n\n- Dataset: {len(df):,} country-year observations; {df.country.nunique()} countries; {df.continent.nunique()} continents; {first}–{last} at five-year intervals.\n- Mean life expectancy across countries rose from {world.iloc[0]:.1f} to {world.iloc[-1]:.1f} years. This is an unweighted mean of countries, not the life expectancy of the average person.\n- {leader} recorded the largest gain in mean life expectancy among the five continent groups ({comparison.loc[leader,'gain']:.1f} years).\n- In India, life expectancy increased from {india_start:.1f} to {india_end:.1f} years ({india_end-india_start:.1f} years gained).\n- The {last} scatter shows a positive association between income per person and longevity; it does not establish causation. A log axis makes income differences easier to compare.\n- Decision use: compare regional progress, investigate gaps in health outcomes, and prioritize further data collection.\n- Limitations: historical sample ending in {last}; only included countries are represented; unweighted averages give small and large countries equal weight. Oceania contains only two countries in this dataset.\n'''
(OUT/'findings.md').write_text(report,encoding='utf-8'); print(report)
