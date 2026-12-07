"""Typeset the COSD chapter and retain its source data and citations."""
from __future__ import annotations

import csv
import json
import math
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

import fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = ROOT / 'build/opening'
TEX = WORK / 'chapter1'
DATA = ROOT / 'data'
INPUT = HERE / 'data'
sys.path.insert(0, str(ROOT / 'report'))
from opening_layout import Canvas, width, preamble

MM = 72 / 25.4
TITLE = '从开放协作到公共价值'
EDITION = 'COSD_2026_中国开源发展报告_第一章_从开放协作到公共价值_评审稿_v0.3.pdf'
REPO = 'https://github.com/will-ww/2026-COSD-Report/blob/519b551d4e4f062f681579c7b67577680697fe33/'
GOSD_SOURCE = ('https://github.com/will-ww/2026-GOSD-Report/blob/'
               '8a3679057e20a2e5bfe2a737d71e6a622f9d9064/editions/insights/distributions/shared/')
GOSD_CH1 = GOSD_SOURCE + 'front-chapter1/v0.3/source/content/'
CERT = 'https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Certificate/' + quote('Ai-WB1-12F模组开源鸿蒙证书.pdf')
SOURCES = {
    'plan': ('《中华人民共和国国民经济和社会发展第十五个五年规划纲要》，第十三章第一节', 'https://paper.people.com.cn/rmrb/pad/content/202603/14/content_30145235.html'),
    'eco': ('隆云滔、刘海波、朱其罡等，《我国人工智能开源创新生态的模式研究与思考》，《中国科学院院刊》2026 年第 3 期，第 544 页图 1', 'https://doi.org/10.3724/j.issn.1000-3045.20241130004'),
    'history': ('拓维信息公告（2021-09-03），回溯 2020 年 9 月开放原子接收华为捐赠基础能力代码', 'https://static.cninfo.com.cn/finalpage/2021-09-03/1210964792.PDF#page=1'),
    'graduation': ('开放原子开源基金会，开源鸿蒙和开源欧拉成为首批毕业项目，2025-11-21', 'https://www.openatom.org/journalism/detail/L0BmdtLsbEg9'),
    'test': ('开源鸿蒙社区，兼容性测评常见问题解答与 PCS、XTS 操作步骤', 'https://forums.openharmony.cn/forum.php?mod=viewthread&tid=4452'),
    'cert': ('深圳市博安通科技股份有限公司 Ai-WB1-12F 模组生态产品兼容性证书，编号 OAOH20220900019，2022-09-27，第 1、2 页', CERT),
    'month': ('2026 年 11 月全球项目月榜（OpenShare / OpenDigger）', 'https://selfoss.open-digger.cn/open_leaderboard/global/project/month/202611/data.json'),
    'speech': ('习近平在 2026 世界人工智能大会暨人工智能全球治理高级别会议开幕式上的主旨讲话，2026-07-17', 'https://www.mfa.gov.cn/web/ziliao_674904/zyjh_674906/202607/t20260717_11984704.shtml'),
    'chair': ('2026 世界人工智能大会暨人工智能全球治理高级别会议主席声明，第三条', 'https://www.mfa.gov.cn/gjhdq_676201/gjhdqzz_681964/zgzyjz_148206/zywj_688970/202607/t20260717_11984707.shtml'),
    'four': ('新华社《循道而行，推动建设一个更加美好的世界》，最高人民法院转载，2025-12-21', 'https://www.court.gov.cn/zixun/xiangqing/484561.html'),
    'un': ('联合国大会，变革我们的世界：2030 年可持续发展议程，A/RES/70/1', 'https://sdgs.un.org/2030agenda'),
    'ungoals': ('联合国，可持续发展目标中文目录与各项目标', 'https://www.un.org/sustainabledevelopment/zh/sustainable-development-goals/'),
    'unai': ('联合国大会第 78/311 号决议，加强人工智能能力建设方面的国际合作，2024-07-01', 'https://digitallibrary.un.org/record/4054005'),
    'gosd': ('《2026 全球开源发展报告》精要版，印刷页 6、7、9，图 1-4、图 1-5 与表 1-1（精要版 v1.12）', 'https://www.x-lab.info/2026-Global-Open-Source-Development-Report/2026/zh/chapters/01/'),
    'gosd6': ('GOSD 精要版第 6 页，公共能力图与标准条件；作者批准的分册文字快照',GOSD_CH1+'pages.json#L234'),
    'gosd7': ('GOSD 精要版第 7 页，四支柱、十维度与全书五段主线；批准分册快照',GOSD_CH1+'pages.json#L240'),
    'gosd9': ('GOSD 精要版第 9 页，OSDI 的 29 项候选指标、用途与 SDG 关联的结构化原表',GOSD_CH1+'indicators.json'),
    'summit': ('中国科协学会服务中心，2026 人工智能向善全球峰会边会及 GOSD 预览版发布', 'https://www.castscs.org.cn/lm22/art/2026/art_3f2fa8afbfb27d08a56a20492b39073d.html'),
    'model': ('Open R1，OpenR1-Qwen-7B 模型卡', 'https://huggingface.co/open-r1/OpenR1-Qwen-7B'),
    'training': ('Open R1，OpenR1-Math-220k 数据卡', 'https://huggingface.co/datasets/open-r1/OpenR1-Math-220k'),
    'std': ('T/CESA 1270.3—2023，《信息技术 开源治理 第 3 部分：社区治理框架》，附录 C（资料性）', 'https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsMTAxNjk5#page=21'),
    'group': ('2026-11-20 第三届开源技术学术论坛，共同成立开源标准工作组。编制组提供的会议材料及《开源之道》11 月 25 日记录', 'https://opensourceway.blog/tags/daily/#:~:text=On%202026-11-20%2C%20at%20the%20third'),
    'method': ('OpenDigger，OpenRank 算法与公开数据说明', 'https://open-digger.cn/docs/user_docs/metrics/openrank'),
    'schema': ('COSD 指标词典，18 项国内观察量', REPO + 'data/osdi-dictionary.csv'),
    'mapping': ('OSDI 四支柱下十维度、29 项候选指标与 18 项国内观察量的对应', REPO + 'data/osdi-crosswalk.csv'),
    'idx': ('COSD，OSIDX 分项指数的计算规则、基期与舍入', REPO + 'docs/national-monitoring.md'),
    'rawor': ('OpenDigger，AtomGit/openharmony/docs，逐月全域 OpenRank；读取于 2026-12-07', 'https://oss.open-digger.cn/atomgit/openharmony/docs/openrank.json'),
    'dpg': ('数字公共品联盟，Digital Public Goods Standard，九项要求；本章中文概述按 CC BY-SA 4.0 提供。', 'https://www.digitalpublicgoods.net/standard'),
    'cc': ('数字公共品标准中文概述的许可，CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'),
    'release': ('中电标〔2023〕027 号；含 T/CESA 1270.3 和 1270.5 发布清单', 'https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3RuLDEwMTY5OQ%28eq%29%28eq%29#page=2'),
    'std4': ('T/CESA 1270.4—2023，《信息技术 开源治理 第 4 部分：项目评估模型》', 'https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsODY2MjA%28eq%29#page=1'),
    'ieee1': ('IEEE SA，P4209 Project Evaluation Model，2026-09-25 批准立项', 'https://standards.ieee.org/ieee/4209/12744/'),
    'ieee2': ('IEEE SA，P4210 Open Source Contributor Assessment Model，2026-09-25 批准立项', 'https://standards.ieee.org/ieee/4210/12745/'),
    'opendigger': ('OpenDigger 项目，公开协作指标与数据服务、数据标签及源代码', 'https://github.com/X-lab2017/open-digger'),
    'flows': ('GOSD 精要版图 5-6，Hugging Face 上 2026-09-13 双端可定位的跨国直接派生关系。见网络与影响力第 5.2.2 节。', GOSD_SOURCE+'chapter5/v0.3/source/data/flow-all.csv'),
    'appendix': ('COSD 开放数据字典、分项定义、数据发布与复算说明', REPO + 'data/README.md'),
}
pages, links, placements, sections = [], [], [], []


def text(p, x, y, s, size=10, col='ink', bold=False, face='sans', anchor='left', limit=None):
    p.text(x, y, s, size, col, bold, face, anchor, limit)


def paragraph(p, x, y, w, s, size=11.2, step=6.05, col='ink', face='serif', bold=False):
    return p.para(x, y, w, s, size, step, col, face, bold)


def rule(p, y, start=20, end=190, tone='rule', weight=.55):
    p.line(start, y, end, y, tone, weight)


def arrow(p, x, y, xx, yy, col='jade', weight=1.05, head=1.85):
    angle = math.atan2(yy - y, xx - x)
    u, v = math.cos(angle), math.sin(angle)
    bx, by = xx - head * u, yy - head * v
    p.line(x, y, bx + .15 * u, by + .15 * v, col, weight)
    p.poly([(xx, yy), (bx - .45 * head * v, by + .45 * head * u),
            (bx + .45 * head * v, by - .45 * head * u)], col)


def new_page(sec, section_title, main, lead):
    p = Canvas(210, 297, main)
    pages.append(p)
    sections.append(sec)
    text(p, 20, 16.55, 'COSD', 13.6, 'jade', True, 'word')
    text(p, 36, 16.2, '2026 中国开源发展报告', 8.3, 'muted')
    text(p, 190, 16.2, '第一章　' + TITLE, 8.2, 'muted', anchor='right')
    rule(p, 21)
    p.rect(20, 20.65, 10, .65, 'jade')
    p.rect(30.75, 20.65, 2.4, .65, 'red')
    text(p, 20, 33.15, sec, 12, 'red', True, 'word')
    text(p, 29.3, 33, section_title, 10.5, 'muted', True)
    text(p, 19.7, 49.7, main, 27.8, 'ink', True, 'serif', limit=170.5)
    end = paragraph(p, 20, 61.0, 170, lead, 11.05, 6.15, face='sans')
    assert end < 80.8, (main, end)
    return p


def caption(p, y, lab, content):
    text(p, 20, y, lab, 8.5, 'jade', True)
    text(p, 34, y, content, 8.4, 'muted', limit=156)


def reading(p, y, num, heading, body, max_bottom):
    p.dot(22.9, y - 1.55, 2.62, None, 'jade', .76)
    text(p, 22.9, y-.15, num, 8.4, 'jade', True, 'sans', 'center')
    text(p, 29, y, heading, 13.0, 'jade', True, 'serif')
    bottom = paragraph(p, 20, y+9.0, 170, body, 11.05, 5.95)
    assert bottom - 5.95 < max_bottom, (p.title, heading, bottom)


def bar_sources(p, entries):
    y = 273.7
    text(p, 20, y, '来源', 8.0, 'muted', True)
    x = 31.0
    for i,(key, short) in enumerate(entries):
        if i:
            text(p, x, y, '·', 8.7, 'muted', True)
            x += 3.7
        text(p, x, y, short, 8.3, 'jade')
        w = width(short, 8.3, 'sans')
        links.append((len(pages)-1, (x-.35, y-3.2, x+w+.45, y+1.3), key))
        x += w+3.0
    assert x < 194, (p.title, x)
    rule(p, 279.4)
    text(p, 20, 286.3, 'CHINA OPEN SOURCE DEVELOPMENT REPORT', 7.9, 'muted')
    text(p, 190, 286.6, str(len(pages)), 11.2, 'jade', True, 'word', 'right')


def block_label(p, x, y, heading, detail):
    text(p, x, y, heading, 12.7, 'ink', True)
    paragraph(p, x, y+7, 72, detail, 9.6, 5.1, 'muted', 'sans')


def page_ecosystem():
    p = new_page('1.1', '从中国发起，到共同维护', TITLE,
                 '《中华人民共和国国民经济和社会发展第十五个五年规划纲要》提出“推进开源体系建设，完善开源运行机制”。在人工智能时代，观察开源体系建设，既要看哪些代码、模型和数据可供使用，也要看哪些团队在此基础上继续开发、由谁承担长期维护。')
    p.rect(20, 81, 170, 101.5, 'subtle')
    text(p, 24, 89.2, '人工智能开源创新生态', 12.1, 'jade', True)
    text(p, 115, 89.2, '本报告的观察对象', 12.1, 'jade', True)
    p.line(109.5, 86, 109.5, 176.5, 'rule', .75)
    circles = [(65, 119, 22.1), (45.5, 150.0, 22.1), (84.5, 150.0, 22.1)]
    for x,y,r in circles:
        p.dot(x, y, r, None, 'faded', 1.35)
    for x,y,h,d1,d2 in [
            (65,111,'开源生态','社区、项目与组织','开发者与开放许可'),
            (44.3,147.6,'技术生态','数据、算力、算法','从基础设施到应用'),
            (85.7,147.6,'创新生态','主体、资源、环境','协作与激励机制')]:
        text(p,x,y,h,13.0,'jade',True,'serif','center')
        text(p,x,y+7.2,d1,9.0,'ink',anchor='center')
        text(p,x,y+12,d2,9.0,'ink',anchor='center')
    p.dot(65,138.9,1.55,'red')
    block_label(p,115,106.5,'开放成果','代码、模型和数据的具体版本，以及使用这些成果所需的许可和文档。')
    rule(p,123.8,115,185)
    block_label(p,115,132,'参与主体','开发者、企业、高校与基金会。分别记录谁发起项目、谁托管、谁负责发布。')
    rule(p,149.4,115,185)
    block_label(p,115,157.5,'项目与地区','分别记录项目发起地、开发者所在地和实际使用地，观察协作如何跨越地区。')
    caption(p,189.0,'图 1-1','人工智能开源创新生态。右侧为 COSD 的观察对象。')
    rule(p,194.3)
    reading(p,205.0,'1','从版本记录中辨认原始贡献与后续改进',
            '代码仓库保存修改和评审记录。模型发布说明可以记载新版本以哪个模型为起点，数据集说明可以交代训练材料的来源。把这三类记录按版本对应起来，就能辨认谁提供了原始成果、谁作了后续改进。实际应用效果还需查阅使用方的记录。',231.5)
    reading(p,241.0,'2','以开源鸿蒙为例，区分捐赠、治理和使用责任',
            '华为将智能终端操作系统的基础代码捐赠给开放原子开源基金会。开源鸿蒙社区提供兼容性规范和测试工具，厂商据此适配设备。从捐赠公告、社区记录到产品证书，可以逐项核对各方的工作，判断哪些维护环节仍需支持。',267.7)
    bar_sources(p, [('plan','“十五五”规划纲要'),('eco','《中国科学院院刊》图 1'),('history','开源鸿蒙项目沿革'),('test','社区测评流程')])


def page_device():
    p = new_page('1.1', '从中国发起，到共同维护', '开源鸿蒙怎样验证设备兼容性',
                 '开源鸿蒙（OpenHarmony）是开放原子国际开源基金会旗下的开源操作系统项目。厂商把系统适配到自己的设备后，可以按社区公布的规范申请兼容性测评。一份公开证书能把测评结果追溯到具体产品和系统版本。')
    p.rect(20,80,170,105,'tint')
    text(p,25,89,'从代码捐赠到设备适配',12.4,'jade',True)
    p.line(28.3,98,28.3,164.5,'rule',1.05)
    for y,date,heading,detail,col in [
        (100,'2020.09','华为捐赠基础代码','开放原子接收智能终端操作系统基础能力相关代码。','jade'),
        (123,'2022.09','一款模组完成兼容性测评','博安通的 Ai-WB1-12F 对应 OpenHarmony 3.1 Release。','red'),
        (146,'2025.11','项目通过毕业评审','开源鸿蒙与开源欧拉成为基金会首批毕业项目。','jade'),
        (168,'2026.11','项目月榜记录当月参与','2026 年 11 月，榜单记录开源鸿蒙有 2,724 个参与账号。','jade')]:
        p.dot(28.3,y-1.25,1.65,col)
        text(p,33,y,date,9.3,col,True,'word')
        text(p,52,y,heading,11.4,'ink',True)
        paragraph(p,33,y+6.4,82,detail,9.6,4.9,'muted','sans')
    rule(p,91.8,121,184)
    text(p,152.5,89,'模组兼容性证书',10.7,'jade',True,anchor='center')
    placements.append((len(pages)-1, (126,95,179,171.55), 'product-certificate.pdf'))
    links.append((len(pages)-1,(126,95,179,171.55),'cert'))
    text(p,152.5,178,'证书编号  OAOH20220900019',8.4,'muted',anchor='center')
    caption(p,191.0,'图 1-2','开源鸿蒙的项目沿革与产品测评。证书对应一款模组和一个系统版本。参与账号数按 2026 年 11 月项目榜统计。')
    rule(p,195)
    reading(p,205,'1','一份证书可以核对到哪款产品、哪个版本',
            '开源鸿蒙社区提供产品兼容性规范和测试工具。博安通提交测试报告后，其 Ai-WB1-12F 模组通过 OpenHarmony 3.1 Release 版本的兼容性测评。项目群工作委员会于 2022 年 9 月 27 日颁发证书。其他厂商可以按同一套规范核查自己的产品。',231.5)
    reading(p,241,'2','长期使用效果需要设备运行记录',
            '基金会如要决定是否继续支持某类设备适配，可请使用单位记录原有设备和替换设备执行同一任务时的适配工时、故障恢复时间与维护费用。再请另一团队依据公开文档复测。比较这些记录，才能判断共同规范是否降低了更换设备的成本。',268)
    bar_sources(p,[('history','项目沿革'),('graduation','基金会毕业公告'),('cert','兼容性证书原件'),('test','社区测评流程'),('month','11 月项目榜')])


def page_policy():
    p = new_page('1.2', '哪些开源发展目标值得追踪？', '开源开放怎样通向普惠',
                 '2026 年 7 月，习近平主席在世界人工智能大会暨人工智能全球治理高级别会议开幕式上提出“鼓励开源开放、合作共享”。大会主席声明指出，“开源开放是人工智能普惠发展的重要路径”。普惠成效要看开放成果能否在当地长期使用。')
    p.rect(20,80,82,77,'subtle')
    text(p,24,88.5,'中国提出的四大全球倡议',12.0,'jade',True,'serif')
    for x,y in [(42,109.0),(80,109.0),(42,140.0),(80,140.0)]:
        p.line(x,y,61,124.5,'faded',1.1)
    for x,y,name,year,detail in [
        (42,109,'全球发展倡议','2021','参与机会'),(80,109,'全球安全倡议','2022','安全保障'),
        (42,140,'全球文明倡议','2023','语言适配'),(80,140,'全球治理倡议','2025','参与规则制定')]:
        p.dot(x,y,13.45,'white','faded',.95)
        text(p,x,y-4.8,year,9.5,'red',True,'word','center')
        text(p,x,y+1.35,name,10.2,'jade',True,'serif','center')
        text(p,x,y+7.2,detail,8.95,'muted',anchor='center')
    p.dot(61,124.5,1.55,'red')
    p.rect(104,80,86,77,'tint')
    text(p,108,88.5,'01',10.7,'red',True,'word')
    text(p,115,88.5,'联合国可持续发展目标',11.6,'jade',True,'serif')
    text(p,108,95.8,'17 项共同目标，涵盖教育、健康与发展机会等。',9.25,'ink')
    goals = ['无贫穷','零饥饿','良好健康与福祉','优质教育','性别平等','清洁饮水和卫生设施','经济适用的清洁能源','体面工作和经济增长','产业、创新和基础设施','减少不平等','可持续城市和社区','负责任消费和生产','气候行动','水下生物','陆地生物','和平、正义与强大机构','促进目标实现的伙伴关系']
    for i,name in enumerate(goals):
        col, row = divmod(i,9)
        x,y=108+39.2*col,103.1+5.83*row
        text(p,x,y,f'{i+1:02}',8.35,'muted',True,'word')
        text(p,x+5.4,y,name,8.5,'ink',limit=33.8)
    p.rect(20,160,170,34.6,'subtle')
    text(p,24,168.2,'02',10.7,'red',True,'word')
    text(p,31,168.2,'数字公共品标准',11.8,'jade',True,'serif')
    text(p,70,168.15,'9 项要求，用于核查开放成果的设计与使用条件。',9.35,'ink')
    criteria = [('目标相关性','对应发展需求'),('开放许可','采用获认可的许可'),('权属清晰','确认权利人'),('平台独立性','查关键依赖'),('文档','查部署与使用说明'),('非个人数据与内容','可导入或导出'),('隐私与适用法律','查合规措施'),('标准与最佳实践','查遵循情况'),('设计上避免伤害','查防护措施')]
    for i,(label,check) in enumerate(criteria):
        col,row = divmod(i,3)
        x,y=24+55.5*col,175.6+6.8*row
        text(p,x,y,f'{i+1:02}',8,'muted',True,'word')
        text(p,x+5.3,y,label,9.05,'ink',True)
        text(p,x+5.3+width(label,9.05,'sans',True)+2.3,y,check,8.75,'muted')
    text(p,20,204.0,'03',10.7,'red',True,'word')
    text(p,27.3,204.0,'开放资源成为可持续公共能力',12.25,'jade',True,'serif')
    for i,(state,check) in enumerate([('可获得','材料与许可齐备'),('可复用','当地能适配、费用可承受'),('可维护','有人更新、有人接手'),('有成效','质量和受益范围可核查')]):
        x=20+42.8*i
        rule(p,207.4,x,x+40.9,'faded',.7)
        text(p,x+.2,213.7,state,11,'jade',True)
        text(p,x+.2,220.1,check,9.2,'ink')
    caption(p,227.7,'图 1-3','四项倡议下的短语是本报告选取的观察角度。数字公共品联盟标准的中文概述按 CC BY-SA 4.0 许可改写。')
    links.append((len(pages)-1,(133,224.0,185,229.1),'cc'))
    rule(p,232.2)
    reading(p,242,'1','学校怎样检验一项本地语言语音服务的成效',
            '例如，基金会拟支持学校使用开放的语音模型。师生可先选一组课堂录音，记录原有识别准确率，再用新模型测试同一组录音。学校同时记录每堂课的费用、受益学生人数及维护人员能否独立排除故障。据此可以判断应优先补充本地语料、设备还是维护人员。',268.5)
    bar_sources(p,[('speech','主旨讲话'),('chair','主席声明'),('four','四大全球倡议'),('ungoals','联合国 17 项目标'),('dpg','数字公共品标准'),('gosd6','GOSD 第 6 页')])


def page_goals():
    p = new_page('1.2','哪些开源发展目标值得追踪？','四个支柱追踪谁参与、谁受益',
                 '联合国《2030 年可持续发展议程》提出 17 项可持续发展目标（SDGs），联大第 78/311 号决议提出加强人工智能能力建设的国际合作。《全球开源发展报告》（GOSD）借鉴 SDGs 提出开源发展目标（OSDGs）。本报告沿用其四个支柱、十个观察维度。')
    text(p,20,84.5,'开源发展目标及其参照',10.3,'jade',True)
    text(p,83,84.5,'十个观察维度',10.3,'jade',True)
    text(p,139,84.5,'可核查的记录',10.3,'jade',True)
    pillars = [
        ('X1','人才规模与多样性','谁能加入，又能留下？','SDG 4　优质教育',['D01 规模与密度','D02 生态多样性'],['新参与者在 90 天内','是否再次作出贡献。']),
        ('X2','技术产出与开放供给','其他团队能获得哪些材料？','SDG 9　产业、创新和基础设施',['D03 代码产出','D04 模型开放供给','D05 数据开放供给'],['模型权重、训练材料','是否开放，依何种许可。']),
        ('X3','全球连接与网络效应','谁在现有成果上继续开发？','SDG 17　促进目标实现的伙伴关系',['D06 代码影响力','D07 模型影响力','D08 数据集影响力'],['后续版本是否注明基座，','训练是否引用该数据集。']),
        ('X4','开源善治与公共价值','谁能维护，谁从中受益？','SDG 10　减少不平等',['D09 治理成熟度','D10 公共福祉'],['接手团队能否独立发布，','使用方能否承担运行费用。']),
    ]
    for i,(key,head,q,sdg,dims,proof) in enumerate(pillars):
        y=88.2+i*19.8
        p.rect(20,y,170,19.0,'subtle' if i%2==0 else 'tint')
        text(p,23.2,y+5.6,key,10.8,'red',True,'word')
        text(p,32.5,y+5.8,head,11.25,'ink',True)
        text(p,32.5,y+11.5,q,9.1,'ink')
        text(p,32.5,y+16.6,sdg,8.2,'muted',limit=48.8)
        for j,dim in enumerate(dims):
            text(p,83,y+5.55+j*5+(2.5 if len(dims)==2 else 0),dim,9.4,'ink')
        for j,item in enumerate(proof):
            text(p,139,y+7.5+j*5.7,item,9.65,'ink')
    p.rect(20,170.2,170,13.2,'light')
    text(p,24,178.8,'贯穿全书的观察主线',10.15,'jade',True)
    for i,state in enumerate(['参与','供给','复用','治理','公共价值']):
        x=72+i*25.5
        text(p,x,178.95,state,11.2,'ink',True,'serif','center')
        if i<4:arrow(p,x+6.7,177.4,x+(15.3 if i==3 else 17.8),177.4,'faded',.8,1.55)
    caption(p,189,'图 1-4','四支柱与十个观察维度。左栏各选一个联合国目标作为研究参照，右栏举例说明本报告如何核查。')
    rule(p,194.3)
    reading(p,205,'1','两项中国模型成果，怎样进入同一个境外项目',
            '2025 年，Open R1 团队用 DeepSeek-R1 生成数学解题过程，筛选后作为训练材料，再以千问 Qwen2.5-Math-7B-Instruct 为起点继续训练，发布了 OpenR1-Qwen-7B。发布者在模型说明（模型卡）中列出训练起点，在数据说明（数据卡）中交代解题样本来源。',231.5)
    reading(p,241,'2','国际合作既可核对成果来源，也可检验使用效果',
            '2026 年 7 月，中国科协联合国咨商开源创新专委会在日内瓦人工智能向善全球峰会边会上发布了 GOSD 预览版。基金会若与境外高校共同评估数学模型，双方可先核对训练版本，再用同一组题复测正确率和每百题的运行费用，作为是否共同维护该版本的依据。',268)
    bar_sources(p,[('gosd7','GOSD 第 7 页'),('unai','联大第 78/311 号决议'),('mapping','指标对应表'),('model','Open R1 模型卡'),('training','训练数据卡'),('summit','日内瓦边会')])


def page_standards():
    p = new_page('1.3','怎样逐年衡量进展？','开源项目与开源标准共同支撑开放生态',
                 '开源发展目标（OSDGs）说明希望改善什么，开源发展指标（OSDI）明确对象、单位和算法。本报告提出开源发展指数（OSIDX），用于比较同一指标相对基期的变化。要让不同机构能够复核，还需共同的规范和可以检验的开源实现。')
    # Upper branches carry the two distinct contributions to the shared ecosystem.
    # The two opposite base arrows situate the feedback between project and standard.
    p.rect(20,77.1,170,36.9,'subtle')
    p.poly([(46,103),(105,82.4),(164,103)],'white')
    arrow(p,46,103,94.5,85.7,'jade',1.15,2.15)
    arrow(p,164,103,115.5,85.7,'jade',1.15,2.15)
    text(p,53.0,88.1,'提供可复用的技术',9.45,'jade',True,anchor='center')
    text(p,157,88.1,'提供共同遵循的规则',9.45,'jade',True,anchor='center')
    # Three labelled vertices. Stacked vector primitives keep curved edges sharp in print.
    for x,y,w,h,label,fill in [(105,82.2,28.8,8.6,'开放生态','red'),
                               (46,103,30.8,9.2,'开源项目','jade'),
                               (164,103,30.8,9.2,'开源标准','jade')]:
        r=h/2
        p.rect(x-w/2+r,y-r,w-2*r,h,fill)
        p.dot(x-w/2+r,y,r,fill)
        p.dot(x+w/2-r,y,r,fill)
        text(p,x,y+1.55,label,12.8,'white',True,'serif','center')
    text(p,105,93.5,'技术共建与产业应用',9.15,'muted',anchor='center')
    for y,label,polarity,tone in [(101.1,'将项目实践提炼为标准',1,'jade'),
                                  (107.4,'按标准开发、测试并反馈',-1,'rust')]:
        half=width(label,9.75,'sans',True)/2+2.4
        west,east=62.3,147.7
        if polarity==1:
            p.line(west,y,105-half,y,tone,.83)
            arrow(p,105+half,y,east,y,tone,.96,1.8)
        else:
            p.line(east,y,105+half,y,tone,.83)
            arrow(p,105-half,y,west,y,tone,.96,1.8)
        text(p,105,y+1.28,label,9.75,'ink',True,anchor='center')
    text(p,46,112,'社区、代码与测试工具',9.2,'muted',anchor='center')
    text(p,164,112,'术语、指标与验证方法',9.2,'muted',anchor='center')
    p.rect(20,116,170,37,'tint')
    p.rect(20,155.2,170,28.7,'subtle')
    for y,name,source in [(122.3,'cesi-mark.png','std'),(158.4,'ieee-mark.png','ieee1')]:
        rect=(23.5,y,53.0,y+22.3)
        placements.append((len(pages)-1,rect,name))
        links.append((len(pages)-1,rect,source))
    text(p,58,123.2,'已发布的团体标准　中国电子技术标准化研究院参与起草',10.65,'jade',True)
    text(p,58,130.1,'T/CESA 1270.3—2023　社区治理框架',10.3,'ink',True)
    text(p,58,136.3,'T/CESA 1270.4—2023　项目评估模型',10.3,'ink',True)
    text(p,58,142.5,'T/CESA 1270.5—2023　开源贡献者评估模型',10.3,'ink',True)
    text(p,58,149.2,'《信息技术 开源治理》系列团体标准由中国电子工业标准化技术协会发布。',9.05,'muted')
    text(p,58,162.1,'IEEE 在研项目　开源治理评价',10.65,'jade',True)
    text(p,58,169.2,'IEEE P4209　开源项目评价模型',10.3,'ink',True)
    text(p,58,175.4,'IEEE P4210　开源贡献者评估模型',10.3,'ink',True)
    text(p,58,181.1,'两项均于 2026 年 9 月 25 日获批立项，处于研制阶段（Active PAR）。',9.05,'muted')
    caption(p,190,'图 1-5','开源项目与标准协同支持技术共建和产业应用。三角图据中国电子技术标准化研究院《开源与标准协同发展研究报告》改绘。')
    rule(p,194.3)
    reading(p,205,'1','开放原子与电子标准院共同成立开源标准工作组',
            '2026 年 11 月 20 日，开放原子与中国电子技术标准化研究院在第三届开源技术学术论坛上宣布成立工作组，推动“标准带开源、开源验标准”。双方拟从活跃项目中提炼多方已采用的技术做法，推动形成产业认可的标准。基金会可组织社区按同一草案测试，将差异反馈给起草组。',232)
    reading(p,241,'2','社区治理框架给出了可用公开数据复算的示例',
            '《社区治理框架》的资料性附录 C 以 OpenDigger 的全域 OpenRank 为例，说明如何用开发者与项目之间的协作关系衡量影响力。社区可以用它观察哪些仓库连接了较多协作力量。要了解某个团队能否长期维护项目，还要核对发布权限与人员交接记录。',268)
    bar_sources(p,[('release','团标发布公告'),('std','第 3 部分附录 C'),('std4','第 4 部分'),('ieee1','IEEE P4209'),('ieee2','IEEE P4210'),('group','工作组成立记录')])


def candidate_rows():
    catalog=json.loads((INPUT/'gosd-osdi-candidates.json').read_text())
    rows=[]
    for pillar in catalog['groups']:
        for dimension in pillar['dimensions']:
            for item in dimension['indicators']:
                rows.append((dimension['id'], dimension['name'], item['name'], item['question'],
                             item['role'], ','.join(map(str,item['sdg']))))
    with (TEX/'OSDI_29_candidates.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['dimension','dimension_name','candidate','question','use','sdg_research_reference'])
        writer.writerows(rows)
    return rows


def page_indicators(rows):
    p = new_page('1.3','怎样逐年衡量进展？','OSDI 的 29 项候选指标',
                 '开源发展指标（OSDI）将四个支柱、十个维度细化为 29 项候选指标。核心指标描述主要结果，诊断指标解释结构差异，驱动指标追踪过程变化。选择指标时，先明确要回答的问题，再核对所需记录能否取得。')
    x_dim,x_label,x_q,x_use,x_sdg=21.5,58.0,100.0,165.0,182.6
    for x,label,align in [(x_dim,'观察维度','left'),(x_label,'候选指标','left'),(x_q,'要回答的问题','left'),(x_use,'用途','center'),(x_sdg,'SDG','center')]:
        text(p,x,77.5,label,9.35,'jade',True,anchor=align)
    titles={'D01':('X1','人才规模与多样性',5),'D03':('X2','技术产出与开放供给',7),'D06':('X3','全球连接与网络效应',11),'D09':('X4','开源善治与公共价值',6)}
    previous=None
    y=79.8
    for dim,name,label,question,use,sdg in rows:
        if dim!=previous:
            if dim in titles:
                key,title,count=titles[dim]
                p.rect(20,y,170,5.45,'light')
                text(p,21.6,y+3.97,key,9.4,'red',True,'word')
                text(p,28.8,y+3.98,title,9.7,'jade',True)
                text(p,186.8,y+3.88,f'{count} 项',8.4,'muted',anchor='right')
                y+=6.75
            else:
                rule(p,y-.5,21,189,'rule',.32)
                y+=.63
            text(p,x_dim,y+3.05,dim+'  '+name,9.0,'jade',True,limit=35.5)
        text(p,x_label,y+3.05,label,9.3,'ink',limit=40.5)
        if label.replace(' ','')=='高质量PR合入量':
            question='多少修改请求（PR）符合质量要求并获采纳？'
        text(p,x_q,y+3.05,question,9.05,'ink',limit=59)
        text(p,x_use,y+3.05,{'核':'核心','诊':'诊断','驱':'驱动'}[use],8.75,'jade' if use=='核' else 'muted',use=='核',anchor='center')
        text(p,x_sdg,y+3.05,sdg.replace(',',', '),8.7,'muted',anchor='center')
        previous=dim
        y+=4.31
    assert y<237, y
    text(p,20,239.6,'表 1-1',8.5,'jade',True)
    text(p,33,239.6,'候选指标目录。“高质量”“高影响力”的判定条件随各专题列明。末列是本报告参照的联合国目标编号。',8.45,'muted')
    evidence=json.loads((ROOT/'chapters/front-matter/data/observations.json').read_text())['china_findings']['cross_border']
    with (INPUT/'model-flows-2026-09-13.csv').open(newline='') as f:
        flows=list(csv.DictReader(f))
    base=sum(int(flow['weight']) for flow in flows if flow['source']=='CN')
    total=sum(int(flow['weight']) for flow in flows)
    assert (base,total)==(evidence['china_base'],evidence['known_both_cross_border'])
    p.rect(20,243,170,23.7,'tint')
    text(p,23.5,249.5,'D07 模型影响力',10.35,'jade',True)
    text(p,23.5,260.6,f'{100*base/total:.1f}%',19.3,'red',True,'word')
    p.line(59.4,247,59.4,263.3,'rule',.65)
    text(p,63.2,249.5,'M09　跨国派生关系中，有多少以中国团队的模型为起点？',10,'ink',True)
    text(p,63.2,256.0,f'2026 年 9 月 13 日，Hugging Face 上可识别的 {total:,} 对跨国关系中，{base:,} 对源自中国基座。',9.4,'ink',limit=122.8)
    text(p,63.2,262.25,f'一对指一个基座版本及其直接派生版本。全部直接派生关系中，两端地区均可识别的约占 {evidence["all_direct_known_both_pct"]}%。',8.55,'muted',limit=123)
    bar_sources(p,[('gosd9','GOSD 第 9 页'),('mapping','29 项与国内观察量的对应'),('flows','跨国派生样本'),('schema','COSD 指标词典')])


def load_months():
    rank = json.loads((INPUT/'atomgit-openharmony-docs-openrank.json').read_text(), parse_float=Decimal)
    months=[f'{year}-{month:02}' for year in (2025,2026) for month in (9,10,11)]
    rows=[(month,Decimal(rank[month])) for month in months]
    with (TEX/'OpenHarmony_OSIDX_example.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['platform','repository','source_month','openrank'])
        for month,value in rows:
            writer.writerow(['AtomGit','openharmony/docs',month,f'{value:.2f}'])
    return rows


def page_opendigger(rows):
    p = new_page('1.3','怎样逐年衡量进展？','用 OpenDigger 观察开源鸿蒙文档仓库',
                 'OpenDigger 将开发者与代码仓库的公开协作记录整理成网络。OpenRank 依据协作对象和联系强度，衡量仓库在网络中的影响力。下图以开源鸿蒙的文档仓库为例，将这一得分换算为可与上年同期比较的指数。')
    p.rect(20,79.0,170,27.7,'subtle')
    for i,(name,line1,line2) in enumerate([('读取公开事件','问题讨论、修改请求','与评审记录'),('识别协作对象','按平台和仓库归集','标明仓库所属项目'),('计算 OpenRank','开发者与仓库构成网络','得分反映网络影响力'),('发布逐月数据','按仓库公开每月得分','保留月份和原始记录')]):
        x=23.5+i*42.8
        text(p,x,87.5,name,10.6,'jade',True)
        text(p,x,96.6,line1,9.1,'ink')
        text(p,x,102.4,line2,9.1,'ink')
        if i<3:arrow(p,x+35.3,93.7,x+40.3,93.7,'faded',.8,1.45)
    old,new=rows[:3],rows[3:]
    means=[sum(v for _,v in group)/len(group) for group in (old,new)]
    idx=(means[1]/means[0]*100).quantize(Decimal('.1'),rounding=ROUND_HALF_UP)
    p.rect(20,110.1,170,55.9,'tint')
    text(p,24,118.7,'开源鸿蒙文档仓库',12.05,'jade',True,'serif')
    text(p,60,118.6,'AtomGit · openharmony/docs',9.4,'muted')
    text(p,24,126.3,'月度 OpenRank（分）',9.1,'muted')
    for x,yr,c in [(88.3,'2025','jade'),(109.1,'2026','red')]:
        p.line(x,124.8,x+5.5,124.8,c,1.05,dash=yr=='2025')
        p.dot(x+2.75,124.8,.88,'tint' if yr=='2025' else c,c,.85)
        text(p,x+7.0,126.1,yr,8.4,c,True)
    def line_y(value):
        return 155.6-(float(value)-500)/500*24.8
    for tick in (500,750,1000):
        y=line_y(tick)
        rule(p,y,35,129,'rule',.5)
        text(p,33,y+1.0,f'{tick:,}',8.3,'muted',anchor='right')
    coords=(47.0,82,116)
    for period,(group,tone) in enumerate([(old,'jade'),(new,'red')]):
        points=[(x,line_y(v)) for x,(_,v) in zip(coords,group)]
        for (x,y),(nx,ny) in zip(points,points[1:]):
            p.line(x,y,nx,ny,tone,1.25,dash=period==0)
        for (x,y),(_,value) in zip(points,group):
            p.dot(x,y,1.16,'tint' if period==0 else tone,tone,.95)
            text(p,x,y+(4.9 if period==0 else -2.4),f'{value:.2f}',9.2,tone,True,anchor='center')
    for x,label in zip(coords,['9 月','10 月','11 月']):
        text(p,x,162,label,9.2,'ink',anchor='center')
    p.line(134,114.4,134,162.2,'rule',.7)
    text(p,139,119.2,'OSIDX 单仓分项试算',10.8,'jade',True)
    text(p,139,137.4,str(idx),28.5,'red',True,'word')
    text(p,139,144.3,'上年同期 = 100',9.4,'muted')
    for j,(year,avg) in enumerate(zip([2025,2026],means)):
        y=153.9+j*6.9
        text(p,139,y,f'{year} 月均',9.15,'muted')
        text(p,185.6,y,f'{avg:.2f}',10.45,'jade',True,anchor='right')
    caption(p,172.0,'图 1-6','2025、2026 年均取 9—11 月，各月等权。分项指数＝本期月均得分 ÷ 上年同期月均得分 × 100，按未舍入值计算。')
    rule(p,176.8)
    text(p,20,185.5,'中国场景的 18 项观察量分别从哪里取证',13.7,'jade',True,'serif')
    text(p,20,192,'本报告将 29 项候选指标与 18 项国内观察量对应。下列三类资料分别用于核查协作、复用和使用成效。',9.65,'ink')
    with (DATA/'osdi-dictionary.csv').open(encoding='utf-8-sig',newline='') as f:
        entries={row['id']:row['name'] for row in csv.DictReader(f)}
    groups=[
        (20,198.7,'平台记录与主体归属资料',['M01','M02','M03','M04','M05','M06','M07','M16','M17','M18']),
        (107,198.7,'模型和数据集发布记录',['M09','M10','M11','M12']),
        (107,224.1,'维护团队、使用单位与合作伙伴记录',['M08','M13','M14','M15']),
    ]
    assert sorted(code for _,_,_,codes in groups for code in codes)==sorted(entries)
    for x,top,heading,codes in groups:
        text(p,x,top,heading,9.85,'jade',True)
        for row,code in enumerate(codes):
            y=top+5.25+row*4.32
            name=entries[code].replace('90天',' 90 天').replace('的OpenRank','的 OpenRank')
            text(p,x,y,code,8.4,'muted',True)
            text(p,x+9.2,y,name,9.1,'ink',limit=73)
    p.line(103,196,103,243.5,'rule',.6)
    p.rect(20,246,170,20.8,'light')
    text(p,23.7,253.2,'单仓得分上升后，还需核实维护能否交接',10.4,'jade',True)
    paragraph(p,23.7,259.5,162,'2026 年 9—11 月，该仓库月均得分比上年同期高 36.6%。基金会可核对由谁承担评审，再请另一团队独立修订并发布文档，以交接记录判断是否需要增配维护人员。',9.65,4.8,'ink','sans')
    bar_sources(p,[('opendigger','OpenDigger 项目'),('method','OpenRank 算法'),('rawor','仓库原始月表'),('idx','分项指数规则'),('schema','18 项观察量定义')])


def page_reading():
    p = new_page('1.3','怎样逐年衡量进展？','从生态观察到政策建议',
                 '同一项目可以出现在生态地图、影响力榜和技术全景中。将不同材料对应到同一个项目和统计期，有助于区分参与规模、维护责任与使用效果。主管部门和基金会可以据此确定支持对象，并约定怎样复核成效。')
    text(p,20,84.3,'后续章节',10.4,'jade',True)
    text(p,79,84.3,'读者的问题',10.4,'jade',True)
    text(p,140,84.3,'主要证据',10.4,'jade',True)
    for i,(code,ch,name,q,ev1,ev2) in enumerate([
        ('COSO','第二章','中国开源生态地图','哪些地区的开发者参与了协作？','去重后的账号、贡献记录','及可识别的开发者所在地'),
        ('COSR','第三章','中国开源影响力榜','哪些组织连接了项目和贡献者？','项目归属、协作关系','与同期 OpenRank 得分'),
        ('COSL','第四章','中国开源技术全景','中国团队维护哪些关键组件？','组件依赖、原项目评审记录','与版本发布权限'),
        ('COSA','第五章','中国大模型开源与全球协作','谁在中国模型基础上继续开发？','模型版本关系与复用影响力','（ModelRank）、许可及训练材料'),
    ]):
        y=89.0+i*16.8
        p.rect(20,y,170,16.1,'subtle' if i%2==0 else 'tint')
        text(p,23.5,y+6.1,code,10.8,'jade',True,'word')
        text(p,37.8,y+6.1,ch,8.5,'muted')
        text(p,23.5,y+12.7,name,9.65,'ink',True,limit=53.8)
        text(p,79,y+9.9,q,9.7,'ink',limit=58)
        text(p,140,y+6.7,ev1,9.1,'ink',limit=47.2)
        text(p,140,y+12.3,ev2,9.1,'ink',limit=47.2)
    p.rect(20,159.5,170,22.5,'light')
    p.rect(20,159.5,1.2,22.5,'red')
    text(p,25,168.9,'第六章　关键洞察与政策建议',11.9,'jade',True)
    text(p,25,176.3,'每项建议写明支持对象、执行主体、预期改善和复核时间。',10.0,'ink')
    caption(p,189,'图 1-7','第二至六章的研究问题与证据。附录 A 说明地区归属和平台覆盖，附录 B 列出监测建议与开放数据集。')
    rule(p,194.3)
    reading(p,205,'1','建议将 OSIDX 作为可复核的公共数据服务',
            '本报告建议按期公开指标定义、统计对象、来源、原值和计算版本，并接受纠错。本稿使用 2026 年 1—11 月可核数据，定日快照单列。待两年同期数据齐备后重算全年指标。缺月或基期为零的分项暂缓计算，全国综合指数的样本和权重仍需验证。',231.5)
    reading(p,241,'2','在资助设备适配时，预先约定验收和复核条件',
            '基金会可在立项时与使用单位约定设备版本、任务和费用范围。复核时，由另一维护团队独立构建、发布并恢复旧版本（M08），再由另一使用单位按原任务复测（M13）。最后核算每次达标服务的成本（M14）。这三项记录可作为是否继续资助的依据。',268)
    bar_sources(p,[('schema','COSD 指标词典'),('appendix','开放数据与复算说明'),('idx','监测方法与分项定义')])


def build():
    from opening_layout import write_reading
    TEX.mkdir(parents=True,exist_ok=True)
    page_ecosystem()
    page_device()
    page_policy()
    page_goals()
    page_standards()
    page_indicators(candidate_rows())
    page_opendigger(load_months())
    page_reading()
    write_reading(pages, TEX / "reading.json")
    tex=preamble()+'\\begin{document}\n'+'\n\\newpage\n'.join(page.tex() for page in pages)+'\\end{document}\n'
    (TEX/'chapter.tex').write_text(tex)
    (TEX/'sources.json').write_text(json.dumps(SOURCES,ensure_ascii=False,indent=2)+'\n')
    (TEX/'layout.json').write_text(json.dumps({'ops':[p.ops for p in pages],'links':links,'placements':placements},ensure_ascii=False,indent=1))


def finish():
    doc=fitz.open(TEX/'chapter.pdf')
    assert len(doc)==len(pages)==8
    for n,rect,name in placements:
        box = fitz.Rect([v*MM for v in rect])
        if name.endswith('.png'):
            doc[n].insert_image(box, filename=str(HERE / 'figures' / name))
        else:
            with fitz.open(TEX/name) as asset:
                doc[n].show_pdf_page(box,asset,0)
    for n,rect,key in links:
        doc[n].insert_link({'kind':fitz.LINK_URI,'uri':SOURCES[key][1],'from':fitz.Rect([v*MM for v in rect])})
    doc.set_toc([[1,'第一章　'+TITLE,1],
                 [2,'1.1　从中国发起，到共同维护',1], [3,pages[1].title,2],
                 [2,'1.2　哪些开源发展目标值得追踪？',3],[3,pages[3].title,4],
                 [2,'1.3　怎样逐年衡量进展？',5],[3,pages[5].title,6],[3,pages[6].title,7],[3,pages[7].title,8]])
    doc.set_metadata({'title':'2026 中国开源发展报告 · 第一章　从开放协作到公共价值（评审稿 v0.3）',
        'author':'开放原子国际开源基金会、奇点智能研究院联合编写组','subject':'开源体系、开源发展目标、指标与分项指数',
        'keywords':'COSD, OSDGs, OSDI, OSIDX, OpenHarmony, OpenDigger, OpenRank',
        'creationDate':"D:20261207000000+08'00'",'creator':'COSD · XeLaTeX'})
    ns={'x':'adobe:ns:meta/','rdf':'http://www.w3.org/1999/02/22-rdf-syntax-ns#','dc':'http://purl.org/dc/elements/1.1/'}
    for key,uri in ns.items(): ET.register_namespace(key,uri)
    def tag(k,s): return '{'+ns[k]+'}'+s
    root=ET.Element(tag('x','xmpmeta')); rdf=ET.SubElement(root,tag('rdf','RDF'))
    desc=ET.SubElement(rdf,tag('rdf','Description'),{tag('rdf','about'):''})
    refs=ET.SubElement(ET.SubElement(desc,tag('dc','source')),tag('rdf','Bag'))
    for name,url in SOURCES.values():ET.SubElement(refs,tag('rdf','li')).text=name+' | '+url
    ET.SubElement(refs,tag('rdf','li')).text='编写组提供的电子标准院图件《“开源项目”与“开源标准”协同共建开放技术和产业生态》，题注 2023 年 12 月，见图 1-5。'
    ET.SubElement(refs,tag('rdf','li')).text='图 1-5 沿用编写组提供的 CESI 与 IEEE 项目标识版式；标识对应的标准号及状态已与发布公告及 IEEE SA 项目登记核对。'
    doc.set_xml_metadata(ET.tostring(root,encoding='unicode'))
    for path, description in [
        (TEX/'OSDI_29_candidates.csv', '29 research indicators, the associated questions, purposes and SDG references.'),
        (DATA/'osdi-dictionary.csv', 'Full definitions and data requirements for the 18 COSD observations.'),
        (INPUT/'model-flows-2026-09-13.csv', '186 source-to-target flows used in the China model share example, dated 2026-09-13.'),
        (DATA/'osdi-crosswalk.csv', 'Ten dimensions linking the global candidates and domestic observations.'),
        (TEX/'OpenHarmony_OSIDX_example.csv', 'Six original monthly OpenRank observations, September to November in 2025 and 2026.'),
    ]:
        doc.embfile_add(path.name, path.read_bytes(), filename=path.name, desc=description)
    dest=WORK/'review/chapter1-v0.3.pdf'
    dest.parent.mkdir(parents=True,exist_ok=True)
    doc.save(dest,garbage=4,deflate=True)
    doc.close()


if __name__=='__main__':
    build()
    if '--finish' in sys.argv:finish()
