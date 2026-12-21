"""Build the standalone design brief. No trading modules or data are imported."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape
from math import sin
BASE=Path(__file__).resolve().parents[2]
P=BASE/'output/pdf/Apex_Seven_Ideas.pdf'
P.parent.mkdir(parents=True,exist_ok=True)
for n,file in [('B','segoeuib'),('M','seguisb'),('R','segoeui'),('N','consola'),('S','georgia')]:
    fm.registerFont(TTFont(n,'C:/Windows/Fonts/'+file+'.ttf'))
W,H=600,810
c=Canvas(str(P),pagesize=(W,H),pageCompression=1)
c.setTitle('Apex Options | Seven ideas for the option buyer')
c.setAuthor('Apex Options / Design research');c.setCreator('Apex Options');c.setSubject('Decision evidence, dashboard design and a buyer-only review process')
ink='#10253C'; deep='#0C2035'; blue='#2356AC'; teal='#007365'; mint='#60E9BC'; muted='#485E70'; grey='#D9E2E7'; pal='#EBF5F2'; paper='#F8FAF9'; white='#FFFFFF'; amber='#935215'; gold='#F6C271'; orange='#B33F37'; coral='#FF9887'; ice='#BED1E3'; sub='#153149'
C=HexColor
def rect(x,y,w,h,col,r=0):
    c.setFillColor(C(col)); c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def line(x,y,x2,y2,col=grey,width=.65):
    c.setStrokeColor(C(col)); c.setLineWidth(width);c.line(x,H-y,x2,H-y2)
def dot(x,y,r,col):
    c.setFillColor(C(col));c.circle(x,H-y,r,stroke=0,fill=1)
def tx(x,y,s,size=11,f='R',col=ink,align='l',maxw=0):
    s=str(s)
    if maxw and fm.stringWidth(s,f,size)>maxw+.1: print('Wide',pg,s,maxw,fm.stringWidth(s,f,size))
    c.setFillColor(C(col)); c.setFont(f,size)
    {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](x,H-y,s)
def para(x,y,s,w=516,size=11.7,lead=16.8,col=ink,f='R',maxh=0):
    p=Paragraph(escape(s),ParagraphStyle('p',fontName=f,fontSize=size,leading=lead,textColor=C(col),splitLongWords=0))
    _,h=p.wrap(w,900)
    if maxh and h>maxh+.1:print('TALL',pg,round(y),round(h),maxh,s[:60])
    p.drawOn(c,x,H-y-h)
    return h
def mark(x,y,clr,ratio=1):
    for i,v in enumerate([9,16,24,16]):
        rect(x+i*6*ratio,y-v*ratio,4*ratio,v*ratio,clr,1*ratio)
def label(x,y,s,col=teal):
    tx(x,y,s.upper(),9.6,'N',col)
def page(title,cat,deck):
    global pg
    pg+=1;c.showPage()
    c.bookmarkPage('p'+str(pg));c.addOutlineEntry(title,'p'+str(pg))
    rect(0,0,W,H,paper);mark(42,43,teal,.7);tx(66,42,'APEX  /  OPTIONS',10,'B')
    tx(558,42,cat.upper(),10,'N',muted,'r');line(42,61,558,61)
    tx(42,105,title,26,'B',ink,maxw=516)
    para(43,120,deck,size=12.2,lead=17.8,col=muted,maxh=54)
    line(42,762,558,762);tx(42,784,'157    /    RESEARCH DESIGN      +      BUYER ONLY',9.3,'N',muted)
    tx(486,784,'CONTENTS',9.4,'N',teal,'r'); c.linkRect('', 'p2',(416,17,490,39),relative=0,thickness=0)
    tx(558,784,'%02d  /  24'%pg,10,'N',ink,'r')
def hero(y,tag,s,expl,h=110):
    rect(42,y,516,h,deep,11);label(58,y+22,tag,mint)
    tx(58,y+48,s,15.3,'M',white,maxw=483)
    para(58,y+59,expl,w=482,size=10.9,lead=15.1,col=ice,maxh=h-62)
def note(y,heading,body,h=86):
    rect(42,y,516,h,pal,9);rect(42,y+7,3,h-14,teal,1)
    tx(57,y+22,heading,11.6,'B',teal)
    para(57,y+29,body,w=484,size=10.9,lead=15.3,maxh=h-32)
def points(y,data,step=89):
    for n,(a,b) in enumerate(data):
        if n:line(42,y-13,558,y-13)
        tx(42,y+9,'%02d'%(n+1),10.5,'N',teal); tx(77,y+10,a,12.4,'B',ink,maxw=478)
        para(77,y+18,b,w=478,size=11.1,lead=15.5,maxh=step-29);y+=step
def table(y,labels,rows,widths,rh=44,sz=10.8):
    assert sum(widths)==516
    rect(42,y,516,28,sub,5);x=42
    for hd,w in zip(labels,widths):
        tx(x+10,y+18,hd,9.4,'M',white,maxw=w-15);x+=w
    y+=28
    for j,row in enumerate(rows):
        rect(42,y,516,rh,white if j%2==0 else '#EDF2F5');x=42
        for i,(v,w) in enumerate(zip(row,widths)):
            para(x+10,y+7,v,w-17,sz,sz*1.32,ink if i==0 else muted,'M' if i==0 else 'R',maxh=rh-9)
            x+=w
        y+=rh
    return y
def chapter(title,n,deck,tag,formula,note1,blocks,head,last):
    page(title,'IDEA 0%d   /   07'%n,deck);hero(187,tag,formula,note1,108);points(325,blocks,84);note(659,head,last,89)
pg=1
rect(0,0,W,H,deep);mark(44,59,mint);tx(78,56,'APEX  /  OPTIONS',13,'B',white)
tx(555,55,'DESIGN STUDY    /    157',10.5,'N',ice,'r')
line(44,81,555,81,'#395366')
label(44,143,'NIFTY   /   LONG CALLS + LONG PUTS',mint)
tx(42,210,'Seven ideas for',48,'B',white);tx(42,267,'the option buyer',48,'B',white)
para(46,299,'How to weigh six market readings, explain a disagreement and judge an entry before learning how it ended.',459,16,23,ice)
# A schematic pair of time series drawn as vector paths.
for y in [407,460,513,566,619]: line(45,y,555,y,'#213D53')
for x in [45,147,249,351,453,555]:line(x,407,x,619,'#213D53')
def pathchart(values,col):
    for i in range(len(values)-1):
        x=45+510*i/(len(values)-1);x1=45+510*(i+1)/(len(values)-1)
        line(x,values[i],x1,values[i+1],col,2.6)
    dot(555,values[-1],4.8,col)
a=[576,564,568,555,559,535,541,531,529,516,511,480,487,468,478,451,467,453,440,449,424]
b=[443,434,457,445,476,464,490,481,501,489,512,526,520,545,532,567,561,589,569,578,602]
pathchart(a,mint);pathchart(b,gold)
dot(57,650,3,mint);tx(68,654,'Support',10.7,'M',ice);dot(151,650,3,gold);tx(162,654,'Resistance',10.7,'M',ice)
tx(555,654,'ILLUSTRATIVE  /  30 MINUTES',9.4,'N',ice,'r')
line(44,695,555,695,'#395366')
tx(44,725,'One score. A reason to question it. A record of the decision.',13,'M',white)
tx(44,752,'Design proposal    /    All-in sizing retained    /    No live signals or performance claims',10.2,'R',ice)
page('The seven questions','Reading guide','Choose a chapter below. Each trade starts with a purchase of one call or put. Seller portfolios appear only as possible explanations of market activity.')
for i,(num,title,copy) in enumerate([
(4,'Anchored VWAP','Did the right contract confirm at a price worth considering?'),
(5,'Stock participation','Which stocks are moving the index, and how broad is the move?'),
(6,'Order flow','Is the pressure actually moving the price we could receive?'),
(7,'Open interest','Where have positions changed, and how old is that information?'),
(8,'Market structure','What may obstruct the move needed to recover costs?'),
(9,'Seller pressure','Would plausible multi-leg adjustments help the option buyer?'),
(11,'One assessment','Which evidence survives overlap, disagreement and missing data?')]):
    y=192+i*55;line(42,y-8,558,y-8);label(43,y+12,'0%d'%(i+1));tx(80,y+13,title,13,'B')
    tx(80,y+31,copy,10.8,'R',muted,maxw=437);tx(556,y+20,'%02d  >'%num,11,'N',teal,'r')
    c.linkRect('','p%d'%num,(42,H-y-41,558,H-y+6),relative=0,thickness=0)
for i,(p,s) in enumerate([(3,'LIVE layout'),(10,'Six models'),(12,'Worked score'),(14,'Commentary'),(15,'Trade review'),(16,'Side Watch'),(17,'Navigation'),(18,'Recording'),(19,'Tests'),(20,'Sources')]):
    x=43+(i%5)*104;y=584+int(i/5)*31;rect(x,y,98,25,pal,5);tx(x+49,y+16,'%02d  %s'%(p,s),9,'M',teal,'c')
    c.linkRect('','p%d'%p,(x,H-y-25,x+98,H-y),relative=0,thickness=0)
note(651,'What this design changes','Separate evidence, entry quality and realised results. The examples are simulated. No score changes sizing, trading hours, stops or accounts.',68)
for i,(p,name) in enumerate([(21,'Six inputs'),(22,'Equations'),(23,'Laptop'),(24,'Phone')]):
    x=43+i*130;tx(x,739,'%02d   %s  >'%(p,name),10.2,'M',teal)
    c.linkRect('','p%d'%p,(x,H-745,x+119,H-723),relative=0,thickness=0)
page('What the buyer sees first','Dashboard   /   Example','One number for the selected contract. The strongest objection sits beside it. Here the index is rising but the premium buyer is meeting fresh supply.')
rect(42,185,516,344,deep,12);label(60,211,'NIFTY   /   24,900 CE    +    HELD',ice);tx(539,211,'SIMULATION',9.5,'N',gold,'r')
tx(58,267,'+21',40,'B',gold);tx(151,247,'Mixed evidence',15,'B',white);tx(151,267,'Entry +66     Peak +84     Change -45',10.7,'R',ice)
line(60,287,540,287,'#355069')
for i,(s,v) in enumerate([('AVWAP','+80'),('Stocks','+70'),('Flow','-80'),('Positioning','+50'),('Structure','+60'),('Seller pressure','+50')]):
    x=60+(i%3)*163;y=301+(i//3)*47
    rect(x,y,153,39,sub,6);tx(x+9,y+24,s,10,'M',ice);tx(x+143,y+25,v,14,'B',coral if i==2 else mint,'r')
label(60,418,'What changed',mint)
para(60,429,'The call held its five-minute support and the weighted stocks still favour the rise. Offers now refill at ₹158 and the full-position bid has stalled. A sustained bid above ₹158 would strengthen the case. Losing ₹154 would weaken it further.',468,11.4,16,white)
tx(60,511,'CONFLICT  70%      COVERAGE  100 / 100      SCORE IS SIGNED EVIDENCE',9.6,'N',gold)
points(560,[('When flat','Compare a call with a put on the same timestamp. Keep the selected contract in focus. A positive call reading does not imply an equal negative put reading.'),('When holding','Pin the filled contract and the frozen entry. Keep the live thesis, after-cost exit estimate and original stop separate. Changing the inspected strike cannot change a held grade.')],92)
chapter('Anchored VWAP',1,
'Use the Nifty future and each option’s own trading history. A rising future makes a call worth inspecting. A well-priced bounce in that call is a separate question.',
'15 points   /   location and sequence','AVWAP = sum of traded value / sum of volume','Start at the anchor. Use actual trades or a labelled bar approximation. A quiet interval supplies no new traded volume.',[
('Which prices matter','Track the 09:15 opening of today and the prior two trading sessions, plus confirmed swing highs and lows. Keep both contract-local and shared event anchors. Never splice different expiries.'),
('Which swings deserve attention','Rank confirmed pivots by volatility-scaled prominence, displacement, volume and a later break of structure. Record pivot time and confirmation time. Two later bars cannot inform an earlier decision.'),
('The call sequence','Prefer the roughly 100-point ITM pair. Require the completed 15-minute put high, wick included, below yesterday’s 09:15 line at close. Then look for a five-minute call bounce and one-minute follow-through.'),
('Protect the interpretation','Report an intrabar crossing of the moving line separately. Verify option-specific coverage. A high of ₹101 can exceed a line that rose from ₹99 to ₹102 yet finish below the closing line. Label substitutions.')],
'Owner’s rule and a proposed mirror','Show an unfinished candle as pending. A put uses the mirrored sequence in this design. Compare ATM, one and two ITMs and at most one OTM per side. Missing history never becomes a pass.')
chapter('Stock participation',2,
'Inspect all 50 names when coverage allows. Distinguish a broad rise from one driven by a few large constituents. A stock count alone cannot tell the difference.',
'20 points   /   index contribution','Contribution in points ≈ index at start × weight × return','Use a common start time and weights effective on that date. Separate cash shares from stock futures proxies. Document any corporate-action adjustment.',[
('Keep the denominator honest','Show fresh names out of 50 and fresh index weight. A 1% gain in a 10% stock contributes about 25 points to a 25,000 index, before drift and other constituents.'),
('Explain participation','Report the top supporting and opposing names, sector breadth, the share attributable to the three largest movers and changes across 1, 5 and 15 minutes. Show heavyweight AVWAPs as context.'),
('Avoid counting banks three times','Compare Bank Nifty and Fin Nifty with what shared constituents already explain. Until incremental leadership is validated, sister indices add context only. A single banking move has one owner.'),
('Treat a missing stock as missing','Use the available weight to scale coverage once. For a put, reverse directional contributions. Do not infer a rising stock from an old quote or inflate partial coverage to a full-basket verdict.')],
'Current data gap','The checked universe gives positive Nifty weights to 14 stocks totalling 61.36%, including four estimates. Full coverage needs dated membership, weights and verified fresh prices without additional engine delay.')
chapter('Order flow',3,
'Compare the effort at a price with the progress that followed. Visible orders count instructions, not individual people. A disappearing quote alone cannot establish a fill.',
'30 points   /   current response','Watch the price, even when its queue rank changes','Match the same price across the five visible levels. Use the previous quote, volume changes, book age and trade timing to qualify the inference.',[
('Compare size in context','Track depth, order count, typical size, time at the quote, refill, depletion and sweeps. Compare past-only distributions by instrument, spread, expiry and moneyness. Merge repeated updates into one event.'),
('Distinguish defence from clearance','Buying meets ₹158 repeatedly. If offers return and the bid stalls, supply is absorbing demand. If the offer clears and higher bids hold, buyers are making progress. A silent disappearance is ambiguous.'),
('Measure the exit the buyer could get','Walk fresh bids for the full held quantity and compare with the best bid. Include charges exactly once. Insufficient visible depth means unknown full exit value. Do not trim the order to fit.'),
('Watch more than one market','Prioritise Nifty futures, the held or candidate premium and the opposing option. Check nearby strikes, Bank Nifty and liquid heavyweight futures where depth is available. Both long calls and long puts need rising bids.')],
'What earns points','Only fresh, independent queue behaviour and its price response earn flow points. Stalled bids plus lost support may justify a profit-at-risk warning. The warning never closes the position.')
chapter('Open interest',4,
'Track where outstanding exposure changed and which strikes might be vulnerable. Every open contract has both a buyer and a seller. Public OI alone cannot identify the initiator.',
'12 points   /   matched strike and expiry','Keep last observation, last change and receipt time separate','Configured coverage is 25 current-week strikes, nine next-week and depth for seven current-week strikes per side. No separate monthly band. Deduplicate shared expiries.',[
('Keep the strike fixed','Track changes since open and over 3, 5, 15, 30 and 60 minutes. A fresh quote may carry stale OI. A missing update or change of ATM is no evidence of closure.'),
('Estimate vulnerable groups','Retain ranges for premiums when OI increased. Compare oldest-first, newest-first and proportional reductions. A ₹60 recent seller may be losing even while the average ₹113 seller is ahead at ₹105.'),
('Separate relocation from liquidation','Falling OI at one strike with a matched rise at the next may mean a roll. Compare quantity, delta exposure, timings and expiry. The same observation cannot identify a linked trade.'),
('Watch for exhaustion','Show how much estimated exposure remains, whether price still advances and where fresh positions appear. The change in OI earns credit here. Repeated flow and price movements remain with their owners.')],
'Why a squeeze label earns no automatic vote','The prior 37-session study reported +11.67 underlying points over 30 minutes on discovery days with trapped-writer signals and -7.91 on held-back days. These were directional index moves, not option profits.')
chapter('Market structure',5,
'Measure which level could interrupt the move, how strongly it is being defended and whether the selected premium can earn enough before reaching it.',
'15 points   /   independent zone behaviour','D = support - resistance      C = (support + resistance) / 2','Calculate each effective strength from 0 to 100. A 90 / 90 pair and a 10 / 10 pair both give zero difference. The first suggests strong opposing barriers, the second little visible obstruction.',[
('Build zones, preserve their identity','Cluster swing levels, gaps, prior ranges, volume nodes and round numbers with widths tied to volatility and spread. Keep the original ₹100 high even if ₹100.40 and ₹100.80 print before ₹101.20.'),
('Measure how defence changes','Separate visits by a genuine departure. Track rejection distance, recovery time, penetration, failed breaks, acceptance and role reversal. Use robust slopes over 30 seconds, 3, 5 and 15 minutes.'),
('Separate distance from strength','For a fixed zone, effective strength = accessibility × defence. Explain a change as movement toward it or an increase in opposition. Rebase slopes on zone replacement. Avoid awarding an AVWAP bounce twice.'),
('Connect structure to an actual purchase','Compare unobstructed points with the points required for break-even and +3%, +10%, +20%, +30% net. Reprice the chosen contract across IV and time scenarios using a full-size bid estimate.')],
'Direction matters','Falling futures support can favour a put. Weakening support in the purchased put’s own premium works against it. Insufficient room makes a target breakout-dependent. It creates no time or entry block.')
chapter('Seller pressure',6,
'Ask what a seller might need to transact next. An apparent loss at one strike can coexist with a profitable combination. Keep the explanation conditional.',
'8 points   /   additional evidence across legs','A ₹42 loss on the call plus a ₹50 gain on the put = ₹8','A hypothetical short straddle sold at ₹80 per leg now costs ₹122 + ₹30 to close. Before costs it is still ahead. Naked and protected positions face different pressure.',[
('Model competing portfolios','Compare naked and covered sales, straddles, strangles, short guts, rolling and inverted variants, iron flies, condors, credit and ratio spreads, broken wings and jade lizards.'),
('Include time and hedging','Add calendars, diagonals, double calendars, synthetic exposures and delta-hedged scenarios. Track close cost, lost open profit, Greeks and stress under price and IV shocks. Keep an unexplained remainder.'),
('Translate adjustments into transactions','A short-call buyback may help calls. A roll can also introduce higher supply. Closing a futures hedge can offset buying. When reasonable hedges reverse the conclusion, label adjustment unclear.'),
('Rank the option for the buyer','Compare ATM, two ITMs and one OTM per side for participation, IV cost, room and executable size. A stress map shows what might change at the next levels. A preference never replaces the account’s contract.')],
'Where the sixth vote comes from','Give points only for cross-leg behaviour beyond what OI, structure and order flow already explained. Conflicting complete scenarios can be neutral. Missing protective wings lower coverage. No portfolio ownership is assumed.')
page('Where the six models fit','Methods   /   Idea 05','The attached formulas address different questions. Some describe the price of liquidity. Others test execution risk. They do not create six more votes.')
table(183,['Model','Proposed use','Failure to guard against'],[
('Kyle’s lambda','Estimate signed price impact from changes in the midpoint per unit of signed flow. Compare buying and selling near a zone.','Apex already has a rolling estimate. A single last print can misclassify an entire volume increment.'),
('Square-root impact','Stress estimated impact using Y × volatility × sqrt(Q / V). Match the units and volume horizon.','Calibrate on comparable executions. Never add the visible spread or book impact twice.'),
('Glosten-Milgrom','Compare the spread with later signed midpoint changes following aggressive trades.','Only matured historical observations may inform the live reading. A spread alone cannot identify informed trading.'),
('Roll spread','Compare 2 × sqrt(-lag-one covariance of price changes) with observed quotes to detect bid-ask bounce.','With non-negative covariance, report unavailable. Direct fresh quotes take priority.'),
('Avellaneda-Stoikov','Stress how inventory risk might alter reservation prices, quote skew and replenishment.','The dealer’s inventory and risk tolerance are hidden. Use competing scenarios only.'),
('Almgren-Chriss','Compare immediate full-order cost with the risk of waiting in a hypothetical execution study.','No slicing, delayed orders or position sizing. An execution model alone cannot predict market direction.')],[117,201,198],71,10.15)
note(659,'A practical test','Suppose the last trade alternates between ₹150 and ₹150.80 while bid and ask stay fixed. Neither a new swing nor a directional order-flow event should appear solely from this bounce.',89)
page('One observation, one vote','Idea 07   /   Consolidation','Give each source of evidence a fixed share of 100 points. Every panel can explain the same event, but only its owner can move the total.')
hero(182,'Provisional design   /   selected contract','Contribution = budget × quality × reading / 100','Reading ranges from -100 to +100 for the purchased option. Quality runs from 0 to 1. Sum unrounded contributions and round once for display. It is never a win probability.')
table(311,['Owner','Budget','Unique evidence','Context only here'],[
('AVWAP','15','Location and confirmed sequence','Repeated mention of the same bounce'),
('Stocks','20','Weighted stock participation','Same banks in sister indices'),
('Flow','30','Defence or clearance and response','Repeated quote snapshots'),
('Positioning','12','Fresh matched OI changes','Assumed identity of writers'),
('Structure','15','Independent rejection and room','AVWAP and queued orders already used'),
('Sellers','8','Extra cross-leg behaviour','A naked loss inferred from OI')],[101,54,177,184],43,10.2)
points(628,[('Trace the original evidence','Key an event by contract, expiry, interval, event ID and raw source. Preserve its parents across transformations. Coalesce overlapping windows within a fixed allowance. An echo gets no new points. Test remaining correlations on unseen days.')],110)
page('Why five positives can mean +21','Idea 07   /   Worked example','An illustrative held call has strong location and participation. Offers refill at the strike and the full-size bid stalls. The opposition is material even with five favourable readings.')
table(180,['Evidence','Reading','Budget','Quality','Points','Interpretation'],[
('AVWAP','+80','15','1.00','+12','Five-minute call held'),
('Stocks','+70','20','1.00','+14','Broad support'),
('Flow','-80','30','1.00','-24','Offers refill'),
('Positioning','+50','12','1.00','+6','Matched closures'),
('Structure','+60','15','1.00','+9','Independent retest'),
('Sellers','+50','8','1.00','+4','Additional leg evidence')],[103,67,61,62,59,164],33,10.55)
hero(425,'45 supporting   /   24 opposing   /   100 covered','+21   Mixed     |     conflict = 48 / 69 = 69.6%','Let P be positive points and N the magnitude of negative points. Net = P - N. Gross = P + N. Conflict = 2 × min(P, N) / gross. With no gross points, conflict is undefined.',108)
points(562,[('Separate conflict from inactivity','Gross below 15 means quiet. With gross of at least 30, conflict of 50% or higher means contested. A strong total never hides the opposing reason. All thresholds are design assumptions.'),
('Do not reward loss of an adverse feed','Remove the -24 flow reading and a careless total rises to +45. The panel instead withholds the headline. The unobserved 30 points leave a possible +15 to +75 range. The last valid score stays dated.')],92)
page('How conflicting readings resolve','Idea 07   /   Decision rules','A score describes the evidence available for a specific buyer, contract and moment. Use a second calculation for the opposite candidate. Both can be weak at once.')
table(180,['Situation','How to read it','What LIVE says'],[
('Index up, call bid flat','The basket supports calls. Repeated offers oppose this contract.','Mixed. Identify the defended ask and the condition for clearance.'),
('OI up, hedges unknown','OI and price alone cannot identify a seller strategy.','Show fresh positioning once. Suppress unsupported seller attribution.'),
('High readings, no closed candle','Location evidence is pending. The other panels may still be strong.','Show provisional evidence and the missing step. No automatic veto.'),
('Little activity','Fresh readings sit near zero with low gross evidence.','Quiet. No strong pressure either way.'),
('Strong opposition','Several independent negative contributions outweigh support.','Explain the leading adverse facts and what would reverse them.'),
('Unknown price or depth','The full order cannot be valued confidently.','Withhold the score. Show the last good timestamp and the missing source.')],[126,188,202],57,10.4)
points(583,[('Coverage is the sum of budget × quality','Never redistribute a missing source. Below 75 covered points or without fresh essential quote, flow and full-size depth, withhold the score. In a partial view, show the signed interval and mark coverage changes.'),
('Compare the same evidence over time','Suppress changes, trend arrows and new peaks across a change in coverage, contract or formula version. Resume comparisons on a common basis only. A later snapshot cannot repair an earlier gap.')],89)
page('Commentary with a clear reason','Idea 07   /   Explanation','Use one paragraph generated from the evidence ledger. Preserve important objections. Every price, duration, change and conclusion must link to a contemporaneous observation.')
hero(179,'When flat   /   example','Call setup developing    |    Confirmation pending','The put candle is still forming. Nifty futures are holding their anchored level and the largest banks are participating. The call has yet to bounce from ₹154. A completed put candle and a sustained bid recovery would strengthen the case.',122)
hero(316,'When held   /   example','Entry +66     Peak +84     Now +21','At entry the call held ₹154 and buyers cleared the offer. The stocks still support the move, but offers now refill at ₹158. The bid for the full position has stalled. A higher bid that holds would improve the reading. A loss of ₹154 would weaken it.',121)
hero(452,'When evidence is missing   /   example','Current assessment unavailable','Depth has stopped refreshing. The last reliable assessment was +21. Stocks still support the call, but the price available for the full position cannot be verified. The flow reading and comparison with entry are paused.',120)
points(604,[('An editorial rule for the panel','Lead with what changed, give the strongest supporting and opposing facts, identify what would change the assessment and disclose any missing data. Show one dominant event. Update on a meaningful transition, suppress repeated lines and never present an inferred participant as observed.')],133)
page('Judge the decision before the result','Idea 07   /   Review','Grade the purchase using only evidence received at its trigger. Store that explanation before the fill. A profitable result cannot repair a poor entry, and a loss cannot rewrite a sound one.')
for i,(grade,outcome,body,clr) in enumerate([
('Well supported','WIN','+66 at entry. The call held support, breadth improved and buyers cleared the offer. The move continued.',teal),
('Well supported','LOSS','The same +66 entry. The bid lost support later. Review the exit separately. The initial evidence has not changed.',teal),
('Poorly supported','WIN','-59 at entry. Sellers refilled the offer and stocks opposed the call. A later reversal produced a profit.',orange),
('Poorly supported','LOSS','The same -59 entry. The later decline is consistent with the warning. It does not validate the rule by itself.',orange)]):
    x=42+(i%2)*263;y=185+(i//2)*135;rect(x,y,253,125,white,9);rect(x,y+9,3,107,clr,1)
    tx(x+13,y+24,grade,12.3,'B',clr);tx(x+239,y+24,outcome,10,'N',muted,'r')
    para(x+14,y+38,body,224,11,15.3,maxh=81)
points(476,[('Proposed process grades','At least +35 with evidence intact and confirmations complete is well supported. At most -35 is poorly supported. Conflict, pending confirmations and middle readings are mixed. Missing essentials mean insufficient evidence.'),
('Missing components create a range','Check missing essentials first. Award a directional grade only if the full interval clears its threshold and no possible completion creates conflict. Even +36 to +46 can be mixed.'),
('Review entry, fill and exit separately','Keep the trigger time, fill delay and actual size separate. Record realised net after charges once closed. Unfilled signals have no realised return. Preserve repeat entries as distinct decisions.')],91)
page('One map for Side Watch','Spatial view   /   Illustration','Limit the main map to three relevant levels above and three below the selected price. Open any zone to see its source, first appearance, tests and invalidation conditions.')
rect(42,178,516,280,deep,10)
for i,(p,n,v,s) in enumerate([('25,150','New concentration',71,'OI migration'),('25,100','Defended',89,'Swing + visible supply'),('25,068','Weakening',42,'Fewer refills'),('25,025','NIFTY FUTURE',0,'Selected market'),('25,012','Holding',86,'AVWAP + bid defence'),('25,000','Prior range',74,'Volume + positioning'),('24,950','Older swing',61,'Two confirmed tests')]):
    y=207+37*i;col=gold if i<3 else mint
    if i==3:rect(50,y-19,500,29,'#23445A',4);col=white
    tx(62,y,p,12,'M',col);tx(142,y,n,11,'M',white)
    if v:
        rect(258,y-7,72,5,'#314A60',2);rect(258,y-7,.72*v,5,col,2);tx(361,y,str(v),11,'N',col,'r')
    tx(385,y,s,10.1,'R',ice,maxw=159)
label(42,485,'30 minutes   /   example')
for x,clr,title in [(242,teal,'Support 86'),(338,amber,'Resistance 42'),(449,blue,'Difference +44')]:
    line(x,481,x+12,481,clr,2)
    tx(x+16,485,title,9.6,'M',clr)
for v in [0,50,100]:
    y=601-v*.91;line(72,y,555,y);tx(64,y+3,str(v),9.0,'N',muted,'r')
for vals,clr in [([22,26,29,27,32,37,39,37,46,42,51,55,54,62,71,70,73,79,76,82,86],teal),([86,82,84,75,72,79,75,78,74,65,66,61,63,61,58,60,53,51,56,49,42],amber)]:
    for k in range(20):line(72+24*k,601-vals[k]*.91,72+24*(k+1),601-vals[k+1]*.91,clr,1.9)
line(360,499,360,604,blue,1);tx(366,510,'Entry',9.2,'M',blue)
tx(73,619,'-30m',9,'N',muted);tx(555,619,'NOW',9,'N',muted,'r')
note(645,'Read the price axis before acting','A future level is in index points. A premium level is in rupees for an exact expiry, strike and side. Switch markets explicitly. Never overlay mixed units. Keep the difference history and option ranking one click away.',97)
page('A short route to every panel','Interaction   /   Layout','Keep navigation at the top. On a laptop the position, full-size exit estimate, assessment, dissent and data age take precedence over secondary charts.')
table(180,['Destination','First useful information','Interaction'],[
('Position and accounts','Held contract, quantity, exit value, stop and account selection.','Pin the held position. Never switch the grade when the ATM moves.'),
('Intelligence','Signed score, reliability, objection and what changed since entry.','Select one of the six readings to inspect its contribution.'),
('Side Watch','Three zones per side, 30-minute chart and alternative contracts.','Select an instrument. Keep the account position unchanged.'),
('Decision and forecast','A short thesis, price needed and room to the next obstacle.','Explain assumptions and keep model probabilities separate.'),
('Trades and review','Frozen rationale, fill and independent outcome.','Reveal the outcome after reading the entry grade.'),
('All panels','Every visible destination, including the six factor panels.','Use real links, keyboard focus and history. Do not link to a missing panel.')],[133,185,198],59,10.55)
points(594,[('Laptop and phone','Keep the header to a single toolbar on narrow screens with a complete panel menu. Use one measured scroll offset and visible focus. Respect reduced motion. Never announce every tick.'),
('Integrate without displacing existing controls','Preserve Position, Accounts, Decision, Forecast and Trades. Keep feed health, sound and the original execution controls accessible when the design enters production review.')],86)
page('A record of every decision','Research   /   Time integrity','Record the evidence when the account is flat, when a trigger is rejected and while a position is held. These are distinct records with different questions.')
table(185,['Record','Minimum contents'],[
('Market observation','Session, exchange and receipt clocks, sequence, source freshness, instrument, expiry, bid and ask, coverage, levels and source event IDs.'),
('Candidate','Both sides, exact contracts, six readings, owners, parents, points, missing inputs, threshold version, conflict and full-size estimate.'),
('Trigger','Immutable decision ID, reason, strongest objection, pending conditions, invalidation, account, signal family and snapshot hash.'),
('Fill and holding','Link actual quantity and fills to the trigger. Record entry, comparable peak and current state, coverage changes and first failed condition.'),
('Close','Net realised result, fees, slippage, exit reason and execution quality. Keep outcome separate from entry evidence.'),
('Later labels','At 30 seconds and 1, 3, 5, 10 and 15 minutes, record executable progress, adverse move and target order. Censor gaps and incomplete horizons.')],[140,376],57,10.7)
points(585,[('Deduplicate shared decisions','A signal appearing in four accounts represents one underlying opportunity for research. Keep four execution records. A later re-entry at the same strike gets a new event ID.'),
('No backfilling after a restart','Restore only the original frozen event. If it is unavailable, label entry evidence unavailable. Never grade it from the next minute’s trade card or a completed future candle.')],89)
page('Proof required before integration','Review   /   Acceptance','Implementation and full-session testing are separate future decisions. The offline demonstrator uses invented market states and cannot establish a trading advantage.')
points(202,[('Falsify the score first','Duplicate a source in several panels. The total must stay fixed. Remove adverse flow and the headline must disappear. A perfectly balanced conflict must read differently from quiet. Flip the outcome without changing the grade.'),
('Measure incremental evidence','Compare a simple price-and-cost baseline, each additional family, the consolidated score and six leave-one-out versions. Freeze definitions before untouched sessions. Group overlapping signals by event and date.'),
('Use the buyer’s economics','Keep every comparison all-in. Show net returns, loss count, non-movers, missed opportunities, runners retained, giveback, downside and uncertain fills. Compare the same contracts at the first executable time.'),
('Protect the four engines','Propose an independent reader using bounded, timestamped data. Never block the existing feed or recorder. If the reader falls behind, show a gap and suppress affected readings. Never silently omit data.'),
('Check both typical and extreme performance','Use paired latency distributions, worst stalls, CPU, memory, received packet sequences, recorder drops and identical decisions on matched inputs. Reject added latency or any missed tick. No such claim follows from a UI benchmark.')],89)
note(661,'Boundary of this design','No automatic trades, position sizing, time-of-day restrictions or changed exits. A UI refresh is distinct from the engine evaluating every exchange event. Verify actual source coverage before claiming completeness.',86)
page('Evidence and further reading','References   /   157','Paths start at ApexOptions. Bare Python filenames belong to apex/engine/. The external studies describe their own markets. None establishes performance for this Nifty design.')
label(42,187,'Existing code and records')
for i,(name,ref) in enumerate([
('Location and participation','apex/engine/sidewatch.py:122, avwap.py and apex/universe.py:14'),
('Depth and execution','apex/feed_breeze.py:482, flow.py:92 and summit_entry.py:45'),
('Positioning and sellers','apex/engine/moneymap.py:78, gex.py:1 and straddle_watch.py:1'),
('Structure and impact','apex/engine/levels.py:167, strike_levels.py:64 and apex/quant/micro.py:105'),
('Trigger and dashboard','apex/engine/paper.py:1356, summit_policy.py:178 and apex/static/index.html:82'),
('Evidence limits','docs/131 sections 5 and 10, research/oiregime13dec/writer/out_s6_*.txt line 105'),
('Performance and losses','docs/151, 153, 154 and 155. Recorded findings have not been rerun for this design.')]):
    y=212+i*33;tx(43,y,name,10.7,'M');tx(43,y+14,ref,9.85,'R',muted,maxw=511)
line(42,447,558,447);label(42,468,'Open a research or reference source')
for i,(title,url) in enumerate([
('Chung and Bellotti  /  Support, resistance and decay','https://arxiv.org/abs/2101.07410'),
('NSE  /  Market depth and tick-by-tick data','https://www.nseindia.com/static/market-data/real-time-data-subscription'),
('Cont, Kukanov and Stoikov  /  Order-book events','https://arxiv.org/abs/1011.6402'),
('Options Industry Council  /  Open interest','https://www.optionseducation.org/news/open-interest-why-it-matters'),
('Options Industry Council  /  Short straddle','https://www.optionseducation.org/strategies/all-strategies/short-straddle'),
('Cboe  /  Gamma exposure and hedging limits','https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options/'),
('Princeton  /  Kyle’s equilibrium model','https://www.princeton.edu/~markus/teaching/Eco525/15_Signalling_Eco525slides_a.pdf'),
('Zarinelli et al.  /  Limits of square-root impact','https://arxiv.org/abs/1412.2152'),
('Glosten and Milgrom  /  Adverse selection','https://milgrom.people.stanford.edu/wp-content/uploads/1984/09/Bid-Ask-and-Transaction-Prices.pdf'),
('Roll  /  Effective bid-ask spread','https://www.acsu.buffalo.edu/~keechung/MGF743/Readings/Roll%201984.pdf'),
('Avellaneda and Stoikov  /  Inventory risk','https://math.nyu.edu/~avellane/HighFrequencyTrading.pdf'),
('Almgren and Chriss  /  Execution cost and risk','https://www.smallake.kr/wp-content/uploads/2016/03/optliq.pdf')]):
    y=492+i*21.7;tx(43,y,'%02d'%(i+1),9.8,'N',muted);tx(70,y,title,10.7,'M',blue);tx(554,y,'OPEN  >',9.5,'N',teal,'r')
    c.linkURL(url,(42,H-y-4,558,H-y+13),relative=0,thickness=0)
page('How to derive the six readings','Appendix A   /   Research proposal','The interactive example starts with six invented signed readings. This is a specification for producing them from a future feed. No input calibration has been validated.')
hero(180,'Use only earlier data   /   provisional transform','Continuous evidence = clip((x - median) / (3 × scale), -1, 1)','Use a robust historical scale such as 1.4826 × median absolute deviation, conditioned on liquidity and expiry where supported. A zero scale needs a fallback or an unavailable flag.')
table(308,['Owner','Inputs that may contribute','Counterexample to test'],[
('AVWAP','Confirmed opposing candle, bounce depth and next closed minute. Encode pass, pending and failure separately.','Confirm a later pivot without rewriting the score that existed at its earlier low.'),
('Stocks','Signed contributions, breadth outside the three leaders and sector participation.','An unchanged bank basket appears in two more indices. The score must stay fixed.'),
('Flow','Signed depth change, actual midpoint response and price-level replenishment.','An ask falls out of the visible five levels without trading. Do not label it cleared.'),
('Positioning','Fresh matched net changes, concentration and movement between strikes.','A repeated positive OI value has no independent timestamp. Suppress it.'),
('Structure','Volatility-scaled rejection, speed of retest and independently available room.','With the same defence, price moves closer. Do not describe extra selling.'),
('Sellers','Incremental repricing across several legs relative to single-leg explanations.','Protective wings reverse the naked reading. Show ambiguity, not a second OI vote.')],[95,221,200],57,10.35)
para(43,696,'Allocate fixed subweights within each family. Start equally across distinct available definitions, reserve missing weight and multiply by quality once. Compare raw and residual signals on unseen dates before changing weights.',512,10.9,15.1,muted,maxh=52)
page('Equations and their limits','Appendix B   /   Technical notes','The six formulas in the reference image can inform measurements and stress scenarios. They use different units and assumptions. Symbols are local to each row.')
table(178,['Model','Calculation','Interpretation in Apex'],[
('Kyle','Change in midpoint ≈ λ × signed volume. Estimate λ from sum(q × change in mid) / sum(q²).','Compare similarly sized buy and sell episodes. A low slope after a strong attack suggests possible absorption.'),
('Square root','I(Q) = Y × σ × sqrt(Q / V). Use quantity Q and reference volume V in the same units.','Apply a matched volatility horizon. Compare to observed full-size cost before using additional impact.'),
('Glosten and Milgrom','In the simple symmetric case, spread = μ × (high value - low value).','The probability of informed trading is not identified from the observed spread. Test signed price changes after trades.'),
('Roll','Effective spread = 2 × sqrt(-Cov(ΔP now, ΔP prior)).','Estimate on comparable transactions. A quote change or directional trend can violate the bounce assumptions.'),
('Avellaneda and Stoikov','Reservation price = midpoint - q × γ × σ² × time remaining.','Here γ is risk aversion, not option gamma. Keep the inventory q hypothetical and vary it in both directions.'),
('Almgren and Chriss','Remaining shares = X × sinh(κ × time left) / sinh(κ × total time). In the linear continuous limit, κ² = λ × σ² / η.','Risk aversion λ and temporary impact η drive the schedule. Retain the entire intended quantity. No execution schedule is enabled.')],[110,188,218],72,10.55)
note(656,'From price movement to premium room','Estimate the change as delta × move + 0.5 × gamma × move² + vega × IV change + theta × elapsed time. Use consistent volatility and clock units. Reprice large moves and measure net proceeds against the actual entry.',93)
page('The laptop design','Appendix C   /   Offline prototype','At 1366 pixels wide, the first screen keeps the position, full-size estimate, dissent and all six readings visible. Select All panels to jump to any section.')
def screenshot(name,x,y,w,h):
    c.drawImage(str(BASE/'output/design'/name),x,H-y-h,w,h,preserveAspectRatio=True,anchor='c')
screenshot('laptop.png',32,181,536,289.2)
points(505,[('Try the disagreement','Open the score explanation and move Order flow from -80 to +70. The score rises from +21 to +66. Repeat the AVWAP event in Structure and verify the total stays fixed.'),
('Try a missing source','Uncheck Order flow. A coverage gap prevents a new headline even when the five visible readings support the call. Reset returns to the original scenario.'),
('Review a decision','Use Trades to inspect four examples. Reveal each outcome individually or reveal all. The signed scores, reasons and process grades are fixed before the result appears.')],84)
page('The phone design','Appendix D   /   Checks completed','The phone view keeps the selected contract above the evidence. The complete jump menu stays in the header. All measurements below cover the offline design only.')
screenshot('phone.png',42,183,221,536.07)
for i,(n,txt) in enumerate([
('4,499','Scoring assertions, including all 729 combinations of six negative, neutral or positive inputs.'),
('60','Screen and scenario combinations across ten viewport sizes, from 320 to 1440 pixels wide.'),
('32','Panel jumps checked at laptop and phone widths. Keyboard access, history and individual result reveals were exercised.'),
('Outside scope','No historical session was replayed. Profitability, live latency and tick retention still require separate testing.')]):
    y=188+i*135
    tx(283,y+22,n,20 if i<3 else 17,'B',teal)
    para(283,y+37,txt,267,11.25,16.7,maxh=88)
    if i<3:line(283,y+119,556,y+119)
assert pg==24
c.save()
print(P)
