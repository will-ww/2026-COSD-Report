"""Page plan, common graphic system and navigation for the COSD structure review."""
from leaf import Page, PAGES, PRE, HERE, xy, width, breaks
import re, json, csv, math
from pathlib import Path

PAL={'jade':'38564E','si':'003A44','peach':'F6E8E1','vellum':'F6F3E9','ash':'E5EDE8','mist':'F3F6F1','blue':'355B6D','tan':'8B632F','roseink':'973B2D','navy':'193C47','accent':'B20002','sea':'305D57','pblue':'E9F0F1','lightjade':'B5D0C1','med':'709587','somber':'24463E','golden':'B4A072','pink':'E9BEAD','wave':'7FA89E','gray':'EFF1ED','off':'FCFBF7','goldbg':'F7F2E6','moss':'486857','line':'CDDAD1','twig':'527B6D','letter':'1B302B','cerulean':'416777','cream2':'EEECE2'}
PRE+= "".join(r"\definecolor{C%s}{HTML}{%s}"%(k,v)+"\n" for k,v in PAL.items())
DATA=HERE/"tables"
BASE='https://github.com/will-ww/2026-COSD-Report/blob/93091ddf54a17cb401e72c2e9f77fc3ec5a7ebe8/'
DICT=BASE+'data/osdi-dictionary.csv'
CROSS=BASE+'data/osdi-crosswalk.csv'
MON=BASE+'docs/national-monitoring.md'
DATA6=BASE+'chapters/01/data/OpenHarmony_OSIDX_example.csv'
FIELD=BASE+'chapters/01/data/OSDI_29_candidates.csv'
REPO='https://github.com/X-lab2017/open-digger'
PROJ='https://www.openatom.org/projects'
ANALYTICS='https://open-digger.cn/docs/user_docs/metrics/openrank'
MONTH='https://oss.open-digger.cn/atomgit/openharmony/docs/openrank.json'
DUBBO='https://news.apache.org/foundation/entry/the-apache-software-foundation-announces52'
DUBBOV='https://dubbo.apache.org/en/contact/committer/release-guide/java-sdk/'
TIKV='https://www.cncf.io/announcements/2020/09/02/cloud-native-computing-foundation-announces-tikv-graduation/'
TIKVORG='https://tikv.org/community/community/'
REG='https://github.com/X-lab2017/open-digger/issues/new?template=submit_label_data.yml'
BD='https://www.openatom.org/journalism/detail/L0BmdtLsbEg9'
OSPP='https://open-digger.cn/blog/2026-01-25-ospp-2025-analysis'
OR1='https://huggingface.co/blog/open-r1/update-2'
DATA9=BASE+'tools/check_opening.py'
def roman(n):
    out=''
    for k,v in ((10,'x'),(9,'ix'),(5,'v'),(4,'iv'),(1,'i')):
        out+=v*(n//k)
        n%=k
    return out
def label(k):
    if str(k).startswith('f'):return roman(int(k[1:]))
    return str(k)
def ch(n):
    return max(k for k,v in GATES.items() if n>=v)
def chapter(k):return '第'+'〇一二三四五六'[k]+'章'
GATES={1:1,2:10,3:27,4:50,5:68,6:83}
TITLES={1:'从开放协作到公共价值',2:'中国开源生态地图',3:'中国开源影响力榜',4:'中国开源技术与产业全景',5:'中国大模型开源与全球协作',6:'关键洞察、前瞻预测与政策建议'}
EN={1:'Open Collaboration and Public Value',2:'Mapping China’s Open Source Ecosystem',3:'Open Source Influence Rankings',4:'Open Source Technologies and Industry in China',5:'Open Models and Global Collaboration',6:'Findings, Outlook and Policy Recommendations'}
CODE={1:'',2:'COSO',3:'COSR',4:'COSL',5:'COSA',6:''}
SECS={
1:[('从政策部署到实际成效','','2–3','从公共数据的使用权限，到开源鸿蒙的适配目标。'),
   ('哪些开源发展目标值得追踪？','','4–5','对照国际做法和四地政策，看开源如何惠及更多人。'),
   ('怎样逐年衡量进展？','','6–9','从协作记录、维护交接和单位成本，判断投入成效。')],
2:[('活跃地图','V-Map','12–14','哪些账号参与了协作？跨平台的同一人怎样去重？'),
   ('贡献地图','C-Map','15–18','开发者在各个项目中的贡献，怎样归到所在地？'),
   ('项目影响地图','I-Map','19–22','哪些项目把不同地区的开发者连接起来？'),
   ('人才地图','T-Map','23–25','高影响力开发者在哪里聚集，哪些城市增长较快？')],
3:[('行政区划影响力榜','R-Ranking','29–31','从开发者所在地看城市协作，比较规模与进步。'),
   ('企业影响力榜','C-Ranking','32–34','企业发起的项目吸引了多少协作，谁在参与共建？'),
   ('基金会影响力榜','F-Ranking','35–37','对照基金会的项目组合，追踪项目毕业后的维护。'),
   ('项目影响力榜','P-Ranking','38–41','在同一期间对齐中国百强与全球百强。'),
   ('新势力仓库与项目','E-Ranking','42–45','从新仓回到 CANN，再看中国百强的技术分布。'),
   ('中国高校开源贡献榜','U-Ranking','46–48','从开源之夏三届校榜，追到学生结项后的改动。')],
4:[('中国项目百强与开放原子项目全景','A-Landscape','51–53','对照六类百强项目与九类基金会项目，核对共同标签。'),
   ('开源鸿蒙的技术生态与行业应用','H-Landscape','54–56','从系统发布清单和适配包，追到电网使用的终端。'),
   ('服务器、桌面与应用分发','','57–59','开源欧拉、开放麒麟与如意玲珑怎样交付软件？'),
   ('数据库与行业应用','','60–61','工厂看板使用哪个插件？商业部署采用哪个版本？'),
   ('中国开源企业发展','','62–66','企业技术分布、跨基金会协作与五家企业实践专页。')],
5:[('模型供给与贡献','S-View','70–73','区分每月新增、累计规模、模型用途与参数量。'),
   ('模型复用网络与影响力','N-View','74–78','从月榜追到直接派生关系和境外团队的再训练。'),
   ('模型开源开放分级','O-View','79–81','分别核对发布许可和继续训练所需的材料。')],
6:[('十二项关键洞察','','84–88','从参与和人才、项目维护、模型复用与行业使用归纳判断。'),
   ('十大前瞻预测','','89–92','以同口径基期为起点，分期核验至 2030 年。'),
   ('十大政策建议','','93–97','明确牵头方、首项交付和检验成效的办法，收束全书。')]}
GUIDES={1:[(9,'第一章回望与第二章预告')],2:[(11,'读图指南'),(26,'第二章回望与第三章预告')],3:[(28,'读榜方法'),(49,'第三章回望与第四章预告')],4:[(51,'样本与领域对读'),(67,'第四章回望与第五章预告')],5:[(69,'模型读图指南'),(82,'第五章回望与第六章预告')],6:[(97,'正文结语'),(98,'附录查阅指南')]}
APP_A="指标体系与数据来源"
APP_B="开源发展监测指标建议与开放数据集"
EXTRA={}
def tab(n):
    if n<=9:return 1
    if n<=26:return 2
    if n<=49:return 3
    if n<=67:return 4
    if n<=82:return 5
    if n<=97:return 6
    return 0
def mark(p,x,y,w):
    poly=json.loads((HERE/'brand.json').read_text())['logo']
    for j,string in enumerate(re.findall('points="([^"]+)"',poly)):
        pts=[tuple(map(float,t.split(','))) for t in string.split()]
        p.polygon([(x+(u-1)*w/21.5,y+(v-2.5)*w/21.5) for u,v in pts], 'bright' if j==3 else 'jade')
def right(p,x,y,s,sz=10,c='muted',b=False,f='Sans',fit=None):p.text(x,y,s,sz,c,b,f,'east',fit)
def center(p,x,y,s,sz=10,c='ink',b=False,f='Sans',fit=None):p.text(x,y,s,sz,c,b,f,'center',fit)
def head(p,where=None):
    n=p.n
    k=tab(n) if isinstance(n,int) else 0
    if not where:where=chapter(k)+'　'+TITLES[k] if k else ('附录 A　'+APP_A if n<=110 else '附录 B　'+APP_B)
    p.text(52,46,'COSD',13.4,'jade',True,'Word')
    p.text(98,46,'2026 中国开源发展报告',8.1,'muted')
    right(p,542,46,where,8.2)
    p.rule(52,60,542,60);p.rule(52,60,81,60,'jade',1.6);p.rule(84,60,90,60,'bright',1.6)
    p.link((50,29,191,53),'f3')
    if k and n!=GATES[k]:p.link((330,30,544,53),GATES[k])
    elif isinstance(n,int) and n>98:p.link((315,30,544,53),98)
def foot(p):
    p.rule(52,793,542,793)
    p.text(52,811,'CHINA OPEN SOURCE DEVELOPMENT REPORT',8.3,'jade',True)
    right(p,542,811,label(p.n),11,'jade',True,'Serif')
    p.link((50,796,233,823),'f3')
def top(n,tag,kicker,title,lead,where=None):
    p=Page(n);p.title=title;head(p,where);foot(p)
    p.text(52,93,tag,10.3,'red',True,fit=306)
    right(p,542,93,kicker,8.7,'jade',True,fit=180)
    p.text(52,135,title,23.6,'ink',True,'Serif',fit=488)
    y=p.para(52,163,489,lead,10.55,16.35,'muted','Sans')
    assert y<199,(n,y)
    return p
def source(p,*args):
    p.rule(52,759,542,759)
    x=52
    x+=p.text(x,777,'依据',8.1,'muted',True)+15
    for ent in args:
        if isinstance(ent,int):s,v='第'+str(ent)+'页',ent
        else:s,v=ent
        wd=p.text(x,777,s,8.15,'jade',False)
        p.link((x-2,765,x+wd+2,782),v)
        x+=wd+13
    if x>557:raise ValueError((p.n,x,args))
def h2(p,y,t,note='',x=52,x2=542):
    p.text(x,y,t,12.1,'jade',True,'Sans',fit=x2-x-(width(note,8.1) if note else 0)-6)
    if note:right(p,x2,y,note,8.1)
def cap(p,y,t):
    return p.para(52,y,489,t,8.35,12.6,'muted','Sans')
def num(p,num,x,y,c='jade'):
    p.raw.append(r"\draw[line width=.72bp,color=C%s] %s circle[radius=7.15bp];"%(c,xy(x,y-3.8)))
    center(p,x,y-.75,str(num),8.5,c,True)
def explain(p,y,items,stop=746):
    gap=(stop-y)/len(items)
    for k,(title,description) in enumerate(items):
        yy=y+k*gap
        p.rule(52,yy-21,542,yy-21)
        num(p,k+1,60,yy)
        p.text(78,yy,title,11.6,'jade',True,'Serif')
        end=p.para(78,yy+21,463,description,10.2,15.4,'ink','Serif')
        assert end <= yy+gap-(24 if k+1<len(items) else 0),(p.n,'explain',end,yy,gap,title)
def table(p,y,heads,rows,ww,rh=31,hh=29,x=52,align='',sz=9.7,hot=(),light='mist',dark='somber'):
    assert len(ww)==len(heads) and x+sum(ww)<544
    align=align or 'l'*len(ww)
    for i,row in enumerate([heads]+list(rows)):
        assert len(row)==len(ww),(p.n,row)
        f=i==0;h=hh if f else rh
        bg=dark if f else ('peach' if i-1 in hot else light if i%2 else 'white')
        p.box(x,y,sum(ww),h,bg)
        xx=x
        for j,(s,w) in enumerate(zip(row,ww)):
            bold=f or j==0 or i-1 in hot
            color='white' if f else ('roseink' if i-1 in hot else 'deep' if j==0 else 'ink')
            size=min(sz,9.1) if f else sz
            arr=str(s).split('\n')
            for ln,part in enumerate(arr):
                yy=y+h*.5+size*.36+(ln-(len(arr)-1)/2)*(size+3.6)
                a=align[j];fit=w-12
                if a=='r':right(p,xx+w-8,yy,part,size,color,bold,fit=fit)
                elif a=='c':center(p,xx+w*.5,yy,part,size,color,bold,fit=fit)
                else:p.text(xx+7,yy,part,size,color,bold,fit=fit)
            xx+=w
        y+=h
    p.rule(x,y,x+sum(ww),y)
    return y
def band(p,y,stats,h=76,deep=True):
    p.box(52,y,490,h,'deep' if deep else 'pale')
    step=490/len(stats)
    for j,(value,txt) in enumerate(stats):
        x=52+j*step
        if j:p.rule(x,y+13,x,y+h-13,'twig' if deep else 'rule',.6)
        p.text(x+13,y+h*.47,value,min(22,h*.33),'white' if deep else 'deep',True,'Sans',fit=step-26)
        p.text(x+13,y+h*.76,txt,8.85,'softwhite' if deep else 'muted',fit=step-23)
def arrow(p,x,y,end,c='teal'):
    p.rule(x,y,end,y,c,.9)
    d=1 if end>x else -1
    p.rule(end-4*d,y-3,end,y,c,.9);p.rule(end-4*d,y+3,end,y,c,.9)
def journey(p,y,cells,h=73):
    w=(490-19*(len(cells)-1))/len(cells)
    for i,(t,s) in enumerate(cells):
        x=52+i*(w+19)
        p.box(x,y,w,h,'pale' if i%2==0 else 'goldbg')
        p.rule(x,y,x+w,y,'jade' if i%2==0 else 'tan',1.5)
        p.text(x+10,y+25,t,11.1,'deep',True,fit=w-20)
        e=p.para(x+10,y+46,w-19,s,8.9,12.5,'muted','Sans')
        assert e<y+h-3,(p.n,s,e,y+h)
        if i:arrow(p,x-16,y+h/2,x-3,'jade')
def nextpage(p,y,dst,headtxt,body):
    p.box(52,y,490,68,'pale')
    p.box(52,y,3.2,68,'bright')
    p.text(67,y+24,headtxt,11.35,'deep',True,'Serif',fit=378)
    right(p,529,y+24,'第 '+str(dst)+' 页   →',9.6,'red',True)
    p.text(67,y+48,body,9.4,'ink',fit=457)
    p.link((52,y,542,y+68),dst)
def set_title(p,t):p.title=t
def export(pages,filename):
    (HERE/'reading.json').write_text(json.dumps([{'key':p.n,'title':p.title,'items':p.items}for p in pages],ensure_ascii=False))
    tex=PRE+'\n'+r'\begin{document}'+'\n'+'\n\\newpage\n'.join(p.tex()for p in pages)+r'\end{document}'+'\n'
    (HERE/(filename+'.tex')).write_text(tex)
    (HERE/(filename+'.json')).write_text(json.dumps([{'key':p.n,'title':p.title,'links':p.links}for p in pages],ensure_ascii=False,indent=2))
