"""COSD 精要版・评审稿 v0.9.4。卷首与全书导航联动。"""
from book import *
from opening import contents,preface
from compile import compilepdf
import sys
TREND=json.loads((HERE/'annual-source.json').read_text())
OBS=json.loads((HERE/'observations.json').read_text())
CN=OBS['china_findings']
REF={r['key']:r['url'] for r in OBS['references'] if 'key' in r}
ANNUAL=REF['five_cities']
UN='https://www.un.org/pact-for-the-future/en/annex-i-global-digital-compact'
SUSTAIN='https://sdgs.un.org/2030agenda'
OUR=BASE+'chapters/front-matter/data/observations.json'
WINDOW='全球开源的八大变化'
CHINA='中国开源的八个切面'
def textblock(p,x,y,w,s,sz,step,color='ink',family='Serif',maxlines=4):
    lines=breaks(s,sz,w,family); count=len(lines)
    if count>maxlines:print('OVERSET',p.n,y,count,maxlines,lines)
    elif count>1 and width(lines[-1],sz,family)<.24*w:print('SHORT',p.n,y,count,lines[-1])
    return p.para(x,y,w,s,sz,step,color,family)
def labelbar(p,y,s,end='',x=52):
    p.text(x,y,s,14.2,'jade',True,'Serif')
    if end:right(p,542,y,end,8.2,'muted')
def executive():
    p=Page('f6');p.title='执行摘要'
    head(p,'执行摘要');foot(p)
    p.text(52,95,'执行摘要',26.3,'ink',True,'Serif')
    right(p,542,94,'中国开源的年度观察',10.1,'jade',True)
    p.text(52,139,'开放之后，谁能接着开发，谁能长期受益？',18.1,'deep',True,'Serif')
    textblock(p,52,168,489,'“十五五”规划纲要提出推进开源体系建设。中国团队开放的操作系统和模型，已经成为其他团队继续开发的起点。南方电网用上了基于开源鸿蒙开发的行业系统。海外的 Open R1 团队借助深度求索模型生成训练材料，继续训练千问数学模型。',11.15,18.25,maxlines=3)
    p.link((51,184,542,209),OR1)
    p.link((52,153,306,176),'https://paper.people.com.cn/rmrb/pad/content/202603/14/content_30145235.html')
    textblock(p,52,235,489,'本报告以联合国可持续发展目标和《全球数字契约》凝聚的国际共识为基础，考察开放协作怎样惠及更多人。报告用开源发展目标（OSDGs）明确方向，用开源发展指标（OSDI）衡量人才、技术供给、全球连接和治理方面的进展。',11.15,18.25,maxlines=3)
    p.link((155,220,297,240),SUSTAIN);p.link((298,220,423,240),UN)
    p.link((53,244,540,279),4)
    p.rule(52,295,542,295);p.rule(52,295,84,295,'bright',1.85)
    labelbar(p,326,'从中国实践出发的四个观察视角','第二至第五章')
    # Every row is an entry to a chapter. Records and denominators are printed together.
    rows=[
      ('COSO','中国开源生态地图','开发者在哪里，贡献又留在哪里？','按全年测算，京沪粤占全国活跃账号的 52.6%，占开发者贡献分的 53.2%。',10),
      ('COSR','中国开源影响力榜','哪些人和组织在持续贡献？','开源之夏三届可追踪的 449 个作者账号中，185 个在 2026 年前 11 个月仍有改动获合入。',27),
      ('COSL','中国开源技术与产业全景','哪些项目支撑了行业应用？','南网数字披露，电鸿系列产品在南方电网累计应用 14 万余套。后续维护还要追到具体版本。',50),
      ('COSA','中国大模型开源与全球协作','谁在中国模型上继续开发？','9 月 13 日的记录中，能识别双方发布地的 10,943 对跨国直接派生关系，有 5,888 对始于中国基座。',68)]
    for i,(code,title,ask,body,n) in enumerate(rows):
        y=343+i*54.75
        p.rule(52,y,542,y,'line',.52)
        p.text(52,y+20,code,11.75,'bright',True,'Word')
        p.text(101,y+20,title,10.95,'ink',True,fit=185)
        right(p,541,y+20,ask,10.1,'jade',True,'Serif')
        p.text(52,y+40,body,10.0,'muted',False,'Serif',fit=489)
        p.link((51,y+1,543,y+54),n)
    p.rule(52,562,542,562)
    labelbar(p,594,'下一笔投入，怎样看成效？','第六章与附录 B')
    p.link((52,575,330,601),9)
    p.link((51,604,540,669),'f15')
    textblock(p,52,622,489,'公共数据怎样供给、通用软件能否共建、政务大模型怎样复用，各有政策依据。判断投入成效，还要查谁能接手维护、其他单位能否独立使用、同等质量下的成本是否下降。第六章归纳十二项关键洞察，提出十大前瞻预测和十大政策建议，并列出复核期限、建议牵头方和验收依据。',11.05,18.2,maxlines=3)
    textblock(p,52,694,489,'为便于逐年复核，报告提出试算开源发展指数（OSIDX），并将 29 项候选指标与 18 项国内观察量逐项对照。附录列出数据来源、计算方法和样表，供项目团队和使用单位复算。',11.05,18.2,maxlines=3)
    p.link((51,676,542,738),7)
    p.rule(52,748,542,748,'rule',.6)
    p.text(52,766,'统计说明',8.65,'jade',True)
    p.text(103,766,'国内年度数据按 2026 年自然年编制，常规观测截至 11 月，全年测算单列。',8.65,'muted')
    p.text(103,781,'全球地区比较主期为 2025 年 7 月至 2026 年 6 月。平台年报、月榜和期后快照另标日期。',8.65,'muted')
    p.link((51,751,540,787),'f8')

def observation_head(n,title,subtitle,seq,summary):
    p=Page('f'+str(n));p.title=title+' '+seq+'｜'+subtitle
    head(p,'年度观察　／　'+('全球开源' if title==WINDOW else '中国开源'));foot(p)
    p.text(52,111,title,26.6,'ink',True,'Serif')
    p.text(52,148,subtitle,14.6,'jade',True,'Serif')
    right(p,542,147,seq,10.8,'jade',True,'Word')
    textblock(p,52,173,489,summary,10.75,16.6,'ink','Sans',2)
    return p
def row(p,j,title,copy,graph,dest):
    y=210+134*((j-1)%4)
    p.rule(52,y,542,y)
    p.text(52,y+25,('%02d'%j),11.45,'bright',True,'Word')
    p.text(81,y+25,title,13.1,'red',True,'Serif',fit=451)
    p.link((52,y+4,540,y+32),dest)
    textblock(p,52,y+51,259.5,copy,10.45,16.05,'ink','Serif',5)
    p.text(335,y+49,graph,8.25,'jade',True,fit=207)
    return y
def bars(p,x,y,w,names,values,labels,high,lc=54,rc=38,step=17,colors=None,height=6,fs=8.6):
    if not colors:colors=['jade']*len(labels)
    for i,(name,v,lab,c) in enumerate(zip(names,values,labels,colors)):
        yy=y+i*step
        p.text(x,yy,name,fs,'red' if c=='bright' else 'ink',c=='bright',fit=lc-3)
        p.box(x+lc,yy-height+.2,w-lc-rc,height,'ash')
        p.box(x+lc,yy-height+.2,(w-lc-rc)*v/high,height,c)
        right(p,x+w,yy,lab,fs,'red' if c=='bright' else 'ink',True)
def compare(p,x,y,left,righttext,items,w=207):
    mx=x+79;rx=x+w
    p.text(x,y,'地区',8.2,'muted',True)
    right(p,mx+44,y,left,8.2,'muted',True)
    right(p,rx,y,righttext,8.2,'muted',True)
    for j,(a,b,c,col) in enumerate(items):
        yy=y+19+19*j
        p.rule(x,yy-13,x+w,yy-13,'line',.46)
        p.text(x,yy,a,8.95,'ink',True)
        right(p,mx+44,yy,b,9.2,'ink',False)
        right(p,rx,yy,c,9.55,col,True)
def pairs(p,x,y,w,h,la,lb,labels,numbers,cols=('red','jade')):
    a=x+w*.395;b=x+w*.605
    p.text(x,y,la,8.5,'jade',True);right(p,x+w,y,lb,8.5,'jade',True)
    for i,(name,(q,r),col) in enumerate(zip(labels,numbers,cols)):
        yy=y+20+i*h;zz=y+20+(1-i)*h
        p.text(x,yy,f'{name}  {q:,.2f}',8.59,col,True,fit=a-x-5.2)
        right(p,x+w,zz,f'{r:,.2f}  {name}',8.59,col,True,fit=x+w-b-4.5)
        p.rule(a,yy-3,b,zz-3,col,.85)
        p.circle(a,yy-3,2.03,col);p.circle(b,zz-3,2.03,col)
def global_pages():
    p=observation_head(8,WINDOW,'开发活动加快，模型与数据供给增加','01—04','一次代码修改从提交到合入，可能经历多轮自动检查和人工评审。平台上的工作量增长了多少？把目光转向参与者，又有哪些地区的贡献增长更快？')
    y=row(p,1,'自动化作业的增幅超过代码提交','GitHub 上，自动化作业由 140 亿次增至 454 亿次。同期，获合并的修改请求由 5.38 亿次增至 13 亿次。一次改动可以触发多项自动检查，两类次数要分开看。','GitHub 活动量　2026 年度为上年度的几倍？',ANNUAL)
    vals=[v['ratio'] for v in TREND['1']['rows']]
    bars(p,335,y+69,207,['代码推送','代码提交','自动化作业','获合并请求'],vals,[f'{v:.2f} 倍' for v in vals],3.5,51,42,15.5,['jade','jade','bright','jade'])
    y=row(p,2,'公开数据集的增速快于模型','2026 年 1 月至 8 月，Hugging Face 公开数据集从 71.1 万个增至 100 万个，模型从 243 万个增至 296 万个。代码也在增长，GitHub 第二季度公开仓库约 4.54 亿个，同比增加 22.3%。','Hugging Face　2026 年 1—8 月增幅',ANNUAL)
    bars(p,335,y+77,207,['公开模型','公开数据集'],[21.8,40.6],['+21.8%','+40.6%'],45,51,42,23,['jade','bright'],7)
    y=row(p,3,'更多开发者从全球南方加入协作','巴西、印度尼西亚、越南、埃及、菲律宾和南非的活跃账号合计从约 233 万增至 300 万。同期，中国和印度的活跃账号均增长逾两成。','地区比较序列　活跃账号同比增幅',ANNUAL)
    vals=[v['growth'] for v in TREND['3']['rows']]
    bars(p,335,y+72,207,['中国','印度','南方六国'],vals,[f'+{v:.1f}%' for v in vals],45,51,42,19.25,['jade','jade','bright'],6.2)
    y=row(p,4,'截至 6 月的跨年样本中，中国开发者贡献分超过美国','按开发者所在地统计，中国的贡献分同比增长 47.2%，美国增长 8.9%。第二章按自然年测算，采用另一组地区数据。比较各地名次时，应在同一组数据内对照。','地区比较序列　万 OpenRank 分',15)
    compare(p,335,y+69,'截至 2025.06','截至 2026.06',[('中国','300.8','442.9','red'),('美国','389.4','424.0','jade')])
    p.rule(52,746,542,746)
    p.text(52,763,'01　GitHub Octoverse 年度截至 9 月 30 日，含公开与私有仓库。　02　GitHub Innovation Graph、Hugging Face 夏季报告。',8.08,'muted',fit=490)
    p.text(52,780,'03—04　全球地区比较表取 2025 年 7 月至 2026 年 6 月，与前一年度同期比较。中国自然年数据见第 12、15 页。',8.08,'muted',fit=490)
    p.link((51,750,542,766),ANNUAL);p.link((51,767,431,786),ANNUAL);p.link((435,767,542,786),15)
    p=observation_head(9,WINDOW,'从模型到工具，哪些项目能持续吸引协作？','05—08','同一张榜上，有的版本连续数月居前，也有新项目很快进入前列。沿着月度记录，可以辨认一次换位发生在什么时候，又维持了多久。')
    y=row(p,5,'全球模型百强一个月换了四分之一','7 月和 8 月的全球模型影响力百强有 75 个相同版本。8 月新入榜的 25 个版本中，千问 Qwen3.8-27B 位列第一。Qwen2.5-7B 则连续八个月位居前七。','全球 ModelRank 百强　2026 年 7 月至 8 月',75)
    for i in range(100):
        p.box(335+(i%20)*10.45,y+62+(i//20)*6.4,8.2,4.5,'jade' if i<75 else 'bright')
    p.box(335,y+105,7,7,'jade');p.text(347,y+112,'两月均在榜 75',8.8,'jade',True)
    p.box(450,y+105,7,7,'bright');p.text(462,y+112,'当月新入榜 25',8.8,'red',True)
    y=row(p,6,'华为在全球企业月榜上超过微软','3 月，华为发起的项目合计得分超过微软，随后一直保持月榜第一到 11 月。把每个月的协作影响分累加，华为直到 5 月才取得年内累计领先。','企业发起项目　2026 年月度 OpenRank 分',33)
    pairs(p,335,y+68,207,23,'2 月','3 月',['微软','华为'],[(12778.61,11759.49),(10842.75,12344.42)],('jade','red'))
    y=row(p,7,'开放原子在 2025 年 6 月升至基金会月榜第二','开放原子关联项目的月度得分从 8,872 分增至 9,314 分，超过 Apache。按 2026 年全年测算，开放原子位居第二，仅次于 Linux 基金会合组。','全球基金会项目组合　2026 年测算分',35)
    bars(p,335,y+72,207,['Linux 合组','开放原子','Apache'],[153569,94973,64853],['153,569','94,973','64,853'],160000,52,41,19.6,['jade','bright','jade'],6.5)
    y=row(p,8,'智能体工具的前三名在一年间全部更替','比较 2025 年 7 月和 2026 年 6 月的智能体工具协作影响榜，前三名没有一个相同项目。9 月的名录中，工具已分为编码助手、工作流编排等 12 类。86 个项目中，48 个仓库建于 2025 年以来。','智能体工具名录　2026 年 9 月 27 日',ANNUAL)
    p.text(335,y+81,'48',18.7,'red',True,'Serif');p.text(362,y+81,'/ 86 个',10.2,'ink',True)
    right(p,542,y+79,'2025 年以来新建',8.9,'jade',True)
    p.box(335,y+94,207,8,'ash');p.box(335,y+94,207*48/86,8,'bright')
    p.rule(52,746,542,746)
    p.text(52,763,'05　模型按版本计，榜单衡量后续复用。　06—07　企业按发起项目汇总，基金会按关联项目汇总，分值均为 OpenRank。',8.15,'muted',fit=490)
    for x,s,d in [(52,'模型月榜   第 75 页',75),(166,'企业月榜   第 33 页',33),(275,'基金会榜   第 35—36 页',35),(422,'智能体工具名录与数据',ANNUAL)]:
        w=p.text(x,780,s,8.15,'jade',True);p.link((x-1,768,x+w+1,785),d)

def chart(p,j,title,legend,dest):
    i=(j-1)%4;x=52+(i%2)*251;y=211+((i//2)*155)
    fill='pale' if i in [0,3] else 'paper'
    p.box(x,y,239,144,fill)
    p.circle(x+17,y+19,7.35,'jade');center(p,x+17,y+21.95,str(j),8.85,'white',True,'Word')
    p.text(x+32,y+23,title,10.75,'ink',True,fit=198)
    p.text(x+10,y+44,legend,8.15,'muted',False,fit=219)
    p.rule(x+10,y+52,x+229,y+52,'rule',.52)
    p.link((x,y,x+239,y+143),dest)
    return x+10,y
def logic(p,offset,title,paras):
    p.rule(52,549,542,549)
    p.text(52,576,title,14.1,'jade',True,'Serif')
    for i,(hdr,txt,dst) in enumerate(paras):
        x=52+(i%2)*251;y=606+(i//2)*92
        num(p,offset+i+1,x+7.5,y)
        p.text(x+23,y,hdr,10.9,'jade',True,fit=211)
        textblock(p,x,y+20,237,txt,10.05,15.0,'ink','Serif',4)
        p.link((x-1,y-14,x+238,y+69),dst)
def sources(p,items):
    x=52
    for txt,dest in items:
        wd=p.text(x,536,txt,8.21,'jade')
        p.link((x-1,523,x+wd+1,541),dest)
        x+=wd+12
    assert x<559,(p.n,x)
def china_pages():
    p=observation_head(10,CHINA,'从一座城市到一个项目，协作在哪里汇聚？','01—04','假设一位开发者在上海工作，参与了杭州一家机构的模型训练。统计人才时，账号记在上海。统计模型下载时，下载量随发布机构归入杭州。两座城市各自记录了这项协作的一面。')
    x,y=chart(p,1,'北京看规模，上海看增量，杭州看增速','固定十城高影响力账号　・　2026 自然年测算',24)
    for i,(city,v,s) in enumerate([('北京','1,006 个','年末规模'),('上海','+118 个','一年净增'),('杭州','+16.0%','一年增幅')]):
        u=x+i*74.6
        if i:p.rule(u-6,y+65,u-6,y+129,'line',.55)
        p.text(u,y+83,v,13.25,'red' if i==0 else 'jade',True,'Serif',fit=66)
        p.text(u,y+105,city,9.9,'ink',True)
        p.text(u,y+125,s,8.55,'muted')
    x,y=chart(p,2,'两个杭州账号占样本模型下载量过半','Hugging Face　・　中国 147 个机构账号　・　10 月 17 日',71)
    percent=sum(CN['city_models']['hangzhou_accounts'].values())/CN['city_models']['model_downloads_cn']*100
    p.text(x,y+84,f'{percent:.2f}%',16.8,'red',True,'Serif')
    right(p,x+219,y+82,'千问与深度求索合计',9.1,'ink',True)
    p.box(x,y+96,219,8.2,'ash');p.box(x,y+96,219*percent/100,8.2,'bright')
    p.text(x,y+127,'两账号共 42.25 亿次，全部样本共 78.32 亿次',8.82,'ink',fit=219)
    x,y=chart(p,3,'开放原子与 Apache 的月榜次序互换','关联项目月度 OpenRank 分　・　2026 年 1 月和 2 月',36)
    pairs(p,x,y+71,219,27,'1 月','2 月',['Apache','开放原子'],[(7013.21,6529.49),(6651.32,6791.89)],('jade','red'))
    x,y=chart(p,4,'开源鸿蒙居全球项目月榜首位','全球项目 OpenRank 分　・　2026 年 11 月前三名',54)
    top3=CN['project_board']['top3']
    bars(p,x,y+78,219,[t['name'] for t in top3],[t['openrank'] for t in top3],[f"{t['openrank']:,.2f}" for t in top3],6200,73,49,22,['bright','jade','jade'],6.85,8.86)
    sources(p,[('① 十城表  第 24 页',24),('② 机构下载明细',REF['supply']),('③ 基金会  1 月榜',REF['jan']),('2 月榜',REF['feb']),('④ 全球项目  11 月榜',REF['projects']),('行业应用  第 54 页',54)])
    logic(p,0,'从城市人才分布，读到项目的行业应用',[
      ('同一组十城，三个不同的首位','以个人协作影响力前 5% 的账号为样本，北京的规模最大。上海从 854 个增至 972 个，净增最多。杭州从 450 个增至 522 个，增速最快。',24),
      ('模型的发布地和使用地各有含义','千问和深度求索按发布机构归入杭州。两个账号的模型下载量超过其余 145 个账号的合计值。下载可以来自全球，同一用户也可能多次下载。',71),
      ('单月领先早于累计领先','1 月，开放原子比 Apache 低约 362 分，2 月高约 262 分。合计两个月，开放原子仍低约 99 分。直到 3 月，年内累计分值才超过 Apache。',36),
      ('项目榜之外，还有设备的使用记录','11 月，开源鸿蒙有 2,724 个参与账号。在电网现场，厂商把系统适配到台区终端。社区协作可以查代码记录，设备使用情况则要查行业披露。',54)])
    p=observation_head(11,CHINA,'从算力软件到模型，下一支团队能接手什么？','05—08','让模型在新设备上运行，需要可调用的算子和工具。想用自己的数据继续训练，还要查看发布许可与训练材料。沿着模型的版本记录，可以找到已经动手改编的团队。')
    x,y=chart(p,5,'新仓三十强中，九个仓库属于 CANN','中国新势力仓库榜　・　仅合计入围仓　・　全年测算',43)
    bars(p,x,y+77,219,['CANN  9 仓','开源九问  2 仓','开源鸿蒙  3 仓'],[7031.4,3084.1,1974.0],['7,031.4','3,084.1','1,974.0'],7200,69,43,18,['bright','jade','jade'],6.4,8.45)
    p.text(x,y+133,'按入围仓合计的 OpenRank 分排序，列前三项',8.05,'muted')
    x,y=chart(p,6,'蚂蚁开放了哪些模型和配套工具？','InclusionAI　・　按公开项目的主要用途举例',REF['ant'])
    for n,(l,t) in enumerate(CN['ant']['layers']):
        u=x+111*(n%2);v=y+76+(n//2)*22
        p.text(u,v,l,8.8,'muted');p.text(u+33,v,t,9.45,'jade',True)
    p.rule(x,y+109,x+219,y+109)
    p.text(x,y+129,'31 个数据集',10.25,'red',True)
    right(p,x+219,y+129,'累计下载 128.2 万次',9.45,'ink',True)
    x,y=chart(p,7,'许可和训练材料同时达标的有 56 个','OpenGauge　・　415 个中国受评版本　・　11 月 11 日',80)
    bars(p,x,y+78,219,['许可达标','许可和材料均达标'],[354,56],['354','56'],415,79,26,22,['jade','bright'],7.3,8.58)
    p.text(x,y+127,'许可取 O2—O4 级，材料取 L3—L5 级',8.65,'muted')
    x,y=chart(p,8,'可定位的跨国样本中，中国基座占过半','两端发布地可识别的跨国直接派生关系　・　9 月 13 日',77)
    p.text(x,y+82,'5,888',16.7,'red',True,'Serif')
    p.text(x+54,y+82,'/ 10,943 对',10.25,'ink',True)
    right(p,x+219,y+82,'53.8%',14.55,'jade',True,'Serif')
    p.box(x,y+95,219,8,'light');p.box(x,y+95,219*5888/10943,8,'bright')
    p.text(x,y+127,'其中 4,639 对的下游版本由美国团队发布。',8.8,'ink',fit=218)
    sources(p,[('⑤ 新仓归集  第 43—44 页',43),('⑥ 蚂蚁项目全景',REF['ant']),('数据集底表',REF['supply']),('⑦ 开放分级  第 80 页',80),('⑧ 跨国派生  第 77 页',77)])
    logic(p,4,'从公开的组件，追到改编和使用它们的团队',[
      ('一个计算平台可以分成多个仓库','单仓排名第一的是开源九问的 JiuwenSwarm。把入围仓库按项目合并，CANN 排在首位。仅看单仓，很难看全算子、通信和运行工具的分工。',43),
      ('训练工具和训练材料分开核对','截至 10 月 17 日，蚂蚁账号公开了 31 个数据集。11 月受评的 40 个模型版本中，许可均达到较高等级，其中 8 个还提供了再训练所需的材料。',REF['grading']),
      ('同一批版本，两个不同的比例','全球 617 个高开放许可版本中，中国有 354 个，占 57.4%。若只看中国受评的 415 个版本，许可和训练材料同时达到上述等级的有 56 个，占 13.5%。',80),
      ('沿中国基座找到 29 个境外发布地','中国基座的直接下游分布在 29 个境外发布地。全部直接派生关系中，约 2.59% 能定位两端，其中还包括境内关系。图中比例只描述可识别的跨国样本。',77)])


def methods():
    p=Page('f14');p.title='一套共同的观察语言';head(p,'从标准到行动');foot(p)
    p.text(52,91,'评价方法　／　目标、指标与指数',10.35,'jade',True)
    p.text(52,134,'一套共同的观察语言',25.4,'ink',True,'Serif')
    textblock(p,52,163,489,'项目的协作影响力提高了，获合入的修改也会更多吗？用开源鸿蒙的同一个文档仓库，取两年相同的三个月，可以分别观察协作网络中的位置和社区接受的修改数量。',10.75,16.7,'ink','Sans',2)
    p.text(52,222,'四个发展方向，十个观察维度',14.2,'red',True,'Serif')
    p.text(52,249,'OSDGs　开源发展目标',9.0,'muted',True)
    p.text(214,249,'OSDI　开源发展指标',9.0,'muted',True)
    right(p,542,249,'候选指标',8.6,'muted',True)
    entries=[('人才规模与多样性',['规模与密度','生态多样性'],5),('技术产出与开放供给',['代码产出','模型开放供给','数据开放供给'],7),('全球连接与网络效应',['代码影响力','模型影响力','数据集影响力'],11),('开源善治与公共价值',['治理成熟度','公共福祉'],6)]
    j=1
    for i,(name,subs,total) in enumerate(entries):
        y=262+35*i
        if i%2==0:p.box(52,y,490,34.75,'pale')
        p.text(59,y+22,'X'+str(i+1),8.55,'jade',True)
        p.text(82,y+22,name,10.05,'deep',True)
        for k,s in enumerate(subs):
            u=214+94*k
            p.text(u,y+22,'D%02d'%j,7.9,'muted')
            p.text(u+22,y+22,s,8.95,'ink',True,fit=70)
            j+=1
        right(p,535,y+22,str(total)+' 项',9.45,'jade',True)
    p.rule(52,402,542,402)
    p.link((52,227,542,402),7)
    textblock(p,52,428,489,'本报告把 29 项候选指标与中国场景中的 18 项观察量对应起来。以“全球连接与网络效应”为例，代码协作用 OpenRank 观察开发者和仓库的联系，模型复用则用 ModelRank 追踪后续版本。',10.65,16.7,maxlines=3)
    p.link((52,411,542,473),111)
    p.text(52,497,'同一仓库，协作影响力上升，合入量下降',14.15,'red',True,'Serif')
    p.text(52,521,'AtomGit　／　openharmony/docs　・　每年均取 9—11 月，使用完整月值',8.8,'muted')
    # Two metrics are observed over the same months. One is a network score, the other an event count.
    vals=OBS['series']
    a,b=([float(vals['openrank'][f'{i}-{m:02d}']) for m in (9,10,11)] for i in (2025,2026))
    q,r=(sum(int(vals['change_requests_accepted'][f'{i}-{m:02d}']) for m in (9,10,11)) for i in (2025,2026))
    tabl=[('观察对象','2025 年同期','2026 年同期','同比变化'),('月均 OpenRank 分',f'{sum(a)/3:,.2f}',f'{sum(b)/3:,.2f}',f'+{(sum(b)/sum(a)-1)*100:.1f}%'),('三个月获合入的修改请求',f'{q:,} 次',f'{r:,} 次',f'−{(1-r/q)*100:.1f}%')]
    for i,rowvals in enumerate(tabl):
        y=536+i*31
        p.box(52,y,490,31,['jade','pale','paper'][i])
        p.text(62,y+19.75,rowvals[0],9.4,'white' if not i else 'ink',True)
        for j in range(1,4):
            right(p,[0,306,422,530][j],y+19.75,rowvals[j],9.05 if not i else 10.15,('white' if not i else ('ink' if j<3 else ('red' if i==1 else 'jade'))),True)
    p.link((52,567,542,598),MONTH);p.link((52,598,542,629),OBS['references'][1]['url'])
    textblock(p,52,653,489,'以上年同期为 100，月均 OpenRank 从 654.66 分升至 894.21 分，开源发展指数（OSIDX）的这一分项试算值为 136.6。同期，社区接受的修改请求减少了约三成。',10.65,16.65,maxlines=3)
    textblock(p,52,710,489,'一次修改可能有多位开发者参与评审。协作影响力还取决于参与者之间的联系。判断是否需要增配维护人员，还要查等待评审的请求数量和处理时间。',10.65,16.65,maxlines=3)
    source(p,('月度 OpenRank',MONTH),('获合入修改请求',OBS['references'][1]['url']),('原始分值与公式  第 8 页',8),('指标对照  第 111 页',111))
