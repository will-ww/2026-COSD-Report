from book import *

def fan(p,x,y,r,phase=0):
    # The leaves reproduce the silhouette of the COSD imprint. The lines extend
    # the book's page edges into a full-bleed section divider.
    def point(t,d):
        a=math.radians(t)
        return x+r*d*math.cos(a),y-r*d*math.sin(a)
    span=12+2*phase
    for j in range(33):
        t=11+j*2.28+phase*1.3
        a=point(t,.16)
        b=point(t,1.18)
        c=point(t+span*.5,1.10)
        d=point(t+span,1)
        tint='wave' if j%8==0 else 'neutral'
        p.raw.append(r'\draw[color=C%s,line width=%.2fbp] %s -- %s -- %s -- %s;'%(tint,.69 if j%8==0 else .37,xy(*a),xy(*b),xy(*c),xy(*d)))
    p.polygon([point(30,.13),point(42,1.16),point(43,1.17),point(43,.14)],'golden')
    for i in range(3):
        k=74+phase*1.1+i*7
        p.polygon([point(k,.08),point(k,1.012-i*.105),point(k+5,1.04-i*.10),point(k+3,.10)],['med','jade','deep'][i])
    a,b=point(68+phase*1.1,1.12)
    p.box(a,b,7,7,'bright')
def preface():
    foreword=json.loads((HERE/'foreword.json').read_text())
    p=Page("f1");p.title="序言"
    p.text(65,91,'序言',26.8,'ink',True,'Serif')
    right(p,531,88,'2026 中国开源发展报告',9.1,'muted')
    p.rule(65,110,531,110);p.rule(65,110,98,110,'jade',1.95);p.rule(101,110,107,110,'bright',1.95)
    p.para(65,145,465,foreword['opening'],12.05,20.9,'ink','Serif')
    paragraphs=[(y,row['name'],row['color'],row['role'],row['text'])
                for y,row in zip((227,390),foreword['institutions'])]
    for y,title,co,role,txt in paragraphs:
        p.text(65,y,title,15.2,co,True,'Serif')
        right(p,531,y,role,10.1,co,True)
        p.rule(65,y+12,531,y+12,'rule',.48)
        p.rule(65,y+12,94,y+12,co,1.4)
        e=p.para(65,y+36,465,txt,11.65,19.45,'ink','Serif')
        assert e<=y+141,(e,title)
    p.box(65,541,466,48,'pale');p.box(65,541,3,48,'bright')
    p.text(77,571,'《2026 中国开源发展报告》',16.9,'deep',True,'Serif')
    right(p,518,570,'两家机构联合编制',10.4,'jade',True)
    e=p.para(65,620,465,foreword['closing'],11.65,19.45,'ink','Serif')
    assert e<780
    right(p,538,812,'i',11,'jade',True,'Serif')
    p.link((65,541,531,589),'f3')
    p.link((64,124,530,188),'https://paper.people.com.cn/rmrb/pad/content/202603/14/content_30145235.html')
    p=Page('f2');p.title='编委会'
    p.text(65,91,'编委会',26.8,'ink',True,'Serif')
    right(p,531,88,'2026 中国开源发展报告',9.1,'muted')
    p.rule(65,110,531,110);p.rule(65,110,98,110,'jade',1.95);p.rule(101,110,107,110,'bright',1.95)
    right(p,538,812,'ii',11,'jade',True,'Serif')
    p.link((60,54,180,108),'f3')

def contents():
    def base(k,more):
        p=Page('f'+str(k));p.title='目录　'+more
        p.text(52,78,'目录',27.6,'ink',True,'Serif')
        right(p,542,77,more,9.25,'muted')
        p.rule(52,99,542,99)
        right(p,542,811,roman(k),11,'jade',True,'Serif')
        for i in range(3):
            x=52+i*54
            p.text(x,811,['一、二章','三、四章','五、六章'][i],8.55,'red' if i==k-3 else 'jade',i==k-3)
            if i!=k-3:p.link((x-1,797,x+43,818),'f'+str(i+3))
        return p
    def part(p,k,y,h):
        limit={1:9,2:26,3:49,4:67,5:82,6:97}[k]
        p.box(52,y-14,3.6,16,'bright');p.text(65,y,chapter(k),14.1,'deep',True,'Serif')
        p.text(119,y,TITLES[k],14.1,'ink',True,'Serif')
        if CODE[k]:right(p,453,y,CODE[k],9.8,'jade',True)
        right(p,542,y,str(GATES[k])+'–'+str(limit),10.4,'jade',True)
        p.link((48,y-19,545,y+6),GATES[k])
        gy=y+21
        guides=GUIDES[k]
        for j,(dst,title) in enumerate(guides):
            x=65+193*j
            desc=title+'  '+str(dst)
            w=p.text(x,gy,desc,8.35,'muted')
            p.link((x,gy-10,x+w,gy+2),dst)
        nextY=y+34
        for i,(t,code,rng,sub)in enumerate(SECS[k]):
            yy=nextY+i*h
            p.rule(52,yy,542,yy,'line',.53)
            p.text(52,yy+16.7,str(k)+'.'+str(i+1),9.75,'red',True)
            p.text(84,yy+16.7,t,10.65,'ink',True)
            if code:right(p,454,yy+16.7,code,9.6,'jade',True)
            right(p,542,yy+16.7,rng,9.7,'jade',True)
            p.text(84,yy+32,sub,8.7,'muted',fit=445)
            p.link((50,yy,544,yy+h-.5),int(rng.split('–')[0]))
        return nextY+h*len(SECS[k])
    p=base(3,'卷首　／　研究方法与生态地图')
    p.text(52,132,'卷首',14.5,'deep',True,'Serif')
    front=[('序言',1,1),('编委会',2,2),('执行摘要',6,6),('三种观察，三种分布',7,7),('全球开源的八大变化',8,9),('中国开源的八个切面',10,11),('标准化基础与国际合作',12,13),('一套共同的观察语言',14,14),('公共投入形成的成果，怎样开放？',15,15),('如何读懂一页综合图',16,16)]
    for j,(t,start,last) in enumerate(front):
        x=52+int(j//5)*257; yy=161+j%5*23
        p.text(x,yy,t,9.95,'ink',j in [0,1,2])
        right(p,x+230,yy,roman(start)+('–'+roman(last) if last>start else ''),9.3,'jade',True,'Serif')
        p.link((x-1,yy-15,x+231,yy+4),'f'+str(start))
    p.rule(52,269,542,269)
    right(p,542,132,'本册收录卷首及第一章，目录沿用全书页码。',8.2,'muted')
    part(p,1,303,50);part(p,2,537,50)
    p=base(4,'影响力榜　／　技术与产业全景')
    part(p,3,135,45);part(p,4,480,45)
    p.text(84,761,'企业实践专页',9.1,'jade',True)
    for x,a,b in [(166,'华为  64',64),(256,'阿里、蚂蚁  65',65),(377,'腾讯、麒麟  66',66)]:
        p.text(x,761,a,8.8,'muted');p.link((x-2,749,x+97,767),b)
    p=base(5,'模型与全球协作　／　洞察、预测与建议　／　附录')
    part(p,5,135,46);part(p,6,344,46)
    p.box(52,535,3.6,16,'bright');p.text(65,549,'附录与卷末',14.2,'deep',True,'Serif')
    right(p,542,549,'98–118',10.4,'jade',True)
    p.link((52,528,542,557),98)
    for i,(a,b,c,note,dest) in enumerate([
        ('附录 A',APP_A,'99–110','标准、活动与贡献计分、模型与分级、名录边界和数据勘误',99),
        ('附录 B',APP_B,'111–116','29 项候选指标、18 项国内观察量、OSIDX 试算与开放样表',111),
        ('致谢','','117','',117),('后记','OSIDX 作为公共数据服务','118','',118)]):
        yy=[570,627,684,726][i];p.rule(52,yy,542,yy)
        p.text(52,yy+21,a,10.55,'jade',True);p.text(113,yy+21,b,10.6,'ink',True)
        right(p,542,yy+21,c,9.75,'jade',True)
        if note:p.text(113,yy+38,note,8.7,'muted')
        p.link((51,yy,543,yy+(54 if note else 39)),dest)
