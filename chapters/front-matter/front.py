"""Typeset the COSD front matter from the approved chapter outline and numbered sources."""
import sys, json, csv
from pathlib import Path
from collections import namedtuple
from xml.etree import ElementTree
import fitz

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'report'))
from opening_layout import Canvas, width, f, form, preamble, write_reading, PALETTE as PAL
WORK = REPO / 'build/opening/front'
roman=['','i','ii','iii','iv','v','vi','vii','viii','ix','x','xi','xii','xiii','xiv','xv']
pages=[]; overlays={}; links=[]; contents_entries=[]; source_links=[]

def page(name):
    p=Canvas(210,297,name)
    pages.append(p)
    return p
def t(p,x,y,s,z=10.5,col='ink',bold=False,face='sans',anchor='left',limit=None):
    p.text(x,y,s,z,col,bold,face,anchor,limit)
def para(p,x,y,w,s,z=11,step=6.15,col='ink',face='serif',bold=False):
    return p.para(x,y,w,s,z,step,col,face,bold)
def rule(p,y,x=20,xx=190,col='rule',lw=.45):
    p.line(x,y,xx,y,col,lw)
def img(p,file,x,y,w,h):
    overlays.setdefault(id(p),[]).append((file,x,y,w,h))
def running_header(name,section,accent='red'):
    p=page(name)
    t(p,20,16.5,'COSD',13.6,'jade',True,'word')
    t(p,36,16.2,'2026 中国开源发展报告',8.3,'muted')
    t(p,190,16.2,section,8.2,'muted',False,'sans','right')
    rule(p,21);p.rect(20,20.65,10,.63,'jade');p.rect(30.7,20.65,2.4,.63,accent)
    return p
def head(name,section,kicker,title,lead,spread=None):
    p=running_header(name,section)
    if spread:
        t(p,19.7,39.7,title,28.5,'ink',True,'serif',limit=171)
        t(p,20,52.1,kicker,15,'jade',True,'serif')
        t(p,190,52.1,spread,11,'jade',True,'word','right')
    else:
        t(p,20,33.1,kicker,11.0,'muted',True)
        t(p,19.7,49.5,title,28.2,'ink',True,'serif',limit=171)
    if lead: para(p,20,61,170,lead,10.9,6.3,'ink','sans')
    return p
def footer(p):
    i=pages.index(p);rule(p,279.3)
    t(p,20,286.1,'CHINA OPEN SOURCE DEVELOPMENT REPORT',7.9,'muted')
    t(p,190,286.5,roman[i],11,'jade',True,'word','right')
def note(p,txt,txt2=None):
    y=269.5 if txt2 else 274
    para(p,20,y,170,txt,8.1,4.25,'muted','sans')
    if txt2:para(p,20,y+4.55,170,txt2,8.1,4.25,'muted','sans')
def ftitle(p,x,y,s,col='jade'):t(p,x,y,s,14.4,col,True,'serif')
def num(p,x,y,s):
    t(p,x,y,s,12,'red',True,'word')
def boxtext(p,x,y,w,h,hed,body,fill='subtle'):
    p.rect(x,y,w,h,fill);t(p,x+4.7,y+7.5,hed,10.3,'jade',True)
    return para(p,x+4.7,y+15.2,w-9.4,body,10.1,5.45,'ink','sans')
series_names=dict(zip([f'2.{i}' for i in range(1,5)],['V-Map','C-Map','I-Map','T-Map']))
series_names.update(zip([f'3.{i}' for i in range(1,7)],[c+'-Ranking' for c in 'RCFPEM']))
# COSL section headings use their Chinese technical domain names.
def detail(p,y,code,ttl,sub,x=20,xx=190):
    if code in series_names:
        t(p,xx,y,series_names[code],8.9,'muted',False,'word','right')
    t(p,x,y,code,10.2,'red',True)
    t(p,x+10.8,y,ttl,11.7,'ink',True,'sans')
    t(p,x+10.8,y+5.7,sub,9.35,'muted',limit=xx-x-11)
def chap(p,y,n,title,code=None):
    p.rect(20,y-5,1.5,6.8,'red')
    t(p,24,y,'第'+n+'章',15.2,'ink',True,'serif')
    t(p,48,y,title,15.2,'ink',True,'serif')
    if code:t(p,190,y,code,10.3,'jade',True,'word','right')
def finding(p,y,n,title,body,scope):
    rule(p,y-8);num(p,20,y+1.5,n)
    t(p,30.4,y+1.6,title,14.1,'jade',True,'serif',limit=160)
    bottom=para(p,30.4,y+12.2,159,body,11,6.65)
    para(p,30.4,max(bottom+1.3,y+35.4),159,scope,8.4,4.55,'muted','sans')
def smalltag(p,x,y,s): t(p,x,y,s,8.3,'muted',True)
def badge(p,x,y,s):
    p.dot(x,y-1.3,3.25,'jade');t(p,x,y-.05,s,8.2,'white',True,'sans','center')

# Cover geometry. The files are unmodified official vector signatures.
def mark_geometry(name):
    with fitz.open(WORK / (name + '.pdf')) as doc:
        page_box = doc[0].rect
        paths = [shape['rect'] for shape in doc[0].get_drawings() if shape['fill']]
    def bounds(group):
        result = fitz.Rect(group[0])
        for item in group[1:]:
            result |= item
        return result
    ink = bounds(paths)
    if name == 'lockup':
        return page_box, ink, None
    # Select the main Chinese line. Its lower English line and the emblem or brush flourish
    # have different heights in the two marks and must not determine the Chinese type size.
    if name == 'openatom':
        letters = [r for r in paths if r.x0 > page_box.width * .18 and r.y1 < page_box.height * .65]
    else:
        letters = [r for r in paths if r.x0 > page_box.width * .15 and r.y1 < page_box.height * .75]
    return page_box, ink, bounds(letters)

p=page('封面')
mark=ElementTree.parse(REPO/'brand/cosd/v0.3/assets/mark-light.svg')
symbol=[]
for shape in mark.findall('{http://www.w3.org/2000/svg}polygon'):
    points=[tuple(map(float,pair.split(','))) for pair in shape.get('points').split()]
    symbol.append((points,shape.get('fill').lstrip('#').upper()))
xs=[x for points,_ in symbol for x,y in points]
ys=[y for points,_ in symbol for x,y in points]
symbol_width=10.4
scale=symbol_width/(max(xs)-min(xs))
short_name='中国开源发展报告'
signature_width=max(width('COSD',21.8,'word',True),width(short_name,8.6,'sans',True))
signature_gap=2.4
signature_left=105-(symbol_width+signature_gap+signature_width)/2
text_center=signature_left+symbol_width+signature_gap+signature_width/2
for points,color in symbol:
    p.poly([(signature_left+(x-min(xs))*scale,23.1+(y-min(ys))*scale) for x,y in points],
           'jade' if color==PAL['jade'] else 'red')
t(p,text_center,28.65,'COSD',21.8,'ink',True,'word','center')
t(p,text_center,33.15,short_name,8.6,'ink',True,'sans','center')
t(p,105,36.9,'CHINA OPEN SOURCE DEVELOPMENT REPORT',5.85,'ink',False,'sans','center')
t(p,105,104,'2026',36,'red',True,'word','center')
t(p,105,125.1,'中国开源发展报告',43,'ink',True,'serif','center')
t(p,105,137.2,'China Open Source Development Report 2026',13.2,'jade',False,'word','center')
t(p,105,248.7,'共同牵头编制',8.5,'muted',False,'sans','center')
paired=[]
for name,height in [('openatom',3.55),('singularity',4.14)]:
    box, ink, chinese=mark_geometry(name)
    paired.append((name,box,ink,chinese,height/chinese.height))
gap=11.7
left=(210-gap-sum(ink.width*scale for _,_,ink,_,scale in paired))/2
_,_,foundation_ink,foundation_type,foundation_scale=paired[0]
pair_center_y=262.4+((foundation_ink.y0+foundation_ink.y1)/2-foundation_type.y1)*foundation_scale
for name,box,ink,chinese,scale in paired:
    img(p,name,left-ink.x0*scale,pair_center_y-(ink.y0+ink.y1)*scale/2,
        box.width*scale,box.height*scale)
    left+=ink.width*scale+gap

foreword=json.loads(Path(__file__).with_name('foreword.json').read_text())
evidence=json.loads((Path(__file__).parent/'data/observations.json').read_text())
p=page('序言')
t(p,26.5,48,'序言',28.2,'ink',True,'serif')
t(p,190,286.5,'i',11,'jade',True,'word','right')

def contents_page(name):
    p=page(name)
    t(p,20,32,'目录',28.2,'ink',True,'serif')
    rule(p,40,lw=.55)
    return p

# Contents I
p=contents_page('目录')
ftitle(p,20,52.5,'卷首')
def nav(x,y,xx,label,start,end=None):
    contents_entries.append((p,x,y,xx,label,start,end))
nav(74,52,112,'序言','序言')
nav(129,52,190,'执行摘要','执行摘要')
t(p,20,64.5,'全球变化与中国洞察',13.2,'red',True)
t(p,107,64.5,'从标准到行动',13.2,'red',True)
nav(20,74,97,'三种观察，三种分布','三种观察，三种分布')
nav(20,82.7,97,'全球开源的八大变化','全球变化（一）','全球变化（二）')
nav(20,91.4,97,'中国开源的八大发现','中国洞察（一）','中国洞察（二）')
nav(107,74,190,'标准化基础与国际合作','标准化基础','在研进展与国际共建')
nav(107,82.7,190,'一套共同的观察语言','一套共同的观察语言')
nav(107,91.4,190,'把评价用在下一轮投入上','行动主张')
rule(p,97,lw=.30)
nav(20,105.3,190,'如何读懂一页综合图','如何读懂一页综合图')
rule(p,112)
chap(p,125,'一','从开放协作到公共价值')
detail(p,139,'1.1','从中国发起，到共同维护','开源鸿蒙（OpenHarmony）从开放代码到共同发版与设备适配')
detail(p,154,'1.2','哪些开源发展目标值得追踪？','从人才与技术供给，到全球协作与公共价值')
detail(p,169,'1.3','怎样逐年衡量进展？','OSDI 指标、OSIDX 分项指数与公开复算')
rule(p,183.7)
chap(p,198,'二','中国开源生态地图','COSO')
detail(p,212,'2.1','活跃地图','各省市的参与规模、平台覆盖与账号去重')
detail(p,227,'2.2','贡献地图','开发者贡献的地域分布与同期比较')
detail(p,242,'2.3','项目影响地图','项目发起地与跨区域协作')
detail(p,257,'2.4','人才地图','十座城市的人才存量、净增、增速与留存')

# Contents II
p=contents_page('目录（续一）')
chap(p,55,'三','中国开源影响力榜','COSR')
for j,(title,sub) in enumerate([
    ('行政区划','中国省市与全球同级地区的项目影响'),
    ('企业','企业发起的项目、年度与月度排名、跨组织贡献'),
    ('基金会','开放原子与国际同类基金会、项目毕业与维护交接'),
    ('项目','全球百强与中国百强、项目归属与维护者'),
    ('新势力仓库与项目','新建仓库、多平台组件与新项目'),
    ('模型','同类任务中不同模型版本的复用影响力')
]):
    detail(p,69+14.3*j,'3.'+str(j+1),title,sub)
rule(p,156)
chap(p,170.5,'四','中国开源技术全景','COSL')
for j,(title,sub) in enumerate([
    ('操作系统','开源鸿蒙（OpenHarmony）、开源欧拉（openEuler）、开放麒麟（openKylin）'),
    ('数据库','OpenTenBase、GreatSQL、IvorySQL 的技术路线与上游维护'),
    ('AI 与具身智能','OpenLoong 人形机器人、OpenLET 数据集与软硬件协作'),
    ('工业软件与物联网','Open supOS 工业平台、电鸿设备的接入与互操作'),
    ('智能体技术全景（Agentic AI）','开源九问、AgentScope 等项目如何连接工具、编排任务与运行智能体'),
    ('基金会怎样组织长期维护','以开源鸿蒙和开源欧拉为例，观察项目毕业后的评审、发版与交接')
]):
    detail(p,184.7+14.3*j,'4.'+str(j+1),title,sub)

# Contents III
p=contents_page('目录（续二）')
chap(p,55,'五','中国大模型开源与全球协作','COSA')
for j,(title,sub) in enumerate([
    ('模型供给与贡献','Hugging Face 上中国团队发布的基座、任务覆盖与配套资源'),
    ('复用网络与影响力','追踪 Qwen、DeepSeek 的境外复用，以 ModelRank 观察版本影响'),
    ('模型开源开放分级','对照发布许可与训练材料，看哪些中国模型能被改编、再训练与复现')
]):
    detail(p,72+17*j,'5.'+str(j+1),title,sub)
rule(p,128)
chap(p,142.5,'六','关键洞察与政策建议')
detail(p,160,'6.1','十二项关键洞察','从人才与区域、组织与维护、模型复用和产业应用归纳中国实践')
detail(p,180,'6.2','十大政策建议','把前五章的发现落实到支持对象、评价指标和成效复核')
rule(p,199)
t(p,20,217.3,'附录 A',10.2,'red',True);t(p,40,217.3,'指标体系与数据来源',11.7,'ink',True)
t(p,40,223.2,'标准、OpenRank、ModelRank、开放分级、标签补正与统计边界',9.35,'muted')
t(p,20,237,'附录 B',10.2,'red',True);t(p,40,237,'开源发展监测指标建议与开放数据集',11.7,'ink',True)
t(p,40,242.9,'编写组提出的 OSDI 指标、OSIDX 指数试算、开放样表与纠错办法',9.35,'muted')
t(p,20,258,'致谢',11.7,'jade',True)
t(p,20,270.3,'后记',11.7,'jade',True);t(p,40,270.3,'OSIDX 作为公共数据服务',11.1)

# Two cases introduce the common question behind the global and Chinese reports.
p=head('执行摘要','执行摘要','中国开源的年度观察','执行摘要','一台设备装上开源鸿蒙之后，厂商遇到的问题，怎样进入社区的下一个版本？')
para(p,20,74.4,170,'开源鸿蒙（OpenHarmony）是开放原子首批毕业项目之一。厂商可依照社区公开的规则验证设备兼容性，并将问题交回社区。在模型领域，海外 Open R1 团队用 DeepSeek-R1 生成的解题数据训练千问模型，再公开新模型的权重，供他人继续开发。',11.45,6.65)
p.rect(20,98.8,1.35,12,'red')
t(p,25,107.3,'开放之后，谁能继续开发、独立维护并从中受益？',14.6,'jade',True,'serif',limit=165)
para(p,20,120.6,170,'人工智能正在改变知识的生产与分享。我们编制这份报告，是想弄清中国团队开放的成果怎样被各地社区用起来。谁已经能够独立改进，谁还缺少训练材料、适配工具或维护人员？回答这些问题，有助于基金会和伙伴判断下一笔支持应投向哪里。',11.35,6.5)
para(p,20,143.4,170,'《2026 全球开源发展报告》（GOSD）已用开源发展目标（OSDGs）和开源发展指标（OSDI）比较各地的开发者贡献与模型复用。这套框架借鉴联合国可持续发展目标，以目标指明方向，以指标检验进展。本报告沿用同一把尺度，让中国实践可以与全球趋势相互对照。',11.35,6.5)
rule(p,163.9)
ftitle(p,20,174.1,'从中国实践出发的四个观察视角')
lenses=[
 ('COSO','中国开源生态地图','开发者在哪里参与，又在哪里持续贡献？'),
 ('COSR','中国开源影响力榜','哪些企业、基金会和项目组织了跨机构协作？'),
 ('COSL','中国开源技术全景','从操作系统到智能体，中国团队维护哪些关键技术？'),
 ('COSA','中国大模型开源与全球协作','谁沿中国模型继续开发，发布条件允许复用到哪一步？')]
for i,(code,title,body) in enumerate(lenses):
    y=185.8+i*11.2
    t(p,20,y,code,12.1,'red',True,'word')
    t(p,39.5,y,title,10.5,'ink',True,limit=58)
    t(p,99,y,body,10,'muted',limit=91)
    rule(p,y+4.3,lw=.38)
para(p,20,236.4,170,'本报告提出试算开源发展指数（OSIDX），以 OpenDigger 的开放数据和 OpenRank 的计算方法为基础，逐年公开指标定义、数据与算例。各国伙伴可以复算，也可把开源鸿蒙的项目治理规则和兼容性测评办法用于本地项目。这些开放的数据、工具与治理经验，也是中国团队可以持续贡献给全球开源社区的公共产品。',11.15,6.4)
note(p,'报告年度为 2026 年 1 月 1 日至 12 月 31 日。')

p=head('三种观察，三种分布','执行摘要','观察方法  /  地域归属','三种观察，三种分布','假设一个项目由中国团队发起。一位巴西开发者提交修改，一位德国维护者完成评审。这次协作涉及三个国家，参与人数、开发者贡献和项目影响分别记在哪里？')
geo_rows=[
    ('01','活跃参与','开发者在哪里参与？','按开发者所在地数人。巴西、德国各有一个参与账号。同一账号在多个仓库活动，整个观察期只计一次。','窗口内去重账号数','人的位置'),
    ('02','开发者贡献','哪些地方的人共同建设项目？','提交修改和评审都会留下协作记录。把每位开发者的社区贡献分归入其所在地，人数相同的两地也会有不同的贡献分。','开发者社区 OpenRank 分','贡献者的位置'),
    ('03','项目影响','哪些地方发起的项目连接了更多协作？','项目按发起地归集。例中的项目记入中国，境外开发者的贡献仍在各自所在地体现。项目的 OpenRank 分衡量它在协作网络中的位置。','项目 OpenRank 分','项目的发起地')]
for i,(idx,title,question,explanation,unit,level) in enumerate(geo_rows):
    top=76+i*53.6
    rule(p,top)
    num(p,20,top+7.7,idx)
    t(p,30,top+7.7,title,13.4,'red',True,'serif')
    t(p,190,top+7.7,unit,9.1,'muted',False,'sans','right')
    img(p,'geo-reading-'+str(i+1),20,top+11,72.2,34.4)
    t(p,101,top+19.3,question,11.7,'ink',True,limit=89)
    para(p,101,top+28.1,89,explanation,10.35,5.7,'ink')
rule(p,235.7)
t(p,20,244.3,'实际月榜',9.9,'red',True)
t(p,43.5,244.3,'2026 年 11 月，开源鸿蒙有 2,724 个参与账号，项目 OpenRank 为 5,974.36 分。',10,'ink',limit=146.5)
t(p,43.5,251.6,'以上两项实测值来自 OpenShare 中国项目月榜，分别反映参与规模与项目的协作影响。',9.1,'muted',limit=146.5)
t(p,20,266.2,'报告年度',9.9,'red',True)
t(p,43.5,266.2,'2026 年 1 月—2026 年 12 月',11.1,'ink',True)

def trend(p,y,n,ttl,exp,small):
    rule(p,y-4)
    num(p,20,y+4,n)
    t(p,30,y+4,ttl,14.1,'red',True,'serif',limit=158)
    para(p,20,y+14,91,exp,10.45,5.65)
    t(p,121,y+13.5,small,8.2,'muted',True,limit=69)
def bars(p,y,vals,maxv,x=121,xx=190,labelw=17,span=32,step=6,fmt=lambda x:str(x)):
    for j,(lab,val,c) in enumerate(vals):
        yy=y+j*step
        label_color='red' if c=='red' else 'ink'
        t(p,x,yy,lab,8.7,label_color,limit=labelw-1)
        p.rect(x+labelw,yy-2.4,span*val/maxv,2.25,c)
        t(p,xx,yy,fmt(val),9.1,label_color,True,'sans','right')

p=head('全球变化（一）','全球变化与中国洞察','开发活动加速，开源参与面扩大','2025—2026：全球开源的八大变化','GitHub 上的代码协作更加频繁，Hugging Face 上可供复用的模型和数据日益丰富。把目光转向贡献者所在的地区，中国、印度以及其他全球南方国家也有更多人参与。',spread='01—04')
ys=[79,125.8,172.6,219.4]
trend(p,ys[0],'01','AI 进入开发流程，开发活动明显加速','GitHub 观测到推送、提交、自动化作业和修改请求同步增长。3 月至 9 月，可检测到由智能体起草的修改请求占比从 17% 升至 40% 以上。审查、采纳与后续维护由此更值得单独观察。','2026 年度活动量 ÷ 2025 年度活动量')
bars(p,ys[0]+21,[('推送',2.67,'jade'),('提交',2.66,'jade'),('自动作业',3.24,'jade'),('修改请求',2.42,'jade')],3.24,step=5.55,fmt=lambda a:f'{a:.2f} 倍')
trend(p,ys[1],'02','开放资产从代码延伸到模型与数据','2026 年第二季度，全球公开代码仓库约 4.54 亿个，同比增加 22.3%。截至 8 月，Hugging Face 上有约 296 万个公开模型、100 万个数据集。要了解可用的创新资源，三类资产都要跟踪。','Hugging Face 公开资产，2026 年 1—8 月增幅')
bars(p,ys[1]+24,[('模型',21.8,'jade'),('数据集',40.6,'jade')],40.6,step=8,fmt=lambda a:f'+{a:.1f}%')
trend(p,ys[2],'03','全球南方有更多开发者参与','与上个报告年度相比，中国活跃开发者规模增长 42.0%，印度增长 28.4%。巴西、印度尼西亚、越南、埃及、菲律宾和南非六国合计增长 29.2%。','相邻两个 GOSD 报告年度，活跃规模增幅')
bars(p,ys[2]+21,[('中国',42.0,'red'),('印度',28.4,'faded'),('南方六国',29.2,'faded')],42,step=7,fmt=lambda a:f'+{a:.1f}%')
trend(p,ys[3],'04','地区比较表中，中国开发者贡献超过美国','按开发者所在地归集，中国贡献从上个报告年度的 300.8 万增至 442.9 万 OpenRank 分，超过同期美国的 424.0 万分。这项比较反映两地开发者在协作中承担的工作。','2025.07—2026.06 地区表，万 OpenRank 分')
bars(p,ys[3]+24,[('中国',442.9,'red'),('美国',424.0,'faded')],442.9,step=8,fmt=lambda a:f'{a:.1f}')
note(p,'全球参照取自《2026 全球开源发展报告》（GOSD）第 xii 页及图 2-13。地区年度为 7 月至次年 6 月。','GitHub Octoverse 的年度截至 9 月 30 日，含公开与私有仓库。模型与数据集取自 Hugging Face 夏季报告。')

p=head('全球变化（二）','全球变化与中国洞察','全球协作的影响力在哪里汇聚？','2025—2026：全球开源的八大变化','把视角从开发者转向他们共同使用和维护的成果，全球格局又有不同。一个被广泛改编的模型、一家连接众多项目的基金会，都能让各地开发者围绕同一项技术工作。',spread='05—08')
trend(p,ys[0],'05','一个模型也能扩大一地的全球影响','六月全球模型百强中，德国和英国各有一个版本入榜，却分列前两位。来自杭州的 Qwen2.5-7B 列第三。复用关系使这些发布团队的影响超出了所在地。','2026 年 6 月，全球模型榜前三 · ModelRank 分')
bars(p,ys[0]+21,[('FLUX.1-dev',19362.3,'faded'),('SDXL 1.0 Base',14365.8,'faded'),('Qwen2.5-7B',13908.8,'red')],19362.3,labelw=25,span=24,step=7,fmt=lambda a:f'{a:,.1f}')
trend(p,ys[1],'06','全球企业月榜出现中美项目组合的交替','2026 年 2 月，微软发起的项目组合在全球企业月榜居首。3 月华为超过微软，并持续到 6 月。若看 2025 年 7 月至 2026 年 6 月的整段记录，微软仍居第一，华为第二。','2026 年 3 月，发起项目组合 OpenRank 分')
bars(p,ys[1]+24,[('华为',12344.42,'red'),('微软',11759.49,'faded')],12344.42,step=8,fmt=lambda a:f'{a:,.2f}')
trend(p,ys[2],'07','开放原子升至全球基金会榜第二','2025 年 6 月，开放原子关联项目的协作影响分值超过 Apache。随后一个报告年度汇总，Linux 基金会及子基金会合计居首，开放原子第二，Apache 第三。','2025 年 6 月，基金会项目组合 OpenRank 分')
bars(p,ys[2]+21,[('Linux 合组',21744.37,'faded'),('开放原子',9313.85,'red'),('Apache',9105.36,'faded')],21744.37,step=7,fmt=lambda a:f'{a:,.2f}')
trend(p,ys[3],'08','智能体工具沿任务分工，头部项目更替快','从 2025 年 7 月到 2026 年 6 月，GitHub 智能体工具协作影响榜的前三名全部更替。到 9 月，86 个工具项目已经分布在 12 类任务中，涵盖编码、编排、工具连接和运行支撑。','2026 年 9 月工具名录，按仓库创建时间分组')
p.rect(121,ys[3]+20,69,3.8,'light');p.rect(121,ys[3]+20,69*48/86,3.8,'jade')
t(p,121,ys[3]+31,'48 / 86',16,'jade',True,'word')
t(p,190,ys[3]+30.8,'2025 年以来新建',8.9,'muted',False,'sans','right')

def panel(p,x,y,n,title,scope,fill='subtle'):
    p.rect(x,y,82.5,50.4,fill)
    p.dot(x+5.9,y+6.6,2.55,'jade')
    t(p,x+5.9,y+7.65,str(n),8.1,'white',True,'sans','center')
    t(p,x+11,y+8,title,11.25,'ink',True,limit=69)
    t(p,x+3.6,y+15.5,scope,8.3,'muted',limit=75)
    p.line(x+3.6,y+18.5,x+78.9,y+18.5,'rule',.42)

def judgment(p,x,y,n,heading,body):
    p.dot(x+2.6,y-1.27,2.35,None,'jade',.75)
    t(p,x+2.6,y-.24,str(n),7.8,'jade',True,'sans','center')
    t(p,x+8,y,heading,11.15,'jade',True,limit=74.5)
    return para(p,x,y+7.7,82.5,body,10.45,5.7,'ink')

def arrow(p,x,y,x2,y2,col='jade',lw=1.0):
    import math
    p.line(x,y,x2,y2,col,lw)
    angle=math.atan2(y2-y,x2-x); tip=1.75
    p.poly([(x2,y2),(x2-tip*math.cos(angle)-.75*math.sin(angle),y2-tip*math.sin(angle)+.75*math.cos(angle)),
            (x2-tip*math.cos(angle)+.75*math.sin(angle),y2-tip*math.sin(angle)-.75*math.cos(angle))],col)

# Each numbered finding has a figure, an interpretation, and a source.
source_urls={r['key']:r['url'] for r in evidence['references'] if 'key' in r}
def finding_sources(p,items):
    x=20
    for label,key in items:
        size=8.35
        w=width(label,size,'sans')
        t(p,x,188.2,label,size,'muted')
        rect=fitz.Rect(x,184.9,x+w,189.55)*fitz.Matrix(72/25.4,72/25.4)
        source_links.append((pages.index(p),list(rect),source_urls[key]))
        x+=w+2.85
    assert x-2.85<=190

def pair_of_metrics(p,x,y,entries):
    p.line(x+40.3,y+22.8,x+40.3,y+45.2,'rule',.52)
    for j,(value,unit,label,color) in enumerate(entries):
        xx=x+(4 if j==0 else 44)
        size=16.4
        t(p,xx,y+32.3,value,size,color,True,'word')
        t(p,xx+width(value,size,'word',True)+1.1,y+32.3,unit,9.3,color,True)
        t(p,xx,y+42.3,label,8.75,'ink',limit=35)

fig=evidence['china_findings']
x1,x2=20,107.5
y1,y2=77,132.5
p=head('中国洞察（一）','全球变化与中国洞察','从城市到项目，开源协作在哪里汇聚？','中国开源的八大发现','十城调查呈现了北京、上海、杭州各自的人才优势，模型发布记录又让杭州的影响更清晰。再看两张月榜，可以分别读出开放原子关联项目的整体表现和开源鸿蒙自身的协作影响。',spread='01—04')
talent=fig['talent']
panel(p,x1,y1,1,'三座城市，三种人才优势','高影响力参与者 · 固定十城 · 2025.07—2026.06')
for j,(val,city,kind) in enumerate([(f"{talent['beijing_stock']} 人",'北京','期末存量'),
                                   (f"+{talent['shanghai_net_gain']} 人",'上海','年度净增'),
                                   (f"+{talent['hangzhou_growth_pct']}%",'杭州','年度增速')]):
    x=x1+3.7+25*j
    if j:p.line(x-1.9,y1+23,x-1.9,y1+44.3,'rule',.45)
    t(p,x,y1+29,val,13.8,'red' if j==0 else 'jade',True,limit=22.5)
    t(p,x,y1+37,city,9.9,'ink',True)
    t(p,x,y1+44,kind,8.4,'muted')

city=fig['city_models']
hz_downloads=sum(city['hangzhou_accounts'].values())
national_downloads=city['model_downloads_cn']
hz_share=hz_downloads/national_downloads
panel(p,x2,y1,2,'杭州开源模型下载量居全国样本首位','Hugging Face · 全国 147 个机构账号 · 10 月 17 日','tint')
t(p,x2+4,y1+30.1,f'{hz_share:.2%}',17.6,'red',True,'word')
t(p,x2+78.4,y1+29.7,'仅千问和 DeepSeek 两个杭州账号',8.8,'ink',False,'sans','right',51)
p.rect(x2+4,y1+34,74.5,2.7,'light')
p.rect(x2+4,y1+34,74.5*hz_share,2.7,'red')
t(p,x2+4,y1+44.4,f'两账号合计 {hz_downloads/1e8:.2f} 亿次  /  全国样本 {national_downloads/1e8:.2f} 亿次',8.7,'ink',limit=74.5)

panel(p,x1,y2,3,'开放原子 2 月再度超过 Apache','基金会关联项目月度 OpenRank · 两家基金会的相对次序','tint')
months=fig['foundation']['monthly']
t(p,x1+4,y2+24,'2026 年 1 月',8.3,'muted',True)
t(p,x1+78.5,y2+24,'2026 年 2 月',8.3,'muted',True,'sans','right')
for key,label,col,left_y,right_y in [('apache','Apache','jade',32.6,43.2),('openatom','开放原子','red',43.2,32.6)]:
    t(p,x1+4,y2+left_y,f"{label}  {months['1'][key]:,.2f}",9.45,col,True,limit=30)
    t(p,x1+78.5,y2+right_y,f"{months['2'][key]:,.2f}  {label}",9.45,col,True,'sans','right',31)
    p.line(x1+34,y2+left_y-1.3,x1+49,y2+right_y-1.3,col,.95)
    p.dot(x1+34,y2+left_y-1.3,.82,col)
    p.dot(x1+49,y2+right_y-1.3,.82,col)

projects=fig['project_board']
panel(p,x2,y2,4,'开源鸿蒙位列全球项目 OpenRank 榜首','2026 年 11 月全球项目月榜 · 项目协作影响力前三名')
for j,row in enumerate(projects['top3']):
    yy=y2+26.8+8.15*j
    color='red' if j==0 else 'jade'
    t(p,x2+4,yy,row['name'],9.1,color,True,limit=24.6)
    p.rect(x2+30,yy-2.55,28.4*row['openrank']/projects['top3'][0]['openrank'],2.5,color)
    t(p,x2+78.4,yy,f"{row['openrank']:,.2f}",9.85,color,True,'word','right')
finding_sources(p,[('① GOSD 图 2-12','ten_cities'),('② 全国机构底表','supply'),('五城调查','five_cities'),
                   ('③ 基金会 1 月榜','jan'),('2 月榜','feb'),('④ 全球项目 11 月榜','projects'),('GOSD 主期榜','gosd_projects')])
rule(p,193.3)
ftitle(p,20,202.5,'从城市的人才优势，看到项目的协作能力')
judgment(p,x1,214,1,'找导师看存量，育新人看增长','十城样本以个人 OpenRank 前 5% 识别高影响力人才。基金会招募导师可看长期积累，安排维护者培养则可结合净增人数和增速选择城市。')
judgment(p,x2,214,2,'两个杭州账号已占全国样本过半','按发布机构所在城市归集，杭州仅这两个账号的下载量便超过其余所有账号之和。7 月的五城调查中，杭州的下载、点赞和直接衍生数也都居首。')
judgment(p,x1,246.2,3,'从 1 月落后到 2 月领先','2025 年 6 月，开放原子的分值曾超过 Apache。今年 1 月一度落后，2 月又领先 262.40 分。基金会可回查项目月度记录，辨认哪些社区带动了变化。')
judgment(p,x2,246.2,4,'基金会毕业项目持续吸引开发者','在 2025 年 7 月至 2026 年 6 月的全球项目榜，开源鸿蒙以 75,809.42 分居首。这个开放原子毕业项目在 11 月仍居榜首，当月有 2,724 个账号参与。')

p=head('中国洞察（二）','全球变化与中国洞察','从算力到模型，谁在接着开发？','中国开源的八大发现','华为 CANN 让开发者能在昇腾上运行模型，蚂蚁把模型、训练和推理工具一并开放。技术供给能走多远，还要看发布者给了哪些使用权利，以及境外团队是否真的在中国模型上继续开发。',spread='05—08')
emerging=fig['emerging']
panel(p,x1,y1,5,'华为 CANN 居全球新势力项目榜首','按本期新建仓库归集的项目榜 · 2025.07—2026.06')
pair_of_metrics(p,x1,y1,[(f"{emerging['cann_openrank']:,.2f}",'分','项目 OpenRank','red'),
                         (str(emerging['cann_repos']),'个','纳入榜单的组件仓库','jade')])

ant=fig['ant']
panel(p,x2,y1,6,'蚂蚁 InclusionAI 成为 AI 全链开源标杆','百灵模型与配套工程工具 · 按公开项目的功能举例','tint')
for j,(role,project) in enumerate(ant['layers']):
    xx=x2+(4 if j%2==0 else 44)
    yy=y1+26.6+7.6*(j//2)
    t(p,xx,yy,role,8.6,'muted')
    t(p,xx+11.9,yy,project,10.1,'jade',True,limit=25.9)
p.line(x2+4,y1+38.1,x2+78.5,y1+38.1,'rule',.4)
t(p,x2+4,y1+45.4,f"{ant['datasets']} 个数据集",9.4,'ink',True)
t(p,x2+78.5,y1+45.4,f"累计下载 {ant['dataset_downloads']/10000:.1f} 万次",9.65,'red',True,'sans','right')

openness=evidence['model_openness']
all_open=openness['world_high_license']
china_open=openness['china_high_license']
panel(p,x1,y2,7,'中国高开放许可模型版本数全球第一','OpenGauge · 全球 889 个受评版本 · 11 月 11 日','tint')
for j,(label,value,col) in enumerate([('中国发布',china_open,'red'),('其余合计',all_open-china_open,'jade')]):
    yy=y2+27.1+7.7*j
    t(p,x1+4,yy,label,9.05,col,True)
    p.rect(x1+27,yy-2.6,34.5,2.55,'light')
    p.rect(x1+27,yy-2.6,34.5*value/china_open,2.55,col)
    t(p,x1+78.5,yy,str(value),11.7,col,True,'word','right')
t(p,x1+4,y2+44.2,f'全球 {all_open} 个高开放许可版本中，中国占 {china_open/all_open:.1%}。',8.8,'ink',limit=74.5)

cross=fig['cross_border']
total=cross['known_both_cross_border']
origin=cross['china_base']
panel(p,x2,y2,8,'中国模型成为跨国开发的起点','双方发布地可识别的跨国直接派生关系 · 9 月 13 日')
t(p,x2+4,y2+30.2,f'{origin:,}',17.8,'red',True,'word')
t(p,x2+25,y2+30.1,f'/ {total:,} 对',10.4,'muted')
t(p,x2+78.4,y2+30.2,f'{origin/total:.1%}',12.8,'jade',True,'word','right')
p.rect(x2+4,y2+35.1,74.5,3.15,'light')
p.rect(x2+4,y2+35.1,74.5*origin/total,3.15,'red')
t(p,x2+4,y2+44.2,f"其中 {cross['china_to_us']:,} 对由中国基座接续到美国团队。",8.8,'ink',limit=74.2)
finding_sources(p,[('⑤ GOSD 图 3-16、3-17','emerging'),('⑥ 蚂蚁项目全景','ant'),('数据集底表','supply'),
                   ('⑦ 图 5-11、5-12','grading'),('⑧ 图 5-6','model_relations')])
rule(p,193.3)
ftitle(p,20,202.5,'从工程协作，追到开放成果的下一位使用者')
judgment(p,x1,214,5,'跨仓协作连接算子与运行工具','CANN 的算子、通信和运行工具分布在不同仓库。按协作事件剔除机器人后，5,282 个账号中有 1,868 个参与了至少两个仓库。')
judgment(p,x2,214,6,'数据下载与训练材料各有记录','10 月，蚂蚁的数据集下载量居浙江受观测组织首位。11 月，40 个受评模型版本全部达到高开放许可等级，其中 8 个还提供了足以再训练的材料。')
judgment(p,x1,246.2,7,'许可开放后，训练材料仍值得补齐','高开放许可涵盖 O2 至 O4 级。中国 415 个受评版本中，354 个达到这一条件，其中 56 个还具备再训练所需材料。基金会可优先支持项目补齐训练代码和数据说明。')
judgment(p,x2,246.2,8,'沿改编关系找到境外合作伙伴','在能定位双方的跨国关系中，53.8% 从中国基座起步。全部直接派生关系中约 2.59% 能定位双方。基金会可从已识别的下游团队了解适配需求。')

# Standards, evaluation and policy action
p=head('标准化基础','从标准到行动','评价依据  /  已发布标准','开源评价的标准化基础','衡量开发者贡献，从标准中确定哪些行为可以计入。评价模型开放程度，分别核对使用者享有哪些权利、能取得哪些材料。两类评价各有相应的标准依据。')
def standard_group(p,y,ttl,goal,rows):
    rule(p,y-5.2)
    t(p,20,y+1.4,ttl,12.5,'red',True,'serif')
    t(p,190,y+1.3,goal,8.7,'muted',False,'sans','right')
    for j,(typ,cod,desc) in enumerate(rows):
        yy=y+11+j*8
        t(p,20,yy,typ,8.85,'muted')
        t(p,34,yy,cod,9.6,'ink',True)
        t(p,83,yy,desc,9.6,'ink',limit=107)
standard_group(p,83,'术语、元数据与许可证','统一对象、字段和权利表述',[
 ('团体标准','T/CESA 1269—2023','信息技术　开源　术语与综述'),
 ('团体标准','T/CESA 1291—2023','信息技术　开源　元数据通用要求'),
 ('国家标准','GB/T 44272—2024','信息技术　开源　开源许可证框架')])
standard_group(p,123,'开源治理与评价','《信息技术　开源治理》系列团体标准',[
 ('团体标准','T/CESA 1270.1—2023','第 1 部分　总体框架'),
 ('团体标准','T/CESA 1270.2—2023','第 2 部分　企业治理评估模型'),
 ('团体标准','T/CESA 1270.3—2023','第 3 部分　社区治理框架'),
 ('团体标准','T/CESA 1270.4—2023','第 4 部分　项目评估模型'),
 ('团体标准','T/CESA 1270.5—2023','第 5 部分　开源贡献者评估模型')])
standard_group(p,179,'模型开源开放分级','分别核对使用许可与发布材料',[
 ('行业标准','SJ/T 12304—2026','人工智能　关键基础技术　大模型技术体系开源开放分级评估规范')])
standard_group(p,205,'软件物料清单与供应链','登记组成、来源及依赖',[
 ('行业标准','SJ/T 12097—2026','信息技术　软件物料清单数据格式规范'),
 ('国家标准','GB/T 43698—2024','网络安全技术　软件供应链安全要求')])
boxtext(p,20,232.5,170,27.5,'标准怎样用到观察中','T/CESA 1270.3 给出社区协作的计算示例，1270.4 区分项目健康度、影响力与成熟度。报告用 OpenRank 描述协作影响，结合版本发布和维护交接记录，考察项目能否持续。')
note(p,'据全国标准信息公共服务平台、T/CESA 系列标准文本及工信部行业标准公告。SJ/T 12304 于 2026 年 12 月 1 日实施。')

p=head('在研进展与国际共建','从标准到行动','评价依据  /  在研项目','中国牵头的标准研制与国际合作','在人工智能物料清单领域，中国电子技术标准化研究院、华东师范大学等单位共同起草数据格式和实施指南。在开源治理领域，中方专家牵头在 IEEE 推进三项评价标准。')
ftitle(p,20,81,'软件与人工智能物料清单','red')
t(p,20,90.5,'计划编号',8.8,'muted',True);t(p,73,90.5,'项目题名及研制类别',8.8,'muted',True)
for j,(cod,ttl,kind) in enumerate([
 ('20263049-Z-469','人工智能　基础共性　人工智能物料清单数据格式规范','国家标准化指导性技术文件登记项目'),
 ('20263051-Z-469','人工智能　基础共性　人工智能物料清单实施指南','国家标准化指导性技术文件登记项目'),
 ('2025-1696T-SJ','信息技术　软件物料清单工具能力要求','电子行业标准计划'),
 ('2025-1697T-SJ','信息技术　软件物料清单实施指南','电子行业标准计划')]):
    y=96+15*j;rule(p,y,lw=.35)
    t(p,20,y+7,cod,10.7,'jade',True)
    t(p,73,y+6.4,ttl,10.1,'ink',True,limit=117)
    t(p,73,y+12,kind,8.6,'muted')
ftitle(p,20,166,'从开源治理团体标准到 IEEE 在研项目','red')
para(p,20,174.5,170,'华东师范大学数据科学与工程学院在电子标准院指导下牵头制定了《信息技术　开源治理》系列团体标准。下表三项议题对应的 IEEE 项目于 2026 年 9 月 25 日获批立项，现处于研制阶段（Active PAR）。电子标准院杨丽蕴担任 IEEE 开源工作组主席。',10.55,5.45)
for x,txt in [(23,'相关团体标准'),(68,'IEEE 项目'),(99,'国际项目研制议题')]:
    t(p,x,192,txt,8.6,'muted',True)
for j,(domestic,cod,ttl,english) in enumerate([
 ('T/CESA 1270.2—2023','P4208','企业治理与评估模型','Enterprise Governance and Assessment Model'),
 ('T/CESA 1270.4—2023','P4209','项目评价模型','Project Evaluation Model'),
 ('T/CESA 1270.5—2023','P4210','开源贡献者评估模型','Open Source Contributor Assessment Model')]):
    y=196+j*12.5
    if j%2==0:p.rect(20,y,170,12.5,'subtle')
    t(p,23,y+7.6,domestic,10.0,'jade',True)
    t(p,68,y+7.6,cod,10.7,'ink',True)
    t(p,99,y+5.4,ttl,10.1,'ink',True)
    t(p,99,y+10.3,english,8.6,'muted',limit=87)
ftitle(p,20,244,'开放原子推动开源事实标准转化','red')
para(p,20,254.2,170,'第三届开源技术学术论坛于 11 月 20 日在郑州举行。开放原子开源基金会与电子标准院在会上共同宣布成立“开源标准工作组”。双方提出“标准带开源、开源验标准”，将从活跃项目中提炼经多方采用的技术做法，推动形成业界共同认可的标准，再由社区在实际应用中检验其适用性。',10.65,5.65)
note(p,'研制信息据全国标准信息公共服务平台、电子行业标准计划、开放原子国际开源基金会及 IEEE SA 项目登记。')

# Framework and standards
p=head('一套共同的观察语言','从标准到行动','评价方法  /  目标、指标与指数','一套共同的观察语言','《2026 全球开源发展报告》（GOSD）与本报告都用开源发展目标（OSDGs）定方向，用开源发展指标（OSDI）衡量进展。本报告进一步用开源发展指数（OSIDX）试算项目相对基期的变化。')
ftitle(p,20,82,'四项发展目标，十个观察维度','red')
t(p,20,92,'OSDGs　发展方向',9,'muted',True);t(p,75,92,'OSDI　衡量进展的维度',9,'muted',True)
goals=[
 ('X1','人才规模与多样性',[('D01','规模与密度'),('D02','生态多样性')]),
 ('X2','技术产出与开放供给',[('D03','代码产出'),('D04','模型开放供给'),('D05','数据开放供给')]),
 ('X3','全球连接与网络效应',[('D06','代码影响力'),('D07','模型影响力'),('D08','数据集影响力')]),
 ('X4','开源善治与公共价值',[('D09','治理成熟度'),('D10','公共福祉')])]
for i,(cod,ttl,dim) in enumerate(goals):
    y=97+13*i
    if i%2==0:p.rect(20,y,170,12,'subtle')
    t(p,22,y+7.8,cod,8.6,'jade',True);t(p,30.5,y+7.8,ttl,10.2,'jade',True)
    for j,(k,v) in enumerate(dim):
        x=75+j*38;t(p,x,y+7.8,k,8,'muted');t(p,x+7.3,y+7.8,v,9.35,'ink',True)
para(p,20,155.4,170,'7 月 9 日，中国科协联合国咨商开源创新专委会在日内瓦“人工智能向善”全球峰会边会上发布 GOSD 预览版。两份报告追踪哪些团队在复用和维护开放成果，呼应了联合国《全球数字契约》关于各方共同开发和维护数字公共产品的共识。',10.65,5.75)
para(p,20,173.7,170,'本报告将 29 项候选指标与 18 项观察量对应，跟踪人才留存、开放供给、跨国复用和公共服务成本。各国团队可按同一套指标定义和计算方法独立复算。',10.65,5.75)
t(p,20,187.5,'OpenRank 衡量开发者与项目在协作网络中的位置，ModelRank 衡量模型在版本复用网络中的位置。',9.5,'jade',limit=170)
ftitle(p,20,199,'用开源鸿蒙文档仓试算代码影响力分项指数','red')
t(p,20,207.5,'D06 代码影响力 · AtomGit 上的 openharmony/docs · 两年均取 9—11 月完整月值',9.7,'muted')
p.rect(20,213.5,170,23.5,'subtle')
for x,label,value in [(25,'2025 年同期月均分',evidence['sep_nov_means'][0]),
                      (80,'2026 年同期月均分',evidence['sep_nov_means'][1]),
                      (135,'OSIDX 分项试算',evidence['sep_nov_index'])]:
    t(p,x,221,label,9,'muted',True);t(p,x,232.4,value,22,'red' if label=='OSIDX 分项试算' else 'jade',True,'word')
para(p,20,247,170,'以上年同期为 100，本期月均 OpenRank 除以上年同期月均分，再乘以 100，得到 136.6。它表示这个文档仓在这三个月的协作影响力较上年同期高约 36.6%。',11,6.3)
para(p,20,264,170,'基金会可用这项指标跟踪开源鸿蒙文档仓的协作变化。决定是否增配维护人员，还需核对发布权限，以及接手团队独立修复问题的记录。',9.55,5.7,'muted','sans')

p=head('行动主张','从标准到行动','政策建议  /  评价与投入','把评价用在下一轮投入上','国务院《关于深入实施“人工智能+”行动的意见》提出健全人工智能开源贡献评价和激励机制。落实到一个项目，资助方既要了解谁在维护，也要查验投入之后谁能接手。')
p.rect(20,76,170,58,'subtle')
t(p,24,85,'以关键项目的维护资助为例',13.5,'jade',True,'serif')
t(p,186,84.8,'试点建议',8.8,'muted',False,'sans','right')
p.line(24,89.7,186,89.7,'rule',.5)
pipeline=[('确定目标','关键版本有人接手'),('记录现状','核查谁有发布权限'),
          ('安排投入','支持另一团队参与测试'),('复核结果','接手团队能独立发版')]
for i,(heading,detail_text) in enumerate(pipeline):
    x=24+i*41.3
    p.dot(x+2.2,99.8,2.1,'red')
    t(p,x+2.2,100.7,str(i+1),6.9,'white',True,'sans','center')
    t(p,x+6.7,101.4,heading,10.6,'red',True)
    t(p,x,110.6,detail_text,9.15,'muted',limit=37)
    if i<3:arrow(p,x+26.5,99.7,x+37,99.7,'jade',.7)
p.line(169,114.9,169,119.5,'jade',.7)
p.line(169,119.5,28,119.5,'jade',.7)
arrow(p,28,119.5,28,115,'jade',.7)
t(p,105,128,'半年后根据独立发布记录，决定续资、调整支持方式或结束试点。',9.6,'ink',True,'sans','center')
ftitle(p,20,148,'各方怎样使用同一套评价方法')
p.rect(20,154,170,10.4,'jade')
for x,h in [(22.8,'参与者'),(57,'建议先做什么'),(132,'何时、用什么核验')]:
    t(p,x,160.8,h,9.3,'white',True)
actions=[
 ('主管部门与平台','X2、X3 · 供给与协作','比较 GitHub、AtomGit 等平台上主要托管的项目、已合入变更及协作影响。','按年公开样本与统计范围，单列镜像仓库，供各方复算。'),
 ('地方与高校','X1 · 人才','为首次贡献者配备导师，把原项目采纳的改动纳入人才培养评价。','90 天后核查同一批人是否再次贡献，以及哪些改动被采纳。'),
 ('企业与基金会','X4 · 项目治理','优先支持维护人手单一、使用面广的基础项目，安排第二支团队演练交接。','半年后核查独立修复、发布权限和实际发版记录。'),
 ('行业与国际伙伴','X4 · 公共价值','采购方约定兼容与成本要求，境外伙伴用同一公开样例验证本地适配。','验收时比较设备换用结果、单位成本，记录改进是否回到社区。')]
for i,(actor,goal,action,review) in enumerate(actions):
    yy=164.5+i*22.4
    if i%2==0:p.rect(20,yy,170,22.4,'subtle')
    t(p,22.8,yy+7.5,actor,10.1,'jade',True,limit=31.4)
    t(p,22.8,yy+15,goal,8.4,'muted',limit=32)
    para(p,57,yy+6.8,70.5,action,9.6,5.05)
    para(p,132,yy+6.8,55.3,review,9.5,5.05)
    rule(p,yy+22.4,lw=.34)
para(p,20,263,170,'以上为编写组提出的试点建议。各方可公开指标定义、计算样表和复核结果，为第六章的政策建议提供可检验的依据。',9.55,5.2,'muted','sans')


p=running_header('如何读懂一页综合图','阅读指南','guideRed')
t(p,20,33.5,'读图示例  /  全球开源活跃地图',8.6,'jade',True)
t(p,19.7,48,'如何读懂一页综合图',24.5,'ink',True,'serif',limit=171)
para(p,20,59.5,170,'同一页地图为什么会列出三个不同的中国读数？以全球开源活跃地图为例，沿着图内编号，先认清统计对象，再看时间和平台范围，就能找到各自的答案。',10.9,6.3,'muted','sans')
# The approved example stays intact. The redrawn explanations are at normal reading size.
p.rect(20,74,103.8,147.5,'subtle')
img(p,'reading-original',21.5,75.35,100.8,142.56)
right=130.4
for j,(ttl,txt) in enumerate([
 ('先读标题和对象','计数单位是活跃开发者账号。一个账号一年内参与多个项目，人数按窗口内的账号统计。'),
 ('联读图中四个区域','① 地图看位置，② 条形读前二十名，③ 折线看累计与当期活跃，④ 地区表说明平台补充。'),
 ('把时间与分母读在一起','原图的年度为 2025 年 7 月至 2026 年 6 月。国家表、地区表、跨平台扩展估计各有覆盖。'),
 ('回到图下的同号解释','把每个读数放回对应问题。看中国参与规模，要同时说清平台范围和账号去重办法。')]):
    y=82+j*35.5
    t(p,right,y,f'{j+1:02d}',9.4,'guideRed',True,'word')
    t(p,right+6.5,y,ttl,10.7,'jade',True,limit=54)
    para(p,right,y+8.1,59.5,txt,9.75,5.45,'ink','sans')
ftitle(p,20,234,'为什么同一页上会有三个中国读数？')
p.line(74.2,242,74.2,260,'rule',.6);p.line(133.2,242,133.2,260,'rule',.6)
for x,fig,expl in [(20,'250.48 万','GitHub 国家表的活跃账号估计'),(79,'约 370 万','加入国内平台去重补充后的估计'),(138,'454.5 万','地区比较表的中国活跃规模')]:
    t(p,x,249,fig,16.5,'guideRed',True,'serif')
    t(p,x,257.7,expl,8.6,'muted',limit=52)
note(p,'《2026 中国开源发展报告》读图示例。读正文中的其他图表时，也先认清对象和范围，再比较规模与变化。')

assert len(pages)==16
page_index={p.title:i for i,p in enumerate(pages)}
assert len(page_index)==len(pages)
for toc,x,y,xx,label,start,end in contents_entries:
    first=page_index[start]
    display=roman[first] if end is None else roman[first]+'–'+roman[page_index[end]]
    t(toc,x,y,label,10,'ink',limit=xx-x-14)
    t(toc,xx,y,display,10.2,'jade',False,'word','right')
    rect=fitz.Rect(x,y-4.6,xx,y+1.9)*fitz.Matrix(72/25.4,72/25.4)
    links.append((pages.index(toc),rect,first))
for i in range(2,5):
    t(pages[i],190,286.5,roman[i],11,'jade',True,'word','right')
for p in pages[5:]:footer(p)
WORK.mkdir(parents=True,exist_ok=True)
pre = preamble()
out=[pre,r'\begin{document}']
for i,p in enumerate(pages):
    if i:out.append(r'\clearpage')
    commands=p.tex().splitlines()
    for index,op in enumerate(p.ops):
        if op[0]!='text':
            continue
        label=op[2]
        if i==0 and label=='2026':
            commands[index+1]=commands[index+1].replace(r'\cosdwordface',r'\cosddisplayface')
        if i==0 and (label=='2026' or op[1][1] in (125.1,137.2)):
            tracked={'2026':'2.2','中国开源发展报告':'2.5',
                     'China Open Source Development Report 2026':'2'}[label]
            commands[index+1]=commands[index+1].replace('}'+label+'};','}'+r'\addfontfeatures{LetterSpace='+tracked+'}'+label+'};')
    s='\n'.join(commands)+'\n'
    if i == 0:
        cover_tint = (
            r'\shade[top color=cosdsilk,middle color=cosdpaper!65!white,bottom color=cosdpaleJade] '
            r'(current page.south west) rectangle (current page.north east);'
        )
        s=s.replace(r'\cosdpagebegin',r'\cosdpagebegin'+'\n'+cover_tint)
    if i == 1:
        paragraphs = (r'\par'+'\n').join(r'\noindent\hspace*{2em}'+form(body)
                                          for body in foreword['paragraphs'])
        prose = (
            r'\node[inner sep=0pt,outer sep=0pt,anchor=north west] at \cosdpos{26.5}{69.5}{'
            r'\parbox[t]{157mm}{\rmfamily\mdseries\fontsize{12.5bp}{23bp}\selectfont'
            r'\color{cosdink}\setlength{\parskip}{5.6mm}\setlength{\parindent}{0pt}'
            r'\emergencystretch=1em\relax '
            +paragraphs+r'\par}};'
        )
        s=s.replace(r'\cosdpageend',prose+'\n'+r'\cosdpageend')
    pictures=[]
    for name,x,y,w,h in overlays.get(id(p),[]):
        pictures.append(r'\node[inner sep=0pt,outer sep=0pt,anchor=north west] at \cosdpos{'+f(x)+'}{'+f(y)+r'}{\includegraphics[width='+f(w)+'mm,height='+f(h)+'mm,keepaspectratio]{'+name+'.pdf}};')
    # Put each image after its background but it never overlays live text.
    out.append(s.replace(r'\cosdpageend','\n'.join(pictures+[r'\cosdpageend'])))
out.append(r'\end{document}')
(WORK/'front.tex').write_text('\n'.join(out)+'\n')
(WORK/'pages.json').write_text(json.dumps([p.title for p in pages],ensure_ascii=False))
(WORK/'links.json').write_text(json.dumps([(a,list(b),c) for a,b,c in links]))
(WORK/'source-links.json').write_text(json.dumps(source_links,ensure_ascii=False))
# Log text runs and their dimensions for an independent layout check.
(WORK/'text-layout.json').write_text(json.dumps([[(o[1],o[2],o[3],o[6],o[7]) for o in p.ops if o[0]=='text'] for p in pages],ensure_ascii=False))

write_reading(pages, WORK / "reading.json")
