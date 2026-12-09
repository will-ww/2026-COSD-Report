"""COSD 2026 精要版 · 第一章　从开放协作到公共价值。A4, XeLaTeX/TikZ."""
from book import *
from opening import fan,preface,contents
from front import executive,global_pages,china_pages,methods
from compile import compilepdf
import sys
from decimal import Decimal
from collections import defaultdict
from textwrap import dedent
S=json.loads((HERE/'sources.json').read_text())
GEO={}
MAPPING={}
SAMPLE={}
CHECK={}
SOURCES={}
def records(name):
    return list(csv.DictReader((DATA/name).read_text(encoding='utf-8-sig').splitlines()))
def url(k):
    if not isinstance(k,str)or k in ['f7'] or k.startswith('https://'):return k
    return S[k][1]
def refs(p,*args):
    p.rule(52,758,542,758,'rule',.53)
    p.text(52,777,'来源',8.25,'muted',True)
    x=82
    for i,(lab,key) in enumerate(args):
        if i:p.circle(x-6.8,774,1.02,'med')
        w=p.text(x,777,lab,8.05,'jade')
        p.link((x-1,764,x+w+1,784),url(key))
        x+=w+14
    assert x<560,('refs',p.n,x)
    SOURCES[p.n]=args
def graphic(p,name,x,y,w):
    p.raw.append(r'\node[inner sep=0pt,outer sep=0pt,anchor=north west] at %s {\includegraphics[width=%.4fbp]{%s}};'%(xy(x,y),w,name))
def ring(p,x,y,r,stroke='med',fill=None,sw=1):
    if fill:p.circle(x,y,r,fill)
    p.raw.append(r'\draw[color=C%s,line width=%.3fbp] %s circle[radius=%.4fbp];'%(stroke,sw,xy(x,y),r))
def diag(p,x1,y1,x2,y2,col='jade',lw=.97):
    s=math.atan2(y2-y1,x2-x1)
    p.rule(x1,y1,x2,y2,col,lw)
    p.polygon([(x2,y2)]+[(x2-5.3*math.cos(s+t),y2-5.3*math.sin(s+t)) for t in (.37,-.37)],col)
def para(p,x,y,w,s,z=10.75,dy=16.8,cap=3,c='ink',f='Serif'):
    candidates=[]
    for ratio in [1,.993,.984,.97,.958,.941,.928,.91,.89]:
        lines=breaks(s,z,w*ratio,f)
        penalty=0
        if len(lines)>cap:penalty+=120*(len(lines)-cap)
        for u in lines:
            if u[0]in'。，！、？％%）〉》’”：-':penalty+=35
        if len(lines)>1 and width(lines[-1],z,f)<.21*w:penalty+=6
        if any(len(u)>0 and u[-1:].isdigit() and v[:1]in '月日年个万项'for u,v in zip(lines,lines[1:])):penalty+=2
        penalty+=(1-ratio)*14
        candidates.append((penalty,lines))
    _,lines=min(candidates,key=lambda a:a[0])
    if len(lines)>cap:print('OVERFLOW',p.n,y,'need',len(lines),'cap',cap,lines)
    if len(lines)>1 and width(lines[-1],z,f)<.18*w:print('SHORT',p.n,y,lines)
    p.items.append(("paragraph",x,y,s,z,False))
    p.in_paragraph=True
    for i,item in enumerate(lines):p.text(x,y+i*dy,item,z,c,False,f)
    p.in_paragraph=False
    return y+(len(lines)-1)*dy
def main(n,section,title,lead,tag='',maxsize=24.85):
    p=Page(n);p.title=title;head(p);foot(p)
    p.text(52,93,'1.'+str(section),10.85,'bright',True)
    p.text(79,93,SECS[1][section-1][0],10.55,'jade',True)
    if tag:right(p,542,93,tag,8.65,'muted')
    p.text(52,133,title,maxsize,'ink',True,'Serif',fit=489)
    para(p,52,162,489,lead,10.85,16.8,3,'ink','Sans')
    p.link((51,76,249,101),1)
    p.link((505,797,545,823),1)
    return p
def caption(p,y,num,t,dest=None):
    p.text(52,y,num,8.4,'jade',True);p.text(92,y,t,8.4,'muted',fit=450)
    if dest:p.link((51,y-12,544,y+3),url(dest))
def note(p,y,no,h,t,limit=3,sz=10.9):
    num(p,no,60,y-1);p.text(78,y,h,13,'jade',True,'Serif',fit=464)
    return para(p,52,y+24,489,t,sz,16.7,limit)
def chapter_gate():
    p=Page(1);p.title='第一章　从开放协作到公共价值'
    p.box(0,0,596,235,'vellum');p.box(0,235,596,1.15,'jade')
    fan(p,468,235,115,0)
    mark(p,52,31,20.2);p.text(79,46.5,'COSD',13.1,'jade',True,'Word')
    p.text(125,46.5,'2026 中国开源发展报告',8.1,'muted')
    p.link((45,22,233,58),'f3');p.rule(52,66,542,66)
    p.text(52,104,'第一章   /   CHAPTER 01',10.9,'bright',True)
    p.text(51,156,TITLES[1],29.4,'ink',True,'Serif')
    p.text(52,186,EN[1],12.3,'jade',False,'Word')
    p.box(52,211,46,2.3,'bright')
    p.text(52,278,'公共资金形成的数字成果，怎样持续惠民？',17.6,'deep',True,'Serif')
    para(p,52,305,489,'同一套软件，能否少建几次、多用几年？从政务数据共享到大模型集约部署，国家文件给出了方向。评价公共投入，还要看谁能继续改进、多少单位实际复用、长期维护花了多少钱。',10.8,17,2)
    p.link((51,252,543,336),'f15')
    y=352;h=71;w=490/3
    p.box(52,y,490,h,'deep')
    stats=[('4 个支柱','开源发展目标',5),('29 项','全球候选指标',7),('18 项','中国场景观察量',8)]
    GEO['band']=[]
    for i,(v,t,d)in enumerate(stats):
        x=52+w*i;cx=x+w/2
        if i:p.rule(x,y+12,x,y+h-12,'twig',.7)
        center(p,cx,y+33.25,v,21.15,'white',True)
        center(p,cx,y+54.45,t,9.35,'softwhite')
        p.link((x+1,y+1,x+w-1,y+h-1),d)
        GEO['band'].append([v,t,cx,y+h/2])
    h2(p,462,'本章阅读路径','从政策要求到评价依据')
    rows=[('哪些数据可以用？核实开源鸿蒙的设备适配目标，需要哪些记录？',2),('对照国际做法与北京、上海、浙江、武汉的政策，看公共投入支持了谁。',4),('复算协作影响力，再查维护交接、跨单位复用与服务成本。',6)]
    for j,((t,_,rng,_),(desc,dest))in enumerate(zip(SECS[1],rows)):
        yy=477+82*j;p.rule(52,yy,542,yy,'line',.56)
        p.text(52,yy+37,'1.'+str(j+1),11.5,'red',True)
        p.text(91,yy+37,t,11.85,'deep',True)
        right(p,542,yy+37,rng,10.3,'deep',True)
        p.text(91,yy+55,desc,9.85,'muted',False,'Serif',fit=443)
        p.link((51,yy+1,543,yy+81),dest)
    p.rule(52,723,542,723)
    p.text(52,766,'第一章回望与第二章预告',9.5,'jade',True)
    right(p,542,766,'第 9 页    →',9.5,'red',True)
    p.link((52,745,543,777),9)
    foot(p);p.link((503,794,546,823),'f3')
def public_value():
    p=Page('f15');p.title='公共投入形成的成果，怎样开放？'
    head(p,'从标准到行动');foot(p)
    p.text(52,93,'政策依据　／　公共投入与成果复用',10.55,'red',True)
    right(p,542,93,'国家政策文件　·　2022—2025 年',8.65,'muted')
    p.text(52,134,p.title,23.9,'ink',True,'Serif')
    para(p,52,163,489,'一项通用功能，几个部门各建一套，开发、维护和升级都要反复花钱。2025 年修订的《党政机关厉行节约反对浪费条例》第五十条要求统筹建设政务信息系统，防止分散重复建设和频繁升级。哪些成果可以共用，哪些可以向社会开放？',10.85,16.8,3,'ink','Sans')
    p.link((50,147,544,201),url('frugal'))
    h2(p,229,'三类数字成果，各有怎样的使用条件？','小标题为本报告归纳')
    rows=[
      ('公共数据','分类供给与授权运营','中共中央办公厅、国务院办公厅《关于加快公共数据资源开发利用的意见》','政府部门履职需要的数据，可以按规定共享。适合向社会开放的数据，列入开放目录。实行授权运营的，运营机构在授权范围内开发产品和服务，使用者依约使用。','data','2024'),
      ('政务软件','自主可控与共建共享','国务院《关于加强数字政府建设的指导意见》及《党政机关厉行节约反对浪费条例》','先查现有平台能否提供共同功能，再决定需要新建什么。单位之间可以共用一套系统。要让社会各方也能修改和分发程序，还需查清代码权属，取得相应授权。','digital','2022／2025'),
      ('政务大模型','集约复用与安全合规','中央网信办、国家发展改革委《政务领域人工智能大模型部署应用指引》','县级及以下原则上复用上级的智能算力和模型资源，不再独立建设部署。模型承担辅助工作，使用部门须把好数据和输出内容的安全关。复用服务不意味着公开模型权重或训练数据。','modelGuide','2025')]
    for i,(what,key,src,t,link,year) in enumerate(rows):
        y=242+i*107
        p.box(52,y,490,102,'pale' if i!=1 else 'paper')
        p.box(52,y,3.1,102,'jade' if i!=1 else 'golden')
        p.text(65,y+23,what,12.7,'deep',True,'Serif')
        p.rule(146,y+11,146,y+25,'neutral',.75)
        p.text(160,y+23,key,12,'jade',True)
        right(p,529,y+22,year,9.25,'muted',True)
        p.text(65,y+43,src,9.3,'jade',True,fit=461)
        para(p,65,y+63,461,t,10.25,14.65,3)
        p.link((52,y,542,y+102),url(link))
    p.rule(52,579,542,579,'med',.7)
    p.text(52,605,'从内部共用到向社会开源，还差哪一步？',14.15,'jade',True,'Serif')
    right(p,542,604,'本报告建议',8.85,'red',True)
    para(p,52,630,489,'开源软件公开源代码，并通过许可允许他人使用、修改和再分发。采购时，建议把已有商业产品与本次出资开发的通用代码分开列明，约定交付哪些源代码、文档和测试材料，谁有权修改、委托维护或向社会发布。',10.85,16.7,3)
    para(p,52,697,489,'对权利清晰、通过安全和保密审查的通用代码，可优先考虑开源。涉及个人信息、商业秘密或第三方权利的部分，须逐项核查。即使只能在限定范围内共享，也可以检验第二家单位能否复用、另一支团队能否接手维护。',10.85,16.7,3)
    p.link((52,587,542,670),url('osi'));p.link((52,681,542,745),9)
    refs(p,('《条例》第五十条','frugal'),('公共数据意见','data'),('数字政府建设指导意见','digital'),('政务大模型指引','modelGuide'),('开源定义','osi'))
def actors():
    p=main(2,1,'公共数据，谁能用、怎样用？','政府部门之间可以共享的数据，开发开源模型的企业就能拿来训练吗？中共中央办公厅、国务院办公厅《关于加快公共数据资源开发利用的意见》区分三种供给方式。判断数据能否用于训练，还需核对数据类别、使用目的和授权范围。','公共数据　／　供给与使用权限')
    p.box(52,214,490,287,'pale')
    p.rule(304,228,304,487,'rule',.7)
    p.text(65,239,'人工智能开源创新生态',12.2,'jade',True,'Serif')
    p.text(320,239,'公共数据的三种供给方式',12.2,'jade',True,'Serif')
    # An equilateral constellation makes the center of the three-way overlap unambiguous.
    cx,cy,dist,r=178,380,55,64.4
    centers=[(cx,cy-dist),(cx-math.sqrt(3)*dist/2,cy+dist/2),(cx+math.sqrt(3)*dist/2,cy+dist/2)]
    for x,y in centers:ring(p,x,y,r,'med',None,1.12)
    for i,(x,y) in enumerate(centers):
        h,l1,l2=[('开源生态','社区、项目与组织','开发者与开放许可'),('技术生态','数据、算力、算法','从基础设施到应用'),('创新生态','主体、资源、环境','协作与激励机制')][i]
        dx=[0,-8,8][i];dy=[-11,7,7][i]
        center(p,x+dx,y+dy-11,h,12.6,'jade',True,'Serif')
        center(p,x+dx,y+dy+9,l1,9.35,'ink')
        center(p,x+dx,y+dy+24,l2,9.35,'ink')
    gx=sum(x for x,y in centers)/3;gy=sum(y for x,y in centers)/3
    p.circle(gx,gy,4.32,'bright')
    GEO['venn']={'centres':centers,'radius':r,'red':[gx,gy],'dist':dist}
    data=[('政务数据共享','政府部门为履职共享数据。通过共享就能满足需要的，不得再向个人和单位收集同一数据。','sharing'),('公共数据开放','公众和企业按开放目录和条件获取数据。涉及个人信息、商业秘密的，须依法保护。','data'),('公共数据授权运营','运营机构按授权开发数据产品和服务。用户取得产品，并不因此取得全部原始数据。','operation')]
    for j,(t,s,k)in enumerate(data):
        y=270+j*77
        p.text(320,y,t,11.2,'deep',True)
        para(p,320,y+18.5,208,s,9.45,13.65,3,'ink','Sans')
        if j<2:p.rule(320,y+56,528,y+56,'line',.55)
        p.link((311,y-15,535,y+56),url(k))
    caption(p,519,'图 1-1','左图据《中国科学院院刊》研究改绘。数据是技术资源，使用权限取决于右列所示的制度安排。','eco')
    p.rule(52,534,542,534)
    h2(p,554,'全国公共数据的开放与授权运营','国家数据局　／　2025 年历史数据')
    p.box(52,566,490,60,'paper')
    for i,(v,cap) in enumerate([('31.71%','公共数据开放数据量同比增长'),('53.96%','授权运营数据量同比增长'),('1.02 万个','授权运营的数据产品和服务')]):
        x=52+i*490/3
        if i:p.rule(x,575,x,617,'rule',.68)
        center(p,x+490/6,594,v,18.35,'deep',True)
        center(p,x+490/6,614,cap,9.35,'muted',fit=152)
    p.text(52,644,'两项增幅各以上年同类数据量为基数。产品和服务按个数统计。仅凭供给增加，还无法判断节省了多少费用。',8.93,'muted',fit=486)
    p.link((51,537,543,654),url('survey'))
    note(p,670,1,'中央企业参与授权运营，哪些信息要披露？','国家数据局综合司 2026 年 1 月印发通知。开展授权运营后，实施机构披露授权信息和收费上限，运营机构披露产品、服务清单及具体收费标准。承担相应职责的中央企业应在每年 3 月底前，通过国家公共数据资源登记平台披露上年情况。',3,10.48)
    p.link((52,655,542,742),url('disclosure'))
    refs(p,('两办意见','data'),('共享条例第十九条','sharing'),('授权运营规范','operation'),('全国数据资源调查报告','survey'),('披露通知','disclosure'),('生态图','eco'))
def certificate():
    p=main(3,1,'开源鸿蒙适配了多少款终端，怎样核实？','武汉市政府办公厅印发的《武汉市加快培育发展开源鸿蒙生态的实施方案》提出，到 2027 年，完成 50 款终端设备的开源鸿蒙适配。适配，就是让设备与操作系统配合运行。能直接按兼容性证书的张数来统计吗？','开源鸿蒙　／　适配目标与测评证据')
    p.link((51,145,543,201),url('whosh'))
    p.box(52,213,490,310,'paper')
    p.text(67,239,'从代码捐赠到产品测评',12.55,'jade',True,'Serif')
    center(p,437,238,'模组兼容性证书',10.65,'jade',True)
    p.rule(346,246,528,246)
    p.rule(77,270,77,462,'neutral',.8)
    entries=[('2020.09','华为捐赠基础代码','开放原子接收基础代码。开源鸿蒙社区据此持续开发操作系统。'),('2022.09','博安通的模组通过测评','证书列明模组型号 Ai-WB1-12F，适用的系统版本为 OpenHarmony 3.1 Release。'),('2025.11','开源鸿蒙通过毕业评审','“毕业”指通过基金会的阶段评审。开源鸿蒙和开源欧拉是首批毕业项目。'),('2026.11','当月有 2,724 个账号参与','全球项目月榜按公开协作记录统计账号数，同一个人可能使用多个账号。')]
    for i,(date,name,t)in enumerate(entries):
        y=274+i*64
        col='bright' if i==1 else 'jade'
        p.circle(77,y-4,4.65,col)
        p.text(90,y,date,9.65,col,True,'Word')
        p.text(148,y,name,10.75,'ink',True)
        para(p,90,y+19,238,t,9.55,14.4,2,'muted','Sans')
        p.link((66,y-17,332,y+42),url(['history','cert','graduation','month'][i]))
    w=166.6;graphic(p,'certificate.pdf',437-w/2,255,w)
    center(p,437,511,'证书编号  OAOH20220900019',8.45,'jade')
    p.link((343,218,532,520),url('cert'))
    caption(p,540,'图 1-2','左侧分别记录捐赠、产品测评、项目毕业和当月协作。右侧为历史证书，仅示范读法。','cert')
    p.rule(52,553,542,553)
    note(p,580,1,'这张证书对应一个部件和一个系统版本','模组是装进终端、承担某项功能的部件。2022 年 9 月 27 日，开源鸿蒙项目群工作委员会向深圳市博安通科技股份有限公司颁证，确认厂商为该型号模组提交的测试报告符合相应要求。证书记载了适用版本，不能据此推断所有采用该模组的整机都已通过测试。',3,10.57)
    note(p,670,2,'核实 50 款的目标，建议逐款核对终端清单','同一款模组可用于多款终端，一款终端也可能适配多个系统版本。建议按终端型号去重，逐款保留产品名称、系统版本和整机测试记录，另查升级后由谁维护。图中是深圳企业 2022 年取得的模组证书，不能用来证明武汉已经完成了多少款终端适配。',3,10.6)
    refs(p,('武政办〔2026〕3 号','whosh'),('项目沿革','history'),('毕业公告','graduation'),('证书原件','cert'),('测评流程','test'),('11 月项目榜','month'))

def policy():
    p=main(4,2,'开源开放怎样让人工智能惠及更多人？','2026 年 7 月 17 日，习近平主席在世界人工智能大会暨人工智能全球治理高级别会议开幕式上提出“鼓励开源开放、合作共享”。大会主席声明指出，“开源开放是人工智能普惠发展的重要路径”。怎样看出合作伙伴具备了自主开发和维护的能力？','中国主张　／　人工智能国际合作')
    p.box(52,212,232,204,'pale');p.box(290,212,252,204,'paper')
    p.text(63,235,'中国提出的四大全球倡议',11.75,'jade',True,'Serif')
    p.text(302,235,'联合国可持续发展目标',11.75,'jade',True,'Serif')
    p.text(302,254,'重点关注能力建设、机会均等与伙伴关系。',9.35,'muted')
    d=[(116,287),(220,287),(116,369),(220,369)]
    for x,y in d:p.rule(168,328,x,y,'med',1.05)
    p.circle(168,328,4.25,'bright')
    for (x,y),(date,title,lab) in zip(d,[('2021','全球发展倡议','参与机会'),('2022','全球安全倡议','安全保障'),('2023','全球文明倡议','语言适配'),('2025','全球治理倡议','参与规则制定')]):
        ring(p,x,y,36,'med','white',.72)
        center(p,x,y-13,date,9.15,'bright',True,'Word')
        center(p,x,y+3.5,title,9.9,'deep',True,'Serif')
        center(p,x,y+19,lab,8.75,'muted')
    p.link((52,212,284,416),url('four'));p.link((290,212,542,416),url('ungoals'))
    goals=['无贫穷','零饥饿','良好健康与福祉','优质教育','性别平等','清洁饮水和卫生设施','经济适用的清洁能源','体面工作和经济增长','产业、创新和基础设施','减少不平等','可持续城市和社区','负责任消费和生产','气候行动','水下生物','陆地生物','和平、正义与强大机构','促进目标实现的伙伴关系']
    for j,t in enumerate(goals):
        x=301+(j//9)*111.3;y=274+(j%9)*15.95
        mark=j in (3,9,16)
        p.text(x,y,f'{j+1:02}',8.2,'bright' if mark else 'jade',True,'Word')
        p.text(x+15,y,t,8.15,'red' if mark else 'ink',mark,fit=106 if j>=9 else 94)
    p.box(52,423,490,99,'mist')
    p.text(63,444,'数字公共品标准',11.6,'jade',True,'Serif')
    p.text(166,444,'数字公共品联盟用九项要求评估开放成果的设计，实际使用效果需另行核验。',8.95,'muted')
    criteria=[('目标相关性','对应发展需求'),('开放许可','采用获认可的许可'),('权属清晰','确认权利人'),('平台独立性','查关键依赖'),('文档','查部署与使用说明'),('数据导出机制','查能否导出数据'),('隐私与适用法律','查合规措施'),('标准与最佳实践','查遵循情况'),('设计上避免伤害','查防护措施')]
    for j,(t,ex)in enumerate(criteria):
        x=[63,220,386][j//3];y=465+(j%3)*20.05
        p.text(x,y,f'{j+1:02}',8.1,'jade',True,'Word')
        w=p.text(x+14,y,t,8.75,'ink',True)
        p.text(x+20+w,y,ex,8.32,'muted',fit=[151,159,148][j//3]-w-20)
    p.link((52,423,542,522),url('dpg2026'))
    p.text(52,545,'从共享开放成果到合作伙伴独立维护',11.6,'jade',True,'Serif')
    for j,(a,b) in enumerate([('可获得','能取得代码和许可吗？'),('可复用','能按当地需求改进吗？'),('可维护','当地团队能独立更新吗？'),('有成效','更多人能持续使用吗？')]):
        x=52+j*124
        p.rule(x,553,x+118,553,'med',.75)
        p.text(x,570,a,10.5,'jade',True);p.text(x,586,b,9.2,'ink')
    caption(p,607,'图 1-3','四项倡议下的短语为本报告观察角度。数字公共品联盟标准的中文概述按 CC BY-SA 4.0 许可改写。','cc')
    p.rule(52,621,542,621)
    num(p,1,60,645);p.text(78,646,'从中国倡议到世界人工智能合作组织',13.15,'jade',True,'Serif')
    right(p,542,646,'2025—2026 年',8.8,'muted',True)
    para(p,52,667,489,'2025 年 7 月，李强总理在世界人工智能大会上提出加大开源开放力度，并宣布中国政府倡议成立世界人工智能合作组织。2026 年 7 月 16 日，《关于成立世界人工智能合作组织的协定》在上海签署。11 月 6 日，全国人大常委会决定批准该协定。',10.52,15.45,3)
    para(p,52,720,489,'习近平主席在 2026 年大会上宣布，未来五年中国将为发展中国家提供 5,000 个人工智能专题研修培训名额。衡量合作成效，还要看受训团队能否独立改进开源软件、发布新版本并长期维护。',10.49,15.45,2)
    p.link((52,147,542,169),url('speech'))
    p.link((52,170,542,201),url('chair'))
    p.link((52,652,542,671),url('li'))
    p.link((52,672,542,687),url('waico'))
    p.link((52,688,542,704),url('ratify'))
    p.link((52,706,542,748),url('speech'))
    refs(p,('习近平主席主旨讲话','speech'),('大会主席声明','chair'),('李强总理致辞','li'),('协定签署','waico'),('批准决定','ratify'),('联合国目标','ungoals'),('数字公共品标准','dpg2026'))
def goals():
    p=main(5,2,'四地开源政策，分别支持什么？','国务院《关于深入实施“人工智能+”行动的意见》提出，健全开源贡献评价和激励机制。怎样识别贡献？哪些投入值得长期支持？本报告沿用开源发展目标（OSDGs）的四个支柱和十个维度，把地方文件中的政策工具放在一起观察。','开源发展目标　／　OSDGs')
    p.link((52,145,538,181),url('ai'))
    ds=records('osdi-crosswalk.csv')
    lens=[
        ('人才规模与多样性','谁能参与并留下来？','4　优质教育',2,'上海市政府办公厅','鼓励市属国企把开源贡献作为职称评聘、职务晋升和业绩考核的重要参考。','shanghai'),
        ('技术产出与开放供给','哪些资源可供使用？','9　产业、创新和基础设施',3,'浙江省经信厅','推进模型、数据等开源社区建设，支持服务商使用基础模型、开发工具和高质量数据集。','zhejiang'),
        ('全球连接与网络效应','谁接着用了这些成果？','17　促进目标实现的伙伴关系',3,'北京市经信局','2026—2028 年，力争培育 10 个具有国际影响力的开源项目，其中起国际引领作用的项目不少于 5 个。','beijing'),
        ('开源善治与公共价值','谁负责持续运营？','10　减少不平等',2,'武汉市政府','对有开发者影响力的开源社区，按年运营费用的 30% 补助运营单位，最高 300 万元。','wuhan')]
    for x,t in [(52,'四个支柱及其参照目标'),(226,'十个观察维度'),(343,'地方政策选例')]:p.text(x,220,t,10.3,'jade',True)
    right(p,540,220,'文件与适用对象',8.1,'muted')
    p.rule(52,229,542,229,'med',.8)
    offset=0
    for i,(head1,q,sdg,count,org,ex,key) in enumerate(lens):
        y=229+71*i
        if i%2==0:p.box(52,y,490,71,'mist')
        p.text(60,y+20,f'X{i+1}',9.9,'bright',True,'Word');p.text(80,y+20,head1,10.35,'deep',True)
        p.text(60,y+39,q,9.45,'ink')
        p.text(60,y+56,'SDG '+sdg,8.25,'muted',fit=150)
        p.rule(217,y+8,217,y+63,'line',.53);p.rule(332,y+8,332,y+63,'line',.53)
        for j,d in enumerate(ds[offset:offset+count]):
            yy=y+38.9+(j-(count-1)/2)*16.5
            p.text(226,yy,d['dimension'],8.82,'jade',True);p.text(249,yy,d['name'],9.25,'ink')
        offset+=count
        p.text(343,y+17,org,9.75,'jade',True)
        right(p,533,y+17,['沪府办〔2025〕33 号','服务商培育行动方案第 13 项','京经信发〔2025〕56 号','武政规〔2024〕13 号'][i],8.05,'muted',fit=111)
        para(p,343,y+33,190,ex,9.19,13.8,3,'ink','Sans')
        p.rule(52,y+71,542,y+71,'line',.48)
        p.link((335,y,543,y+71),url(key))
    p.link((51,211,331,514),7)
    p.link((52,520,542,556),url('gosd7'))
    p.box(52,522,490,32,'deep')
    for j,label in enumerate(['参与','供给','复用','治理','公共价值']):
        x=101+j*98;center(p,x,542,label,11.45,'white',True,'Serif')
        if j<4:diag(p,x+34,538,x+61,538,'softwhite',.82)
    caption(p,571,'图 1-4','各行由本报告选取一项联合国可持续发展目标（SDG）作参照。培育目标和资助上限均不代表实际结果。','mapping')
    p.rule(52,583,542,583)
    note(p,607,1,'支持项目和支持运营，如何分别评价？','武汉将优秀项目入选、优质项目捐赠并获重点开源机构接收、社区日常运营分开支持。前两类一次性奖励分别为 30 万元和 100 万元，第三类按年运营费用补助。同一单位的同一项目就高不重复。评估成效，应分别查入选、接收和持续维护记录。',3,10.35)
    note(p,690,2,'从发布成果到持续复用，还要补哪份记录？','2026 年 7 月，国务院国资委发布行业高质量数据集，上线 AI 开源“焕新社区”2.0。要判断哪些资源让其他企业少做了重复工作，还需查使用授权、外部采用记录和实际成本。',2,10.38)
    p.link((52,588,542,668),url('wuhan'));p.link((52,675,542,747),url('sasac'))
    refs(p,('国务院“人工智能+”意见','ai'),('沪府办〔2025〕33 号','shanghai'),('浙江方案第 13 项','zhejiang'),('北京方案','beijing'),('武政规〔2024〕13 号','wuhan'),('国资委发布','sasac'))

def capsule(p,x,y,w,h,label,col):
    p.box(x-w/2+h/2,y-h/2,w-h,h,col)
    for a in (-1,1):p.circle(x+a*(w-h)/2,y,h/2,col)
    center(p,x,y+3.9,label,11.35,'white',True,'Serif')
def standards():
    p=main(6,3,'开源贡献怎样纳入人才评价？','《上海市加强开源体系建设实施方案》鼓励市属国企在人才评价中参考开源贡献。只数谁改了多少行代码，会漏掉指出问题和审查修改方案的人。怎样让这些工作在职称评聘和业绩考核中也有据可查？','开源与标准　／　贡献评价')
    p.link((51,146,542,199),url('shanghai'))
    p.box(52,211,490,112,'pale')
    diag(p,149,276,265,234,'jade',1.05);diag(p,445,276,329,234,'jade',1.05)
    capsule(p,297,229,87,25,'开放生态','bright');capsule(p,126,288,91,25,'开源项目','jade');capsule(p,468,288,91,25,'开源标准','jade')
    center(p,148,242,'提供可复用的技术',9.55,'jade',True);center(p,446,242,'提供共同遵循的规则',9.55,'jade',True)
    center(p,297,259,'技术共建与产业应用',9.5,'muted')
    center(p,126,315,'社区、代码与测试工具',9.05,'muted');center(p,468,315,'术语、指标与验证方法',9.05,'muted')
    for i,(a,col)in enumerate([('把实践中有效的做法写进标准','jade'),('按标准复测，把差异反馈给起草组','red')]):
        y=281+18*i
        if i==0:p.rule(175,y-3,224,y-3,col,.85);diag(p,370,y-3,419,y-3,col,.85)
        else:p.rule(376,y-3,419,y-3,col,.85);diag(p,218,y-3,175,y-3,col,.85)
        center(p,297,y,a,9.35,'ink',True)
    p.box(52,329,490,106,'paper');graphic(p,'cesi.png',63,351,81)
    p.text(158,349,'已发布的团体标准　中国电子技术标准化研究院参与起草',10.55,'jade',True)
    for i,t in enumerate(['社区治理框架','项目评估模型','开源贡献者评估模型']):
        p.text(158,369+16.7*i,'T/CESA 1270.'+str(i+3)+'—2023',9.9,'ink',True)
        p.text(277,369+16.7*i,t,9.9,'ink',True)
    p.text(158,423,'《信息技术 开源治理》系列团体标准由中国电子工业标准化技术协会发布。',8.85,'muted')
    p.link((52,329,147,435),url('release'))
    for i,key in enumerate(['std','std4','release']):p.link((155,356+16.7*i,529,373+16.7*i),url(key))
    p.box(52,441,490,83,'mist');graphic(p,'ieee.png',63,452,81)
    p.text(158,459,'IEEE 在研项目　开源治理评价',10.55,'jade',True)
    for i,t in enumerate(['开源项目评价模型','开源贡献者评估模型']):
        p.text(158,478+16.3*i,'IEEE P'+str(4209+i),9.9,'ink',True);p.text(238,478+16.3*i,t,9.9,'ink',True)
        p.link((156,465+16.3*i,529,481+16.3*i),url(['ieee1','ieee2'][i]))
    p.text(158,514,'两项均于 2026 年 9 月 25 日获批立项，仍处于研制阶段（Active PAR）。',8.9,'muted')
    caption(p,541,'图 1-5','三角图据中国电子技术标准化研究院《开源与标准协同发展研究报告》改绘。立项与正式发布分别列示。')
    p.rule(52,554,542,554)
    note(p,580,1,'提交、评审和采纳，分别留下什么证据？','《开源贡献者评估模型》区分提出问题、参加讨论、提出修改、评审和修改获采纳等行为。建议用项目记录核对每个人承担的工作，再由同行说明改动解决了什么问题。一条找出关键错误的评审意见，也能体现专业贡献。',3,10.62)
    note(p,670,2,'从评价个人到评价项目，统计对象也要变','工业和信息化部介绍，“人工智能+软件”专项行动提出到 2028 年孵化 5 个以上重点开源项目。判断一个项目能否吸引各方长期共建，可用 OpenRank 观察协作关系，再看外部团队是否持续参与维护。第 8 页用一个文档仓库演示怎样比较两年的得分。',3,10.56)
    p.link((52,558,542,642),url('release'))
    p.link((78,651,387,677),8)
    p.link((53,679,541,712),url('miit'))
    refs(p,('团标发布公告','release'),('第 3 部分附录 C','std'),('项目评估','std4'),('IEEE P4209','ieee1'),('IEEE P4210','ieee2'),('工信部专项行动','miit'))


def indicators():
    p=main(7,3,'OSDI 的 29 项候选指标','想了解有多少人参加，先看第一组。关心谁能参与制定规则，看第四组。再按用途选择指标。“核心”看结果，“诊断”解释差异，“驱动”追踪可能影响结果的过程。','开源发展指标　／　按问题查找')
    candidates=records('OSDI_29_candidates.csv')
    groups=defaultdict(list)
    for row in candidates:groups[row['dimension']].append(row)
    assert len(candidates)==29 and len(groups)==10
    uses={'核':'核心','诊':'诊断','驱':'驱动'}
    prompts=['有多少开发者参与了公开协作？','开发者在哪些地方比较集中？','新加入的开发者人数增长多快？','跨国协作占全部协作的多大比例？','高校与科研机构的贡献占多少？',
    '多少仓库的活动达到统计要求？','不同开发者各自贡献了多少？','多少修改请求（PR）达标并获采纳？','发布了多少符合开放条件的模型？','哪些类型的机构或个人发布了模型？','发布了多少符合开放条件的数据集？','哪些类型的机构或个人提供了数据？',
    '这个仓库在协作网络中有多大影响？','有多少地区达到较高的影响力水平？','有多少组织达到这一水平？','有多少项目达到这一水平？','有多少开发者达到这一水平？','哪些公开记录表明有人用了这个模型？','多少人关注、讨论这个模型？','哪些新模型在它的基础上继续开发？','哪些公开记录表明有人用了这些数据？','围绕数据集有多少关注和讨论？','被其他项目继续使用的数据集占多少？',
    '由基金会托管的项目占多少？','制定规则时，各方参与是否均衡？','许可符合核验要求的项目占多少？','哪些机构和个人在共建数字公共品？','采用高开放度许可的资源占多少？','来源、用途、开放范围和限制清楚吗？']
    assert len(prompts)==29
    for x,t in [(57,'观察维度'),(163,'候选指标'),(284,'要回答的问题')]:p.text(x,203,t,9.55,'jade',True)
    center(p,464,203,'用途',9.55,'jade',True);center(p,518,203,'SDG',9.55,'jade',True)
    y=211;rh=12.95;bh=16.95;i=0
    GEO['dimensions']={};GEO['pillars']={}
    xgroups=[('人才规模与多样性',[1,2]),('技术产出与开放供给',[3,4,5]),('全球连接与网络效应',[6,7,8]),('开源善治与公共价值',[9,10])]
    for k,(xtitle,ds) in enumerate(xgroups,1):
        tot=sum(len(groups['D%02d'%g]) for g in ds)
        p.box(52,y,490,bh,'ash')
        yy=y+bh/2+3.4
        p.text(57,yy,f'X{k}',9.55,'bright',True,'Word');p.text(79,yy,xtitle,9.65,'jade',True)
        right(p,536,yy,f'{tot} 项',9.1,'jade',True)
        GEO['pillars'][f'X{k}']=[y,y+bh]
        y+=bh
        for d0 in ds:
            d='D%02d'%d0;gg=groups[d];h=len(gg)*rh
            GEO['dimensions'][d]=[y,y+h]
            p.box(52,y,103,h,'off')
            p.rule(155,y+1.2,155,y+h-1.2,'line',.38)
            p.text(57,y+h/2+3.26,d+' '+gg[0]['dimension_name'],9.35,'jade',True,fit=97)
            for j,row in enumerate(gg):
                ry=y+(j+.5)*rh+3.18
                p.text(163,ry,row['candidate'],9.25,'ink',fit=118)
                p.text(284,ry,prompts[i],9.02,'ink',fit=162)
                core=row['use']=='核'
                center(p,464,ry,uses[row['use']],9.1,'jade' if core else 'muted',core)
                center(p,518,ry,row['sdg_research_reference'].replace(',',', '),8.75,'muted',fit=47)
                MAPPING[i+1]=dict(row,print_question=prompts[i])
                i+=1
            y+=h
            if d0!=ds[-1]:p.rule(55,y,539,y,'line',.51)
    p.rule(52,y,542,y,'rule',.55)
    caption(p,y+14.3,'表 1-1','末列是研究中参照的联合国目标编号。“高质量”和“高影响力”的具体门槛见相应专题。','gosd9')
    p.link((53,187,271,y),url('mapping'))
    flows=records('model-flows-2026-09-13.csv')
    total=sum(int(z['weight']) for z in flows if z['source']!=z['target'])
    cn=sum(int(z['weight']) for z in flows if z['source']=='CN' and z['target']!='CN')
    assert (cn,total)==(5888,10943)
    CHECK['M09']=dict(numerator=cn,denominator=total,share=cn/total,observed='2026-09-13',coverage_both_ends_all_pairs_pct=2.59)
    p.box(52,677,490,70,'paper')
    center(p,98,698,'D07 → M09',8.65,'jade',True)
    center(p,98,729,f'{cn/total:.1%}',20.8,'red',True)
    p.rule(145,688,145,737,'rule',.65)
    p.text(157,696,'能查清来源的跨国模型复用中，有多少以中国模型为起点？',10.65,'jade',True,'Serif',fit=380)
    para(p,157,712,376,'把一个模型版本和直接借用它开发的版本记为一对。2026 年 9 月 13 日，Hugging Face 上可识别的 10,943 对跨国关系中，5,888 对源自中国模型。全部直接派生关系中，仅约 2.59% 能同时识别两端的发布地。',9.1,13.55,3,'ink','Sans')
    p.link((52,677,542,747),url('flows'))
    refs(p,('GOSD 第 9 页','gosd9'),('指标与国内观察量的对应','mapping'),('跨国派生样本','flows'),('COSD 指标词典','schema'))
def measure():
    p=main(8,3,'协作影响力提高了，谁能接手维护？','开源鸿蒙把使用说明、安装指南和历次修改保存在一个文档仓库里。OpenDigger 整理公开的讨论、修改和审核记录。OpenRank 看哪些人一起参与了这个仓库的工作、他们还参与哪些项目、联系有多紧密，据此衡量仓库的协作影响力。','开源鸿蒙　／　同一仓库的同期比较')
    steps=[('记录一次修改','有人发现说明有误，','提出修改建议。'),('找到协作双方','查谁提出、谁审核，','改的是哪个仓库。'),('计算影响力','把人和仓库连成网，','按协作关系评分。'),('逐月比较','取相同的三个月，','比较两年的月均分。')]
    p.box(52,211,490,65,'pale')
    for j,(h,a,b) in enumerate(steps):
        x=113.25+j*122.5
        center(p,x,231,h,10.55,'jade',True)
        center(p,x,249,a,8.85,'ink')
        center(p,x,262,b,8.85,'ink')
        if j<3:diag(p,x+50.5,243,x+71,243,'med',.92)
    raw=records('OpenHarmony_OSIDX_example.csv');assert len(raw)==6
    series=[[Decimal(d['openrank'])for d in raw if d['source_month'].startswith(str(year))]for year in (2025,2026)]
    avg=[sum(z)/3 for z in series];ix=avg[1]/avg[0]*100;growth=ix-100
    assert [f'{v:.2f}' for v in avg]==['654.66','894.21'] and f'{ix:.1f}'=='136.6'
    CHECK['OSIDX']=dict(AtomGit='openharmony/docs',source=raw,means=[str(x) for x in avg],base=100,index=str(ix),growth_pct=str(growth))
    p.text(52,298,'开源鸿蒙文档仓库',11.3,'jade',True)
    p.text(153,298,'AtomGit  /  openharmony/docs',9.1,'muted')
    p.text(52,317,'月度 OpenRank（分）',8.75,'muted')
    for j,col in enumerate(['med','bright']):
        x=252+64*j
        p.rule(x,313,x+19,313,col,1.5)
        if j:p.circle(x+9.5,313,2.65,col)
        else:p.box(x+7,310.5,5,5,col)
        p.text(x+23,316.5,str(2025+j),8.9,'ink',True)
    def yy(v):return 417-(float(v)-500)*.157
    for v in [500,750,1000]:
        y=yy(v);right(p,80,y+3.1,f'{v:,}',8.8,'muted');p.rule(89,y,369,y,'line',.53)
    xx=[125,229,333]
    for j,vals in enumerate(series):
        col=['twig','bright'][j]
        for a in range(2):p.rule(xx[a],yy(vals[a]),xx[a+1],yy(vals[a+1]),col,1.72)
        for x,v in zip(xx,vals):
            y=yy(v)
            if j:p.circle(x,y,3.1,col)
            else:p.box(x-2.85,y-2.85,5.7,5.7,col)
            center(p,x,y+(-8 if j else 14.25),f'{v:.2f}',9.1,col,True)
    for i,x in enumerate(xx):center(p,x,436,str(i+9)+' 月',9.25,'muted')
    p.box(386,286,156,154,'paper')
    center(p,464,306,'OSIDX 分项试算',10.6,'jade',True)
    center(p,464,343,f'{ix:.1f}',27.75,'red',True)
    center(p,464,361,'上年同期为 100',9.05,'muted')
    p.rule(400,373,528,373,'line',.56)
    for i,value in enumerate(avg):
        p.text(400,394+i*21,str(i+2025)+' 年月均',9.2,'muted')
        right(p,528,394+i*21,f'{value:.2f} 分',9.8,'jade',True)
    p.link((386,286,542,440),url('idx'))
    caption(p,456,'图 1-6','两年各取 9—11 月，三个月等权。分项指数＝本期月均分 ÷ 上年同期月均分 × 100，用未舍入值计算。','rawor')
    h2(p,482,'中国场景的 18 项观察量，分别去哪里查？','定义见全书附录 B 第 112—114 页')
    p.rule(52,491,542,491,'med',.67);p.rule(295,500,295,652,'line',.6)
    dic={int(v['id'][1:]):v['name']for v in records('osdi-dictionary.csv')};assert len(dic)==18
    groups=[(52,508,'平台记录和参与者资料',[1,2,3,4,5,6,7,16,17,18]),(307,508,'模型和数据集发布说明',[9,10,11,12]),(307,589,'维护团队和使用单位的验收记录',[8,13,14,15])]
    for x,y,lab,ids in groups:
        p.text(x,y,lab,10.0,'jade',True)
        for k,n in enumerate(ids):
            yy1=y+16.2+k*13.55;highlight=n in [8,13,14]
            p.text(x,yy1,f'M{n:02}',8.69,'bright' if highlight else 'jade',True)
            s=dic[n].replace('90天',' 90 天').replace('的OpenRank','的 OpenRank')
            p.text(x+29,yy1,s,8.98,'ink',fit=202)
            p.link((x,yy1-10,x+232,yy1+2),9 if n in [8,13,14] else url('schema'))
    p.box(52,666,490,82,'pale');p.box(52,666,2.8,82,'jade')
    p.text(65,688,f'月均分提高了 {growth:.1f}%，能据此决定是否继续资助吗？',12.3,'jade',True,'Serif')
    para(p,65,706.8,463,'这组分数衡量文档仓库的协作影响力。要判断投入能否保障系统持续运行，还要看另一支团队能否依据现有资料独立发布版本，必要时恢复到上一版。如果授权不够或说明缺失，补齐这些条件比增加文档修改次数更有助于交接。第 9 页列出三项核验办法。',10.1,15.1,3)
    p.link((52,666,542,748),9)
    refs(p,('OpenDigger 项目','opendigger'),('OpenRank 算法','method'),('仓库原始月表','rawor'),('分项指数规则','idx'),('18 项观察量定义','schema'))
def handover():
    p=Page(9);head(p);foot(p)
    p.title='下一年度的经费，依据什么安排？'
    p.text(52,93,'第一章回望　／　第二章预告',10.65,'red',True)
    right(p,542,93,'1.3　怎样逐年衡量进展？',8.8,'jade',True)
    p.text(52,133,p.title,24.4,'ink',True,'Serif',fit=490)
    para(p,52,162,490,'国务院办公厅印发的《国家政务信息化项目建设管理办法》明确了评价结果的用途。对国家统一电子政务网络平台、国家重点业务信息系统等适用项目，评价结果是安排下一年度政府投资和运行维护经费的重要依据。',10.85,16.8,3,'ink','Sans')
    p.link((50,146,544,201),url('budget'))
    h2(p,221,'图 1-7　国家政务信息化项目的评价安排','国办发〔2019〕57 号')
    p.box(52,234,490,99,'pale')
    times=[('第二十条','建设期内每年年底前','建设单位评价绩效目标执行情况，向项目审批部门提交报告。'),('第二十七条','验收投运后 12 至 24 个月内','建设单位开展自评，将报告报送项目审批部门和财政部门。'),('第三十二条','安排下一年度经费时','审批部门和主管部门提出整改意见，把评价结果作为安排经费的重要依据。')]
    for j,(ref,period,txt)in enumerate(times):
        x=64+j*163
        p.text(x,253,ref,8.83,'red',True)
        if j<2:diag(p,x+57,249,x+147,249,'med',.83)
        p.text(x,273,period,10.25,'deep',True,fit=148)
        para(p,x,291,144,txt,9.35,14.2,3,'ink','Sans')
    p.link((52,206,542,333),url('budget'))
    h2(p,361,'涉及开源复用的项目，建议补查三项记录','本报告建议　／　全书附录 B')
    p.rule(52,371,542,371,'med',.8)
    checks=[
      ('M08','换一支团队，能接手吗？','由第二支团队独立制作、发布新版，再恢复到上一版。','独立完成全部步骤的版本数 ÷ 事先登记要交接的版本数。'),
      ('M13','换一家单位，还能用吗？','由第二家单位按约定条件独立安装、复测。','独立复测通过的案例数 ÷ 事先登记应测的案例数。'),
      ('M14','同等质量下，花费降低了吗？','统一服务内容、质量要求和核算周期。','部署、适配和运维的总费用 ÷ 质量达标的服务量。')]
    for j,(ident,t,b,a)in enumerate(checks):
        y=371+j*45.5
        p.text(52,y+26.6,ident,9.6,'red',True)
        p.text(90,y+26.6,t,10.55,'jade',True,fit=150)
        p.text(250,y+17.7,b,9.8,'ink',False,'Serif',fit=291)
        p.text(250,y+33.5,a,9.25,'muted',fit=291)
        p.rule(52,y+45.5,542,y+45.5,'line',.52)
        p.link((52,y,542,y+45.5),url('schema'))
    para(p,52,528,489,'以上三项是本报告建议的观察量。比较成本时，未达标部分的支出也要计入总费用。没有同等服务质量、相同统计范围的对照数据，就不能断言复用节省了经费。',10.15,15.3,2)
    h2(p,574,'回到全书，四个视角分别回答什么？','下列页码对应全书版')
    rows=[('COSO','中国开源生态地图','哪些地方有持续参与的开发者？',10),('COSR','中国开源影响力榜','哪些企业、高校和社区在共同开发？',27),('COSL','中国开源技术与产业全景','哪些项目已获行业采用，由谁维护？',50),('COSA','中国大模型开源与全球协作','哪些中国模型被其他团队继续开发？',68)]
    for j,(code,t,q,n) in enumerate(rows):
        y=584+j*23.8
        p.rule(52,y,542,y,'rule',.5)
        p.text(52,y+15.4,code,9.7,'red',True)
        p.text(105,y+15.4,t,10.18,'jade',True)
        p.text(277,y+15.4,q,9.46,'ink',False,'Serif')
        right(p,540,y+15.4,str(n),9.5,'jade',True)
    p.rule(52,679.2,542,679.2)
    p.box(52,690,490,55,'pale')
    p.text(64,711,'第二章　先看协作发生在哪里',12.35,'jade',True,'Serif')
    right(p,529,710,'第 10 页  →',10.1,'red',True)
    p.text(64,732,'一个地区发起的项目，常有外地团队参与。怎样区分开发者所在地、贡献来源和项目归属？',9.85,'ink')
    refs(p,('《办法》第二、二十、二十七、三十二条','budget'),('指标词典','schema'),('监测建议','idx'),('协作分值',8),('三种分布','f7'))
    p.link((503,798,544,824),1)
def layout():
    preface();contents();executive();global_pages();china_pages();methods();public_value()
    chapter_gate();actors();certificate();policy();goals();standards();indicators();measure();handover()
    keys=['f'+str(k) for k in (1,2,3,4,5,6,8,9,10,11,14,15)]+list(range(1,10))
    export([PAGES[i] for i in keys],'opening_review')
    for fname,what in [('geometry',GEO),('indicator-questions',MAPPING),('reproduction',CHECK),('page-sources',SOURCES)]:
        (HERE/(fname+'.json')).write_text(json.dumps(what,ensure_ascii=False,indent=2))
    if '--tex-only' not in sys.argv:compilepdf('opening_review')
if __name__=='__main__':layout()
