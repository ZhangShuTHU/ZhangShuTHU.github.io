"""Paper-specific scientific figures. Schematic marks do not represent unreported estimates."""
from itertools import product
from math import cos,sin,pi
from engraved_kit import (
    L, words, conn, line, shape, dot, r, grid, group, node, cap,
    battery, turbine, solar, refined_plant, vehicle, calendar, home, coil,
    steel_shop, soil_storage, well_section, lattice_pylon, corridor, stacks, chip,
    refined_forest, refined_field,
)

from technical_devices import balance, load_series, storage_schedule, weather, model, kiln, reactor, hub, offshore, air_quality

W = 1160

def rail(x1,x2,y,k="bio",dots=()):
    return L([(x1,y),(x2,y)],k,1.85)

def sections(*items):
    return ''.join(cap(x,29,s)+L([(x,43),(end,43)],"muted",.85) for x,end,s in items)

def sub(x,y,s,k="muted",a="middle"):
    return words(x,y,s,k,a,"small")

def big(x,y,s,k="forest",a="middle"):
    return words(x,y,s,k,a,"result")

def title(x,y,s,k="ink",a="middle"):
    return words(x,y,s,k,a,"strong")

def chart(x,y,w,h,mx,my=None,xmarks=(),ymarks=(),k="muted"):
    a=L([(x,y-h),(x,y),(x+w,y)],k,1.08)
    for tick in xmarks:
        xx=x+w*tick/mx
        a+=L([(xx,y),(xx,y+5)],k,.85)+sub(xx,y+22,f"{tick:g}")
    for tick in ymarks:
        yy=y-h*tick/my
        a+=L([(x-5,yy),(x,yy)],k,.85)+sub(x-9,yy+4,f"{tick:g}",a="end")
        if tick:a+=L([(x,yy),(x+w,yy)],k,.50,True)
    return a

def ribbon(x,y,w,lo,hi,mid,k):
    a=L([(x,y),(x+w,y)],"muted",.82)+r(x+w*lo/100,y-4,w*(hi-lo)/100,8,k,.88,3)
    if mid is not None:a+=dot(x+w*mid/100,y,5,k)+sub(x+w*mid/100,y-13,f"{mid}%",k)
    return (a+sub(x+w*(lo+hi)/200,y+25,f"{lo}–{hi}%",k)
            +sub(x,y+23,"0",a="start")+sub(x+w,y+48,"100%",a="end"))

def bar(x,y,w,value,k):
    return r(x,y-4,w,8,"muted",.17,4)+r(x,y-4,w*value/100,8,k,.84,4)

def dist(x,y,w,h,k,shift=0):
    return line(f"M{x} {y} C{x+w*.19:.1f} {y} {x+w*(.24+shift):.1f} {y-h:.1f} {x+w*(.45+shift):.1f} {y-h:.1f} S{x+w*.79:.1f} {y} {x+w:.1f} {y}",k,1.55)

def figure_coal():
    a=sections((28,298,"Plant-level operating data"),(351,744,"Nonlinear part-load response"),(845,1128,"National attribution"))
    a+=node(118,142,refined_plant,"Coal-fired units","bio",1.28)+node(253,254,calendar,"Monthly records","bio",1.06)
    a+=conn([(216,157),(216,207),(253,207),(253,222)],"bio")
    for i,(s,k) in enumerate((("Output factor","land"),("Fuel use per kWh","water"),("CO₂ per kWh","forest"))):
        yy=108+i*50
        a+=dot(285,yy,3.7,k)+sub(304,yy+5,s,k,"start")+L([(263,227),(263,yy),(280,yy)],k,1.0)
        a+=conn([(428,yy),(454,yy),(454,204),(498,204)],k,False,1.2)
    a+=chart(523,339,261,210,100)
    a+=line("M546 152C593 234 630 258 678 280S750 287 771 289","forest",3)
    a+=r(526,135,66,201,"land",.08)
    a+=L([(524,289),(780,289)],"muted",1.08,True)
    a+=conn([(576,277),(576,218)],"land",False,1.2)
    a+=sub(511,95,"CO₂ / kWh","muted","start")
    a+=title(667,119,"Lower load raises intensity","forest")+sub(655,367,"Output factor →")+sub(655,392,"Schematic relationship · no data points")
    a+=conn([(790,235),(847,235)],"forest")
    a+=node(971,141,lambda:stacks("forest"),"Fleet attribution","forest",1.10)
    a+=big(971,290,"0.1029 Gt CO₂","forest")+sub(971,316,"Estimated additional emissions")+sub(971,342,"China · 2023")
    a+=sub(29,450,"Monthly observations → unit-level response → national estimate","muted","start")
    return 480,a

def figure_comparison():
    a=sections((30,266,"Published pathways"),(321,666,"Harmonised comparison"),(723,1133,"2060 estimates and model spread"))
    for y,k,xoff in [(100,"bio",0),(206,"water",20),(312,"land",0)]:
        a+=group(93+xoff,y,.74,stacks(k))
        a+=conn([(152+xoff,y+6),(206+xoff,y+6),(244,210),(307,210)],k,False,1.35)
    a+=big(111,400,"22","bio")+sub(111,425,"Domestic + international")
    a+=node(379,184,lambda:calendar("bio"),"Align years","bio",1.0)+node(577,184,lambda:model("forest"),"Align definitions","forest",1.13)
    a+=conn([(424,209),(524,209)],"bio")
    a+=grid(360,289,9,3,12,12,"bio",{(i,j) for i,j in product(range(9),range(3)) if (2*i+j)%5<2})
    a+=sub(420,351,"Published scenario outputs")
    a+=L([(480,301),(552,301)],"muted",1,True)+conn([(552,301),(577,301),(577,270)],"forest",True)
    a+=conn([(622,210),(682,210),(682,154),(716,154)],"forest")
    a+=conn([(682,210),(682,289),(716,289)],"water")
    for y,k,lo,hi,mid,label in [(154,"forest",77,97,80,"Non-fossil primary energy"),(289,"water",56,77,62,"End-use electrification")]:
        a+=title(731,y-63,label,k,"start")+ribbon(731,y,353,lo,hi,mid,k)
    a+=sub(731,369,"Central estimate and P10–P90 · 0–100% scale","muted","start")+sub(731,394,"Non-fossil share: coal-equivalent accounting","muted","start")
    return 465,a

def figure_adequacy():
    a=sections((29,279,"Weather, economy and load"),(333,775,"Province × hour simulation"),(833,1130,"Adequacy under future climate"))
    for x,y,k,fn,s in [(76,105,"water",weather,"Climate"),(76,229,"land",lambda:home("land"),"Demand drivers")]:
        a+=group(x,y,.88,fn())+sub(x,y+56,s,k)
        a+=conn([(126,y+9),(162,y+9),(183,177),(220,177)],k,False,1.35)
    a+=node(261,166,lambda:model("bio"),"Hourly load model","bio",1.08)
    a+=sub(261,245,"Neural network","muted")
    a+=conn([(319,173),(368,173)],"bio")
    a+=grid(387,116,16,8,13,13,"bio",{(i,j) for i,j in product(range(16),range(8)) if (5*i+3*j)%13 in (1,3,5,6)})
    a+=title(490,249,"30 provinces × 8,760 h","bio")
    a+=sub(490,275,"Model grid · schematic")
    a+=conn([(608,170),(641,170),(641,113),(681,113)],"forest")
    a+=conn([(641,170),(641,252),(681,252)],"water")
    a+=group(730,104,.95,lattice_pylon)+sub(729,161,"Transmission","forest")
    a+=group(730,245,.85,battery)+sub(729,302,"Storage","water")
    a+=conn([(779,113),(819,113),(819,188),(867,188)],"forest")
    a+=conn([(779,252),(819,252),(819,188)],"water")
    a+=big(997,171,">300","bio")+sub(997,199,"Configurations per scenario")
    a+=big(997,289,"+16.25%","forest")+sub(997,317,"National adequacy gain")
    a+=L([(30,367),(1129,367)],"muted",.8)
    a+=sub(30,399,"Intervention: targeted expansion of interprovincial transmission and storage","muted","start")
    return 430,a

def figure_policy_ccus():
    a=sections((28,253,"Comparative evidence"),(312,1127,"What is holding CCUS back?"))
    for y,k,fn,lbl in [(107,"bio",refined_plant,"China pilots"),(283,"water",lambda:stacks("water"),"International cases")]:
        a+=node(101,y,fn,lbl,k,.96)+L([(159,y),(212,y),(212,190),(263,190)],k,1.5)
    a+=conn([(263,190),(263,104),(306,104)],"bio")
    a+=conn([(263,190),(306,190)],"bio")
    a+=conn([(263,190),(263,278),(306,278)],"bio")
    for y,k,ico,barrier,lever in [
        (104,"bio",lambda:model("bio"),"High costs","Technology R&D"),
        (190,"forest",lambda:corridor("forest"),"Fragmented value chain","Shared infrastructure"),
        (278,"land",lambda:stacks("land"),"Immature business models","Rules and incentives")]:
        a+=title(329,y+6,barrier,k,"start")+conn([(590,y),(686,y)],k)
        a+=group(748,y,.76,ico)+title(819,y+6,lever,k,"start")
    a+=sub(331,350,"Qualitative synthesis · recommendations, not estimated effects","muted","start")
    return 380,a

def figure_materials():
    a=sections((29,277,"PV and wind sub-technology shares"),(347,815,"Dynamic material-flow accounting"),(865,1130,"Material implications"))
    for y,k,fn,tech in [(101,"forest",solar,"PV variants"),(252,"water",turbine,"Wind variants")]:
        a+=group(82,y,.95,fn())+title(85,y+63,tech,k)+grid(146,y-16,6,3,13,13,k,{(0,1),(1,2),(2,0),(3,2),(4,0),(5,1)})
        a+=conn([(231,y),(272,y),(272,177),(315,177)],k)
    a+=node(385,161,lambda:model("bio"),"Capacity × intensity","bio",1.34)
    a+=conn([(456,175),(505,175)],"bio")
    a+=node(566,161,coil,"Material inflows","land",1.12)+conn([(626,176),(687,176)],"land")
    a+=grid(710,135,7,3,14,14,"bio",{(i,j) for i,j in product(range(7),range(3)) if i+7*j<19})
    a+=sub(758,203,"19 materials","bio")+conn([(818,168),(876,168)],"bio")
    a+=big(996,149,"56×","bio")+sub(1005,185,"PV gallium demand|in thin-film case")
    a+=big(996,271,"52.2 Mt","forest")+sub(1005,300,"Cumulative to 2060|≈2.7× business as usual")
    a+=conn([(553,252),(553,293),(721,293),(721,225)],"water",True)
    a+=sub(633,322,"Include demand beyond power","water")
    return 395,a

def figure_provincial():
    a=sections((30,251,"Provincial conditions"),(308,754,"Planning and operation in TIMES-30PE"),(824,1133,"Power-sector milestones"))
    for y,k,fn,n in [(103,"forest",turbine,"Resources"),(231,"land",lambda:home("land"),"Local loads")]:
        a+=node(92,y,fn,n,k,.98)
        a+=conn([(144,y+13),(234,y+13),(234,185),(307,185)],k)
    a+=node(370,170,solar,"Generation","forest",1.03)
    a+=node(548,170,lattice_pylon,"Grid and dispatch","water",1.03)
    a+=node(708,170,battery,"Storage","bio",.96)
    a+=conn([(425,183),(490,183)],"water")+conn([(603,183),(652,183)],"water")
    a+=conn([(704,258),(704,304),(546,304),(546,258)],"bio",True)
    a+=sub(625,332,"Balance supply over time and space","bio")
    a+=conn([(757,186),(830,186)],"forest")
    a+=L([(832,185),(1108,185)],"muted",2)+dot(889,185,7,"forest")+dot(1065,185,7,"bio")
    a+=big(889,151,"≈2050","forest")+sub(889,218,"Jilin, Qinghai, Hubei, Jiangxi,|Sichuan, Yunnan, Guangxi")
    a+=big(1065,255,"2060","bio")+sub(1041,284,"All modeled power sectors|reach net-negative CO₂")
    return 400,a

def figure_corridors():
    a=sections((28,280,"Provincial resource mismatch"),(325,724,"Endogenous interprovincial exchange"),(789,1132,"Selected corridors in 2060"))
    a+=node(103,107,turbine,"Western resources","forest",.95)+group(233,120,.75,battery)
    a+=node(151,294,lambda:home("land"),"Eastern demand","land",1.18)
    a+=conn([(151,98),(175,98),(175,78),(301,78),(301,211),(344,211)],"forest")
    a+=L([(276,131),(301,131)],"water",1.3)+sub(234,168,"Storage","water")
    a+=conn([(213,294),(301,294),(301,211)],"land")
    a+=node(410,195,lattice_pylon,"China TIMES-30PE","bio",1.30)
    a+=sub(410,305,"20 time slices","bio")
    a+=conn([(471,215),(527,215)],"bio")
    a+=L([(529,215),(605,215)],"water",1.8)
    for y,k,n,dest in [(95,"forest","Northwest","Central China"),(196,"water","Northwest / Sichuan","Yangtze Delta"),(305,"bio","Yunnan","Guangdong")]:
        a+=conn([(605,215),(605,y),(762,y),(819,y)],k)
        a+=sub(708,y-14,n,k)
        a+=group(878,y-15,.64,home(k))
        a+=title(933,y+6,dest,k,"start")
    a+=sub(1123,378,"Schematic routes, not a geographic map","muted","end")
    return 416,a

def figure_sdg():
    a=sections((28,248,"Policy scenario contrasts"),(314,765,"Linked resource systems"),(844,1134,"Manage co-benefits and risks"))
    a+=node(103,105,calendar,"Net-zero pathways","bio",.98)+node(103,299,lambda:chip("forest"),"SDG measures","forest",1.20)
    a+=conn([(154,123),(220,123),(239,207),(313,207)],"bio")
    a+=conn([(156,313),(220,313),(239,207)],"forest")
    for x,y,k,fn,lbl in [(411,111,"forest",solar,"Energy"),(663,111,"water",well_section,"Water"),(411,301,"land",refined_field,"Food and land"),(663,301,"bio",air_quality,"Air quality")]:
        a+=node(x,y,fn,lbl,k,1.03)
    a+=L([(466,122),(607,122)],"water",1.55,True)+L([(483,315),(608,315)],"bio",1.55,True)
    a+=L([(410,197),(410,257)],"forest",1.55,True)+L([(665,201),(665,252)],"water",1.55,True)
    a+=conn([(315,207),(476,207)],"bio")
    a+=node(530,204,lambda:model("bio"),"Joint assessment","bio",.74)
    a+=sub(542,103,"Water for energy","water")
    a+=sub(535,383,"Land and air feedbacks","bio")
    a+=conn([(720,126),(846,126)],"forest")
    a+=conn([(720,317),(783,317),(783,295),(846,295)],"land")
    a+=title(867,127,"Energy and water gains","forest","start")
    a+=title(867,298,"Energy and food risks","land","start")
    a+=sub(867,333,"Demand, irrigation and diets","muted","start")
    return 426,a

def figure_shared_ccus():
    a=sections((28,257,"Plant-level sources"),(313,777,"Spatial matching and shared trunk lines"),(844,1134,"Storage choices"))
    for y,k,fn,n in [(103,"bio",refined_plant,"Power plants"),(294,"land",steel_shop,"Industrial plants")]:
        a+=node(92,y,fn,n,k,1.06)+conn([(148,y+14),(224,y+14),(259,208),(333,208)],k)
    a+=node(389,199,lambda:hub("bio"),"Cluster hubs","bio",.90)
    a+=conn([(441,220),(503,220)],"bio")
    a+=group(575,205,1.21,corridor)+rail(639,761,220,"bio",(686,731))
    a+=title(602,290,"≈19,000 km trunk lines","bio")
    a+=L([(474,322),(682,322)],"forest",2.4,True)+sub(578,347,"≈50% overlap with oil and gas rights-of-way","forest")
    a+=conn([(760,220),(817,220),(817,119),(871,119)],"bio")+conn([(817,220),(817,304),(871,304)],"water")
    a+=node(922,113,soil_storage,"Onshore storage","bio",.92)
    a+=node(922,291,offshore,"Offshore storage","water",1.01)
    a+=sub(602,378,"Modelled total capture in 2050 · 1.74 Gt CO₂ / yr","bio")
    return 416,a

def figure_industry():
    a=sections((29,249,"Industrial model resolution"),(310,769,"Subsector-specific mitigation"),(841,1129,"What drives deep cuts"))
    a+=group(96,128,1.04,steel_shop)
    a+=grid(49,215,6,2,21,18,"bio",{(i,j) for i,j in product(range(6),range(2)) if i+6*j<11})
    a+=title(110,284,"11 GCAM subsectors","bio")+sub(110,307,"Three net-zero scenarios")
    a+=conn([(174,170),(235,170),(235,193),(298,193)],"bio")
    for x,y,k,fn,lbl in [(360,93,"land",lambda:kiln("land"),"Cement"),(526,93,"bio",steel_shop,"Steel"),(692,93,"forest",lambda:reactor("forest"),"Chemicals")]:
        a+=node(x,y,fn,lbl,k,.94)+conn([(x,185),(x,207)],k)
    a+=rail(314,754,211,"bio",(360,526,692,747))
    a+=conn([(526,224),(526,270)],"bio")
    a+=node(526,301,lambda:model("forest"),"Energy efficiency","forest",1.17)
    a+=conn([(750,211),(837,211)],"forest")
    a+=big(979,203,"83–85%","forest")+sub(979,231,"Share of industrial CO₂ reductions")
    a+=sub(979,254,"Cement, steel and chemicals · 2015–2050")
    a+=sub(979,305,"Other subsectors rely more on electrification","muted")
    return 411,a

def figure_engineering():
    a=sections((30,265,"China TIMES scenarios"),(333,770,"Technology and timing"),(836,1130,"Renewable contribution in 2050"))
    a+=lattice_2x2(98,101)
    a+=title(144,257,"Four scenarios","bio")+sub(144,284,"Peak year × 2050 ambition")
    a+=conn([(215,161),(277,161),(277,190),(327,190)],"bio")
    a+=node(390,176,refined_plant,"Coal phase-out","bio",.99)
    a+=conn([(442,188),(512,188)],"forest")
    a+=node(571,176,solar,"Renewable build-out","forest",1.05)
    a+=conn([(622,188),(695,188)],"forest")
    a+=node(750,176,lambda:home("land"),"End use","land",1.00)
    a+=conn([(398,276),(398,295),(510,295)],"water",True)
    a+=sub(590,321,"Earlier peak brings air-quality gains sooner","water")
    a+=conn([(804,188),(847,188)],"forest")
    for y,label,v,k in [(115,"Electricity generation",90,"forest"),(254,"Total energy use",60,"bio")]:
        a+=title(857,y,label,k,"start")+bar(858,y+27,172,v,k)+big(1135,y+39,f"≈{v}%",k,"end")
    a+=sub(857,341,"Different denominators","muted","start")
    return 394,a

def lattice_2x2(x,y):
    q=""; x0=x-2; y0=y+29
    for i,j in product(range(2),range(2)):
        q+=r(x0+i*54,y0+j*38,46,31,"bio" if i==0 else "water",.16,2)
        q+=dot(x0+i*54+23,y0+j*38+15,3.1,"bio" if i==0 else "water",.80)
    for j,year in enumerate((2025,2030)):
        q+=sub(x0-10,y0+j*38+21,str(year),a="end")
    for i,year in enumerate((2055,2060)):
        q+=sub(x0+i*54+23,y0-9,str(year))
    q+=sub(x0+50,y0-36,"Carbon neutrality")
    q+=sub(x0+50,y0+97,"Peak years at left")
    return q

def figure_mc():
    a=sections((29,251,"Scenario uncertainty"),(316,755,"Monte Carlo + energy optimisation"),(840,1136,"2050 · if emissions peak in 2025"))
    for y,k,fn,label in [(79,"forest",calendar,"Peak timing"),(202,"bio",chip,"Technology"),(324,"land",lambda:stacks("land"),"Carbon budget")]:
        a+=group(74,y,.60,fn())+sub(74,y+48,label,k)
        a+=conn([(123,y+14),(208,y+14),(252,198),(302,198)],k,False,1.3)
    a+=grid(318,130,11,7,12,13,"bio",{(i,j) for i,j in product(range(11),range(7)) if (i*5+j*7)%17<4})
    a+=big(382,259,"3,000","bio")+sub(382,284,"Sampled cases")
    a+=conn([(457,174),(533,174)],"bio")
    a+=node(594,156,lambda:model("bio"),"China TIMES","bio",1.10)
    a+=conn([(652,168),(718,168),(718,119),(828,119)],"forest")
    a+=conn([(718,168),(718,273),(828,273)],"water")
    for y,lo,hi,k,lab in [(119,45,62,"forest","End-use electrification"),(273,47,78,"water","Renewables in primary energy")]:
        a+=title(845,y-42,lab,k,"start")+ribbon(845,y,267,lo,hi,None,k)
    a+=sub(312,382,"Sample matrix schematic · outcome ranges on 0–100% axes","muted","start")
    return 420,a

def figure_representative_ccus():
    a=sections((28,275,"Power and storage inputs"),(322,694,"Model coupling and route constraints"),(760,1130,"Three deployment scenarios"))
    a+=node(110,103,refined_plant,"Power-sector capture","bio",1.03)
    a+=node(110,287,soil_storage,"Storage sites","water",.96)
    a+=conn([(175,119),(237,119),(237,190),(298,190)],"bio")
    a+=conn([(159,287),(237,287),(237,190)],"water")
    a+=node(366,169,lambda:model("bio"),"TIMES + CCUS DSS","bio",1.37)
    a+=conn([(437,184),(485,184)],"bio")
    a+=node(546,169,corridor,"Distance and terrain","land",1.04)
    a+=conn([(604,184),(696,184)],"land")
    x,y,w,h=766,323,325,219
    a+=chart(x,y,w,h,1.8,40000,(0,.4,1.1,1.7),(0,10000,20000,30000,40000))
    for vol,km,k in [(0.4,5100,"land"),(1.1,18000,"forest"),(1.7,37000,"bio")]:
        xx=x+w*vol/1.8;yy=y-h*km/40000
        a+=L([(xx,yy),(xx,y)],"muted",.82,True)+dot(xx,yy,6,k)+title(xx-12,yy+(18 if km==37000 else -8),f"{km:,}",k,"end")
    a+=sub(766,86,"Pipeline length (km)","muted","start")
    a+=sub(1092,374,"Capture (Gt CO₂ / yr)","muted","end")
    return 422,a

def figure_storage_timing():
    a=sections((29,267,"Changes in net load"),(323,719,"China TIMES dispatch"),(779,1130,"Energy-storage charging shifts"))
    a+=node(107,117,vehicle,"Higher night EV load","bio",1.02)
    a+=node(107,272,solar,"Daytime PV output","forest",1.03)
    a+=conn([(158,118),(211,118),(211,198),(325,198)],"bio")
    a+=L([(158,272),(211,272),(211,198)],"forest",1.45)
    a+=node(391,187,balance,"Power balance","forest",1.12)
    a+=conn([(446,198),(554,198)],"forest")
    a+=node(616,182,storage_schedule,"Storage schedule","water",1.13)
    a+=conn([(678,198),(760,198)],"water")
    a+=sub(404,305,"Daytime net-load trough","forest")+sub(404,326,"as distributed PV expands","forest")
    # Categorical representative periods; no clock-hour profile is implied.
    for y,label,k in [(117,"Earlier operation","bio"),(265,"Later operation","forest")]:
        a+=title(795,y,label,k,"start")
        a+=dot(823,y+39,12,k,.32)+dot(1012,y+39,12,k,.32)
        if k=="bio":
            a+=sub(842,y+44,"Night charge",k,"start")+sub(1030,y+44,"Day discharge",k,"start")
        else:
            a+=sub(842,y+44,"Day charge",k,"start")+sub(1030,y+44,"Night discharge",k,"start")
        a+=conn([(941,y+39),(986,y+39)],k)
    a+=sub(794,365,"Representative periods · qualitative","muted","start")
    return 404,a

def figure_density():
    a=sections((28,243,"Day-ahead forecasts"),(300,762,"Quantiles → densities → weighted ensemble"),(823,1130,"Forecast evaluation"))
    a+=group(83,151,1.04,load_series("water"))
    a+=sub(86,233,"Load series","water")
    a+=conn([(132,168),(186,168)],"water")
    a+=L([(186,187),(186,237),(292,237)],"muted")
    qs=[(199,225),(218,215),(237,207),(256,198),(275,187)]
    a+=L(qs,"bio",1.2,True)
    for x,y in qs:a+=dot(x,y,3.9,"bio")
    a+=sub(189,258,"q10","muted","start")+sub(288,258,"q90","muted","end")
    a+=sub(239,286,"Forecast quantiles","bio")
    a+=conn([(286,186),(345,186)],"bio")
    for k,sh in [("bio",-.08),("land",.12),("water",.02)]:
        a+=dist(351,233,178,90,k,sh)
    a+=L([(352,234),(533,234)],"muted")
    a+=sub(443,272,"Kernel densities","bio")
    a+=conn([(530,186),(595,186)],"bio")
    a+=dist(608,233,177,111,"forest",.015)+L([(607,234),(788,234)],"muted")
    a+=title(694,272,"Combined density","forest")
    a+=conn([(512,112),(593,112),(593,155),(625,155)],"water",True)
    a+=sub(558,82,"Optimised weights","water")
    a+=conn([(782,186),(859,186)],"forest")
    a+=big(976,180,"2.9%","forest")+sub(976,210,"Better CRPS · ISO New England")
    a+=sub(976,240,"Versus best individual forecast")
    a+=sub(28,338,"Forecast shapes are schematic","muted","start")
    return 374,a

def figure_electrification():
    a=sections((28,261,"Seven-model ensemble"),(319,755,"Power and end-use transition"),(812,1136,"Direct electrification · 2060"))
    a+="".join(dot(62+28*i,101+27*j,7,"bio",.8) for i,j in product(range(4),range(2)) if i+4*j<7)
    a+=sub(94,179,"Shared scenarios","bio")
    a+=conn([(152,128),(213,128),(213,186),(315,186)],"bio")
    a+=node(380,162,lattice_pylon,"Clean power","forest",1.19)
    for y,k,fn,lbl,value in [(99,"forest",lambda:home("forest"),"Buildings",80),(223,"bio",refined_plant,"Industry",65),(347,"water",lambda:group(0,-6,.84,vehicle("water")),"Passenger transport",60)]:
        a+=conn([(438,183),(489,183),(489,y),(556,y)],k)
        a+=group(620,y-8,.83,fn())+title(685,y-11,lbl.replace("Passenger transport","Passenger|transport"),k,"start")
        a+=conn([(794,y),(818,y)],k)
        a+=bar(829,y,201,value,k)+big(1047,y+8,f"≈{value}%",k,"start")
    a+=sub(830,402,"Electricity share of sectoral energy","muted","start")
    return 438,a

def figure_thesis():
    a=sections((28,235,"Scenarios and uncertainty"),(300,763,"Subannual linked-system assessment"),(822,1134,"Water co-benefits"))
    a+=node(95,96,calendar,"Time slices","bio",.88)+node(95,279,lambda:stacks("water"),"Monte Carlo","water",1.02)
    a+=conn([(137,114),(216,114),(216,202),(299,202)],"bio")
    a+=conn([(143,286),(216,286),(216,202)],"water")
    a+=node(359,181,lattice_pylon,"Energy model","bio",1.13)
    for x,y,k,fn,lbl in [(541,110,"forest",refined_forest,"Land and food"),(691,190,"water",well_section,"Water"),(541,304,"land",lambda:air_quality("land"),"Air quality")]:
        a+=conn(([(409,197),(459,197),(459,y),(x-75,y)] if x == 541 else [(417,215),(469,215),(469,237),(617,237),(617,y),(x-55,y)]),k,True)
        a+=node(x,y,fn,lbl,k,1.04)
    a+=L([(615,137),(630,137),(630,144),(681,144),(681,159)],"water",1.1,True)
    a+=conn([(737,202),(814,202)],"water")
    for y,v,k,label in [(133,28,"bio","Total withdrawals"),(274,78,"water","Power-sector withdrawals")]:
        a+=title(833,y-31,label,k,"start")+bar(833,y,184,v,k)+big(1134,y+10,f"−{v}%",k,"end")
    a+=sub(834,356,"2060 compared with 2019","muted","start")
    return 410,a

def plates():
    return {"NC2026-2":figure_coal(),"CCR2026-2":figure_comparison(),"Energy2026":figure_adequacy(),
        "CCR2026":figure_policy_ccus(),"NC2025":figure_materials(),"JECC2025":figure_provincial(),
        "AE2024":figure_corridors(),"NS2024":figure_sdg(),"iScience2023":figure_shared_ccus(),
        "RSER2022":figure_industry(),"Engineering2022":figure_engineering(),"NC2022":figure_mc(),
        "EST2021":figure_representative_ccus(),"ICAE2020":figure_storage_timing(),"AE2020":figure_density(),
        "EFC2022":figure_electrification(),"THESIS2024":figure_thesis()}
