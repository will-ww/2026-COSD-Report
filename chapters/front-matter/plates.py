"""封面、三种分布、标准与综合图。独立保留五页原有的毫米制版式。"""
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
    t(p,190,286.5,roman[i],11.2,'jade',True,'serif','right')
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
t(p,105,151.6239,'（精要版・评审稿）',13.9,'reviewRed',True,'serif','center')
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
p=running_header('如何读懂一页综合图','阅读指南','guideRed')
t(p,20,33.5,'读图示例  /  中国开源活跃地图',8.6,'jade',True)
t(p,19.7,48,'如何读懂一页综合图',24.5,'ink',True,'serif',limit=171)
para(p,20,59.5,170,'一名开发者可以在 GitHub 提交代码，也可以在 AtomGit 参与评审。估计中国有多少开发者参与开源时，怎样把国内平台的参与计入，又避免重复？第 14 页图 2-3 给出了计算过程。',10.9,6.3,'muted','sans')
# The approved example stays intact. The redrawn explanations are at normal reading size.
p.rect(20,74,103.8,147.5,'subtle')
p.rect(21.5,75.35,100.8,142.56,'white')
img(p,'reading-original',21.5,75.35,100.8,142.56)
right=130.4
for j,(ttl,txt) in enumerate([
 ('先看时间和计数单位','图中统计 2026 自然年内有协作活动的账号。同一平台上，一个账号参与多个项目仍只计一次。'),
 ('分清基准和净补充','267.1 万是以 GitHub 为主的地区基准。120 万是国内平台净补充的估算，假定已扣除与基准重合的账号。'),
 ('核对合计与占比','把基准与净补充相加，约为 387.1 万。以这个合计为分母，国内平台净补充约占 31.0%。'),
 ('放回五年趋势中读','净补充占比从 2022 年的 30.0% 降至 2025 年的 29.1%，2026 年回升至 31.0%。逐年读数能看出中途的起伏。')]):
    y=82+j*35.5
    t(p,right,y,f'{j+1:02d}',9.4,'guideRed',True,'word')
    t(p,right+6.5,y,ttl,10.7,'jade',True,limit=54)
    para(p,right,y+8.1,59.5,txt,9.75,5.45,'ink','sans')
ftitle(p,20,234,'为什么要把三个中国读数放在一起？')
p.line(74.2,242,74.2,260,'rule',.6);p.line(133.2,242,133.2,260,'rule',.6)
for x,fig,expl in [(20,'267.1 万','以 GitHub 为主的地区基准'),(79,'120 万','国内平台去重后的净补充估算'),(138,'387.1 万','跨平台全年活跃账号合计估算')]:
    t(p,x,249,fig,16.5,'guideRed',True,'serif')
    t(p,x,257.7,expl,8.6,'muted',limit=52)
t(p,20,273.93,'图源为《2026 中国开源发展报告》全书第 14 页图 2-3。左图为原页缩印，跨平台全年活跃账号数为估算值。',8.12,'muted',limit=169)
assert len(pages)==5
roman=['','vii','xii','xiii','xvi']
for p in pages[1:]: footer(p)
WORK.mkdir(parents=True,exist_ok=True)
pre = preamble()+r'\definecolor{cosdreviewRed}{HTML}{A53229}'+'\n'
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
    pictures=[]
    for name,x,y,w,h in overlays.get(id(p),[]):
        pictures.append(r'\node[inner sep=0pt,outer sep=0pt,anchor=north west] at \cosdpos{'+f(x)+'}{'+f(y)+r'}{\includegraphics[width='+f(w)+'mm,height='+f(h)+'mm,keepaspectratio]{'+name+'.pdf}};')
    # Put each image after its background but it never overlays live text.
    out.append(s.replace(r'\cosdpageend','\n'.join(pictures+[r'\cosdpageend'])))
out.append(r'\end{document}')
(WORK/'front.tex').write_text('\n'.join(out)+'\n')

write_reading(pages,WORK/'reading.json')
