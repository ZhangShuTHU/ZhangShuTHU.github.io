"""Visual scripts. Headings and labels accompany the archived bilingual narration.

Rows contain a question, three illustrated mechanisms, a result with its comparison
basis, the data graphic, and a closing shot. Values are reported endpoints only.
"""

from dataclasses import dataclass


@dataclass
class Story:
    question: str
    nodes: str
    method: str
    finding: str
    basis: str
    plot: str
    close: str
    ending: str

    @property
    def stages(self):
        return [node.split("/") for node in self.nodes.split("|")]


stories = {
    "NC2027": Story(
        "Why can cleaner power make coal less efficient?",
        "wind/Variable generation/Wind changes residual load|coal/Part-load operation/Monthly generating-unit data|heat/CO₂ per kWh/Nonlinear intensity response",
        "Estimate fuel use at each operating point",
        "An extra 102.9 Mt of CO₂",
        "Estimated effect of declining coal output factors in China in 2023",
        "coal",
        "Count the fuel cost of balancing the grid",
        "battery grid wind",
    ),
    "AE2026": Story(
        "How many cars do we need for the same trips?",
        "car/Passenger travel/Trips per shared vehicle|fleet/Fleet turnover/Sales, use and retirement|metals/Battery materials/New demand and recovery",
        "China TIMES 2.0 tracks vehicles through retirement",
        "More trips per car, fewer cars",
        "CN60-High relative to CN60-No • Gross demand covers four battery metals",
        "100|Passenger fleet · 2060/-80.5|Final energy · 2060/-26.5|Metal demand · 2050/-77.6",
        "Do cheaper rides lead to more travel?",
        "city car battery",
    ),
    "CCR2026-2": Story(
        "Where do China’s transition models agree?",
        "fan/22 models/Published transition scenarios|samples/Comparable outputs/Align years and definitions|wind/Energy mix/Compare the spread in 2060",
        "Compare the same indicators across models",
        "A wide range around a common direction",
        "2060 • P10–P90 across models • Non-fossil share uses coal-equivalent accounting",
        "100|Non-fossil share/77,97,80|Electrification/56,77,62",
        "Can the grid and mineral supply keep up?",
        "grid wind metals",
    ),
    "Energy2026": Story(
        "Can the grid handle a hot summer afternoon?",
        "city/Weather and demand/Neural load forecasting|load/Hourly dispatch/30 provinces × 8,760 hours|grid/Grid and storage/Over 300 designs per scenario",
        "Test infrastructure against hourly demand",
        "More capacity where gaps occur",
        "2060 summer peak projection • Relative change in national adequacy with targeted expansion",
        "pair|3,234 GW/Summer peak load|+16.25%/System adequacy",
        "Move electricity across regions or across hours?",
        "grid battery city",
    ),
    "EST2026": Story(
        "How much land and water does net zero need?",
        "farm/GLOBIOM–G4M/84 land-use pathways|wind/China TIMES 2.0/Energy and biomass choices|water/CWatM/Water availability and cost",
        "Water constraints feed back into energy and land",
        "Earlier action limits reliance on carbon removal",
        "Latin hypercube sampling • Median renewable share of primary energy in 2060",
        "pair|>4,000/Cases tested|>60%/Renewable share",
        "Test water efficiency and diets alongside clean power",
        "water farm solar",
    ),
    "NC2026": Story(
        "What does an average day hide?",
        "wind/Capacity planning/Investment and supply|load/Hourly balance/Dispatch and shifting demand|battery/Stored energy/Link one hour to the next",
        "Optimize investment and hourly operation together",
        "Timing changes the investment case",
        "Marginal cost with hourly detail • Pumped hydro with demand flexibility • Separate comparisons",
        "pair|>9% higher/Marginal cost|23% lower/Pumped hydro",
        "When is it worth shifting electricity use?",
        "city battery car",
    ),
    "CCR2026": Story(
        "What keeps a carbon capture pilot from scaling?",
        "coal/Capture/High capital and operating costs|pipe/Transport/Gaps in shared infrastructure|sink/Storage/Long-term commercial risk",
        "Compare Chinese demonstrations with international practice",
        "A capture plant needs a complete chain",
        "Review recommendations • No causal effect size estimated",
        "links|Cost/Technology R&D|Missing links/Shared networks|Project risk/Rules and incentives",
        "Who carries the risk at each step?",
        "steel pipe sink",
    ),
    "NC2025": Story(
        "Can the same solar capacity use different metals?",
        "solar/Technology shares/Variants within solar and wind|layers/Material intensity/Metal per unit of new capacity|metals/19 critical materials/Track flows across sectors",
        "Separate technology variants in material-flow accounts",
        "Panel design changes mineral demand",
        "Net-zero power to 2060, about 2.7× business as usual • Separate thin-film PV comparison",
        "pair|52.2 Mt/Cumulative demand|Up to 56×/Gallium for PV",
        "Which designs put less pressure on supply?",
        "metals layers solar",
    ),
    "JECC2025": Story(
        "Will every province reach net zero together?",
        "wind/Local resources/Generation potential|grid/Power exchange/China TIMES–30PE|city/Provincial demand/Dispatch and investment",
        "Coordinate provincial grids under one national target",
        "Power sectors reach milestones at different times",
        "Modeled power-sector outcomes • Examples include Jilin, Qinghai and Sichuan",
        "links|Around 2050/Selected provinces reach net zero|By 2060/All contribute negative emissions",
        "How should provinces share transition costs?",
        "water grid city",
    ),
    "AE2024": Story(
        "Where will China’s clean electricity travel?",
        "solar/Western supply/Renewable and storage growth|grid/Power exchange/20 time slices per year|city/Eastern demand/Changing import needs",
        "China TIMES–30PE lets regions switch trading roles",
        "A shift in who exports power",
        "Selected 2060 model corridors • Endpoints only, without route or capacity assumptions",
        "links|Northwest/Central China and Yangtze Delta|Sichuan/Yangtze Delta|Yunnan/Guangdong",
        "Compare transmission with storage and local supply",
        "grid battery wind",
    ),
    "NS2024": Story(
        "Can climate action put pressure on food supply?",
        "wind/Clean power/Variable electricity supply|farm/Food and biomass/Competing uses of land|water/Water and air/Resource and pollution impacts",
        "Link energy, food, water and air-quality models",
        "Benefits depend on coordination",
        "China’s net-zero scenarios • Qualitative relationships across linked systems",
        "links|Energy and water/Sustainability gains|Variable supply/Energy security risk|Bioenergy/Food security risk",
        "Pair cleaner power with smarter use of water and land",
        "solar water farm",
    ),
    "iScience2023": Story(
        "Could industries share a CO₂ pipeline?",
        "steel/Multiple emitters/Plant-level capture choices|pipe/Shared trunk lines/Match sources to reservoirs|sink/Geological storage/Onshore and offshore options",
        "Connect plant locations to national energy planning",
        "Existing corridors could help",
        "2050 network at 1.74 Gt CO₂ captured per year • Overlap concerns rights-of-way",
        "pair|≈19,000 km/Trunk lines|≈50%/Route overlap",
        "A shared corridor still needs engineering checks",
        "pipe sink steel",
    ),
    "RSER2022": Story(
        "Why can’t every industry cut carbon the same way?",
        "kiln/Cement/Heat and process emissions|steel/Steel/Fuels and efficiency|chem/Chemicals/Feedstocks and heat",
        "GCAM separates 11 industrial subsectors in three scenarios",
        "Three sectors lead industrial cuts",
        "Combined share of modeled industrial CO₂ reductions in China, 2015–2050",
        "100|Cement + steel + chemicals/83,85",
        "Match technology to the process inside each plant",
        "steel grid chem",
    ),
    "Engineering2022": Story(
        "What changes if emissions peak sooner?",
        "peaks/Emissions peak/2025 or 2030|samples/Four timing cases/China TIMES scenarios|wind/Carbon neutrality/2055 or 2060",
        "Cross two peak years with two net-zero deadlines",
        "Electricity changes faster than total energy",
        "Approximate renewable shares in 2050 • Total energy measured by calorific value",
        "100|Power generation/90|Total energy/60",
        "An earlier peak can bring air-quality benefits sooner",
        "coal wind city",
    ),
    "NC2022": Story(
        "One climate target. How many paths?",
        "samples/3,000 cases/Monte Carlo sampling|peaks/Peak and budget/Vary timing and technology|fan/China TIMES/Compare optimized pathways",
        "Hold the peak year fixed and compare the outcomes",
        "Technology choices remain open",
        "2050 outcome ranges among cases peaking in 2025 • Shares use different denominators",
        "100|End-use electrification/45,62|Renewable primary energy/47,78",
        "Test which decisions hold up across scenarios",
        "wind solar battery",
    ),
    "EST2021": Story(
        "How far must captured CO₂ travel?",
        "coal/Power plants/China TIMES capture levels|pipe/Pipeline layout/Distance and terrain limits|sink/Storage sites/ChinaCCUS DSS matching",
        "Match plants and storage under three deployment levels",
        "Higher capture needs a wider network",
        "Annual capture and approximate total pipeline length • Three separate scenarios",
        "40000|0.4 Gt CO₂/yr/5100|1.1 Gt CO₂/yr/18000|1.7 Gt CO₂/yr/37000",
        "Check local routes before committing to a network",
        "coal sink pipe",
    ),
    "ICAE2020": Story(
        "When should the grid charge its batteries?",
        "car/Overnight charging/Higher demand from EVs|solar/Daytime solar/Lower midday net load|battery/Grid storage/Dispatch in China TIMES",
        "Track net load as solar and EV use grow",
        "The charging window reverses",
        "Representative periods in the model • Orderly EV charging without vehicle-to-grid supply",
        "cycle",
        "Update the load profile before sizing storage",
        "solar battery car",
    ),
    "AE2020": Story(
        "How likely is a spike in tomorrow’s load?",
        "quant/Load quantiles/Discrete forecast points|density/Kernel smoothing/One density per forecast|mix/Weighted ensemble/Optimize forecast weights",
        "Turn separate quantiles into a full load distribution",
        "A better forecast of the whole distribution",
        "Improvement in continuous ranked probability score over the best individual model",
        "3|Guangdong/1.54|ISO New England/2.9",
        "Use the probability of high load to plan reserves",
        "city mix grid",
    ),
    "EFC2022": Story(
        "Which end uses can switch to electricity?",
        "city/Buildings/Heating and appliances|steel/Industry/Process heat and production|car/Passenger travel/Electric mobility",
        "Compare end uses across seven energy models",
        "Buildings electrify furthest",
        "Approximate electricity share of each sector’s energy use in 2060 • Model synthesis",
        "100|Buildings/80|Industry/65|Passenger travel/60",
        "Plan clean supply alongside new electric demand",
        "wind grid city",
    ),
    "THESIS2024": Story(
        "What else changes on the way to net zero?",
        "load/Energy operations/Subannual flexibility|farm/Land and food/Crop competition|water/Water and air/Withdrawals and pollution",
        "Combine linked models with Monte Carlo analysis",
        "Power plants withdraw less water",
        "Modeled change in 2060 relative to each category’s own 2019 water withdrawals",
        "100|Total withdrawals/-28|Power sector/-78",
        "Test early action together with food and air policies",
        "solar farm city",
    ),
    "NCC2027": Story(
        "Same carbon budget. Does timing matter?",
        "peaks/400 Gt CO₂ budget/Vary the pace of mitigation|samples/432 GCAM pathways/350 uniform + 82 adaptive|fan/24 indicators/Rank outcomes across 12 SDGs",
        "Use development outcomes to guide the search",
        "Timing redistributes regional risks",
        "Strictly worst outcomes across 640 region–indicator comparisons • Lower counts rank better",
        "640|Multi-Balanced/18|Carbon-tax benchmark/235",
        "Check local water and food pressures before choosing",
        "farm water city",
    ),
}
