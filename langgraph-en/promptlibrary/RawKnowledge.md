# Wastewater Treatment Plant (WWTP) Domain Knowledge

## 1. Process Overview
The most commonly used core processes in WWTPs, their descriptions and abbreviations are as follows:

### Activated Sludge Mainstream Nitrogen and Phosphorus Removal Processes
- **A²/O (Anaerobic-Anoxic-Oxic, AAO)**: Anaerobic-Anoxic-Oxic Process (AAO), the most mainstream activated-sludge variant that balances nitrogen and phosphorus removal, typically equipped with a secondary clarifier and sludge return system.
- **Modified A²/O (Modified A²/O, M-AAO)**: based on AAO, adjusts the anaerobic/anoxic/oxic volume ratio or adds a pre-anoxic zone to enhance nitrogen or phosphorus removal, suitable for scenarios with insufficient influent carbon source.
- **UCT (University of Cape Town, UCT)**: University of Cape Town Process (UCT), routes the external return sludge to the anoxic tank first instead of the anaerobic tank, avoiding nitrate interference with anaerobic phosphorus release, suitable for scenarios with limited influent carbon source and high requirements for both nitrogen and phosphorus removal.
- **Modified Bardenpho (Modified Bardenpho, MB)**: Modified Bardenpho Process (MBP), sets up two-stage anoxic-oxic sections (front anoxic/oxic + rear anoxic/oxic), strengthening endogenous denitrification with higher total nitrogen removal.
- **AO (Anaerobic-Oxic, AO)**: Anaerobic-Oxic Process (AO), enters the oxic section for phosphorus uptake immediately after phosphorus release in the anaerobic section, with no anoxic section; simple structure and low investment, suitable for scenarios mainly focused on phosphorus removal with low requirements on total nitrogen.
- **Inverted A²/O (Inverted A²/O, I-AAO)**: places the anoxic tank before the anaerobic tank, prioritizing the carbon-source needs of denitrification, suitable for scenarios with low influent C/N ratio.

### Sequencing Batch and Alternating Operation Processes
- **SBR (Sequencing Batch Reactor, SBR)**: Sequencing Batch Reactor Activated Sludge Process (SBR-ASP), completes the five stages of fill, react, settle, decant, and idle in temporal sequence within the same reaction tank, saving land but with high automation requirements.
- **CASS (Cyclic Activated Sludge System, CASS)**: Cyclic Activated Sludge System (CASS), a variant of SBR, suppresses filamentous bulking with a biological selector, runs stably, suitable for small and medium WWTPs.
- **UNITANK**: UNITANK Process, consists of three rectangular tanks in series, achieving continuous operation of fill, react, settle, and effluent via valve switching, with a compact structure.

### Oxidation Ditch and Extended Aeration Processes
- **Oxidation Ditch (OD)**: Oxidation Ditch Process (OD), the flow pattern lies between completely mixed and plug flow, oxygen is supplied via aeration brushes or discs, simple to operate and manage, suitable for small and medium WWTPs.
- **Carrousel Oxidation Ditch (COD)**: Carrousel Oxidation Ditch Process (CODP), uses vertical surface aerators with deeper ditches, higher oxygen transfer efficiency, and can integrate anaerobic/anoxic zones to achieve nitrogen and phosphorus removal.
- **Orbal Oxidation Ditch (OOD)**: Orbal Oxidation Ditch Process (OODP), composed of concentric multi-channel ditches; outer channel is low-DO, inner channel is high-DO, naturally forming anoxic/oxic zoning with good nitrogen removal.

### Biofilm and Hybrid Processes
- **BAF (Biological Aerated Filter, BAF)**: Biological Aerated Filter (BAF), combines biological oxidation and filtration in one, with high biomass and small footprint, commonly used in tertiary or advanced treatment.
- **MBBR (Moving Bed Biofilm Reactor, MBBR)**: Moving Bed Biofilm Reactor (MBBR), suspended carriers are added in the tank to allow microbial attached growth, suitable as a reinforcement biological section in upgrade retrofits.
- **Biological Contact Oxidation (BCO)**: Biological Contact Oxidation Process (BCOP), packs media in the tank on which microbes form a biofilm, combining features of activated sludge and biofilm processes, with strong shock resistance.
- **IFAS (Integrated Fixed-film Activated Sludge, IFAS)**: Integrated Fixed-film Activated Sludge Process (IFAS-ASP), has both suspended activated sludge and attached biofilm in the same tank, significantly increasing biomass without enlarging the tank.

### Membrane Separation and Advanced Treatment Processes
- **MBR (Membrane Bioreactor, MBR)**: Membrane Bioreactor (MBR), uses microfiltration/ultrafiltration membrane modules to replace the secondary clarifier for solid-liquid separation, effluent SS approaches zero, small footprint, commonly used for high-grade discharge or water reuse.
- **Denitrification Filter (DNF)**: Denitrification Deep Bed Filter (DNDBF), uses attached biofilm in the filter media layer for denitrification, with both filtration and denitrification functions, commonly used in advanced treatment upgrade.

### Anaerobic Treatment and Sludge Processing Processes
- **UASB (Upflow Anaerobic Sludge Blanket, UASB)**: Upflow Anaerobic Sludge Blanket Reactor (UASBR), uses granular sludge to degrade high-concentration organics under anaerobic conditions and produce biogas, suitable for high-strength organic wastewater (such as industrial wastewater or anaerobic digestion supernatant).
- **Anaerobic Digestion (AD)**: Anaerobic Digestion Process (ADP), decomposes organics in excess sludge into biogas and stabilized sludge in a closed reactor, the core unit of sludge reduction and energy recovery.
- **Sludge Thickening (ST)**: Sludge Thickening Process (STP), reduces sludge moisture content via gravity, dissolved air flotation, or centrifugation, easing the subsequent processing load.
- **Sludge Dewatering (SDW)**: Sludge Dewatering Process (SDWP), reduces sludge moisture content to 60%–80% via belt filter press, plate-and-frame filter press, or centrifugal dewatering, facilitating transport and disposal.

## 2. Key Water-Intake Structures
From influent to effluent, the structures, equipment, and functional units of a WWTP in process order are:

### Pretreatment Section
- **Influent (INF)**: the main inlet of raw wastewater into the plant, usually equipped with online instruments to monitor flow and quality.
- **Coarse Screen (CS)**: intercepts large floating debris, plastic bags, and twigs, protecting downstream pumps and pipes.
- **Inlet Pump Station (IPS) / Lifting Pump Station (LPS)**: lifts the wastewater level to meet the hydraulic head requirements of downstream units; typically equipped with multiple submersible pumps (SP) for redundancy.
- **Fine Screen (FS)**: further removes smaller floating debris and fibrous material, reducing wear on downstream equipment; common forms include Rotary Drum Screen (RDS) and Step Screen (SS).
- **Grit Chamber (GC)**: removes inorganic grit, preventing wear on pipes and equipment; common forms include Vortex Grit Chamber (VGC), Aerated Grit Chamber (AGC), and Grit Trap (GT).
- **Equalization Tank (ET) / Balancing Tank (BT)**: equalizes influent flow and quality, smoothing peak load impacts and ensuring stable operation of the downstream biochemical system; particularly important when industrial wastewater accounts for a high share.
- **Primary Sedimentation Tank (PST) / Primary Clarifier (PC)**: removes part of the suspended solids (SS) and organics (BOD/COD) by gravity sedimentation, reducing the biochemical tank load; some enhanced nitrogen and phosphorus removal processes may omit it to retain carbon source.
- **Distribution Chamber (DC)**: evenly distributes the incoming flow to downstream parallel treatment units, ensuring balanced load.

### Biochemical Treatment Section
- **External Carbon Source Dosing (ECSD)**: doses external carbon sources (External Carbon Source, ECS) such as sodium acetate or methanol at the front of the biochemical tank to supplement the carbon source needed for denitrification and improve nitrogen removal.
- **Chemical Phosphorus Removal Dosing (CPRD)**: doses aluminum salts (such as PAC / Polyaluminum Chloride) or iron salts (such as PFS / Polyferric Sulfate) for chemical phosphorus removal, supplementing biological phosphorus removal or as emergency backup.
- **Anaerobic Tank (AT / ANA)**: creates an anaerobic environment (DO<0.2 mg/L) for phosphorus-accumulating organisms (PAOs), promoting phosphorus release and carbon-source uptake, the key unit of biological phosphorus removal.
- **Anoxic Tank (AXT / ANO)**: under conditions without sufficient dissolved oxygen (DO 0.2–0.5 mg/L), performs denitrification, reducing nitrate nitrogen to nitrogen gas to achieve nitrogen removal.
- **Oxic Tank (OT / OX / Aeration Tank, AeT)**: under aerobic conditions (DO 2–4 mg/L), completes organic matter degradation, nitrification, and excess phosphorus uptake by PAOs.
- **Aeration System (AS)**: supplies air or pure oxygen to the oxic tank, maintaining DO; core equipment includes Blower (BL), Fine Bubble Diffuser (FBD), Surface Aerator (SAe), and Rotor Brush Aerator (RBA).
- **Internal Recirculation (IR) / Nitrate Recirculation (NR)**: returns the nitrified liquor at the end of the oxic tank to the front of the anoxic tank to provide nitrate nitrogen for denitrification; the recirculation ratio is generally 100%–400%.
- **External Recirculation / Return Activated Sludge (RAS)**: returns excess activated sludge from the bottom of the secondary clarifier or MBR tank to the front of the anaerobic or anoxic tank, maintaining microbial concentration in the biochemical tanks; the return ratio is generally 50%–100%.

### Solid-Liquid Separation and Advanced Treatment Section
- **MBR Tank (Membrane Bioreactor Tank, MBRT)**: uses membrane modules (Membrane Module, MM) instead of a traditional secondary clarifier for solid-liquid separation, with high effluent quality and small footprint, commonly used for high-grade discharge or water reuse.
- **Secondary Sedimentation Tank (SST) / Secondary Clarifier (SC)**: achieves solid-liquid separation by gravity sedimentation; clarified water enters the disinfection unit; part of the sludge is returned to the front of the biochemical tank, part is wasted as excess sludge. Can be omitted when MBR is used.
- **High-Density Clarifier (HDC) / Densadeg**: achieves fast solid-liquid separation by dosing coagulants and flocculants in a high-efficiency sedimentation zone, commonly used for chemical phosphorus removal or advanced treatment upgrade.
- **Denitrification Filter (DNF)**: uses quartz sand or ceramic pellets as filter media; the attached biofilm in the media layer performs denitrification, with both filtration and denitrification functions, commonly used in tertiary treatment.
- **Biological Aerated Filter (BAF)**: combines biological oxidation and filtration in one, with high biomass and small footprint, commonly used in advanced treatment to remove residual COD, ammonia nitrogen, and SS.

### Disinfection and Effluent Section
- **Disinfection Tank (DT) / Chlorine Contact Tank (CCT) / UV Disinfection Channel (UVDC)**: kills pathogenic microbes in the effluent; common methods include UV Disinfection (UVD), Chlorination (CL), and Sodium Hypochlorite Disinfection (SHD).
- **Effluent (EFF)**: the final water body meeting discharge standards after treatment; key indicators such as effluent total phosphorus (TP) and total nitrogen (TN) are monitored here.
- **Effluent Pump Station (EPS)**: when the receiving water body is higher than the plant's effluent level, effluent pumps lift the treated water for discharge.
- **Effluent Discharge (ED)**: discharged after metering by a Parshall Flume (PF), Electromagnetic Flowmeter (EMF), or ultrasonic flowmeter.

### Sludge Processing Section
- **Sludge Thickener (ST)**: reduces sludge moisture content via Gravity Thickener (GT), Dissolved Air Flotation Thickener (DAFT), or Drum Thickener (DT), reducing the subsequent processing load.
- **Anaerobic Digester (ADG)**: decomposes organics in excess sludge into Biogas (BG) and stabilized sludge in a closed reactor, achieving sludge reduction and energy recovery.
- **Gas Holder / Biogas Treatment (GH / BGT)**: collects biogas produced by anaerobic digestion; after Desulfurization (DS) and dewatering, it can be used in a biogas boiler or for Combined Heat and Power (CHP).
- **Sludge Dewatering House (SDH)**: reduces sludge moisture content to 60%–80% via Belt Filter Press (BFP), Filter Press (FP), or Centrifuge (CEN), facilitating transport and disposal.
- **Sludge Storage (SS)**: temporarily stores dewatered sludge while awaiting transport to landfill or resource utilization (such as incineration, building materials, composting).

### Auxiliary Facilities
- **Chemical Dosing Room (CDR)**: stores and prepares various chemicals, including phosphorus-removal agents, carbon sources, acid/base regulators, and disinfectants.
- **Blower Station (BS)**: centrally houses blowers and the accompanying air filter, providing stable air for the biochemical tank aeration system.
- **Online Monitoring Station (OMS)**: houses online instruments for COD, ammonia nitrogen, total phosphorus, total nitrogen, pH, flow, etc., providing real-time monitoring of influent/effluent quality and process status.
- **Central Control Room (CCR)**: the operation dispatch center of the WWTP, integrating a SCADA system for remote monitoring and automated control of all plant equipment.
- **Emergency Tank (EmT)**: temporarily stores out-of-spec wastewater when influent quality is severely off-spec or equipment fails, preventing shocks to the biochemical system or direct environmental discharge.

## 3. Key Parameter Meanings

### Water Quality Parameters
- **COD (Chemical Oxygen Demand)**: chemical oxygen demand, reflects organic matter concentration in the water body. Influent COD represents raw water organic load; effluent COD is one of the core indicators for compliant discharge; the ratio with BOD (B/C ratio) indicates biodegradability.
- **BOD (Biochemical Oxygen Demand)**: biochemical oxygen demand, reflects the amount of microbially degradable organics; BOD₅ is the five-day biochemical oxygen demand, a core indicator of biodegradability; B/C > 0.3 is generally considered good biodegradability.
- **TN (Total Nitrogen)**: total nitrogen, the sum of organic nitrogen (Org-N), ammonia nitrogen (NH₃-N), nitrite nitrogen (NO₂⁻-N), and nitrate nitrogen (NO₃⁻-N), a key indicator of nitrogen removal performance.
- **AN / NH₃-N (Ammonia Nitrogen)**: ammonia nitrogen, the direct substrate of nitrification, and an important control item for effluent compliance; high ammonia is toxic to aquatic life.
- **NO₃⁻-N (Nitrate Nitrogen)**: nitrate nitrogen, the product of nitrification and substrate of denitrification, also an important component of total nitrogen.
- **NO₂⁻-N (Nitrite Nitrogen)**: nitrite nitrogen, an intermediate product of nitrification; under stable operation it should remain at very low concentration; long-term accumulation may indicate abnormal nitrification or insufficient DO.
- **TP (Total Phosphorus)**: total phosphorus, influenced by influent phosphorus load, biological phosphorus-removal efficiency, and chemical phosphorus-removal dosing; typical discharge limit 0.3–1.0 mg/L.
- **PO₄³⁻-P (Orthophosphate / Reactive Phosphorus)**: orthophosphate (dissolved reactive phosphorus), the phosphorus form directly acted upon by biological and chemical phosphorus removal; its concentration change can quickly reflect the operating state of phosphorus-removal processes.
- **SS (Suspended Solids)**: suspended solids, reflects non-filterable particulate content in water; high influent SS increases the load on the primary clarifier and biochemical tanks; effluent SS is an important indicator of appearance and compliance.
- **VSS / MLVSS (Volatile Suspended Solids / Mixed Liquor Volatile Suspended Solids)**: volatile suspended solids, reflects the organic fraction in the sludge; the MLVSS/MLSS ratio is generally 0.65–0.80, used to assess sludge activity and mineralization degree.
- **TOC (Total Organic Carbon)**: total organic carbon, expresses total organic content by carbon content, independent of specific organic species, often used together with COD to assess organic removal efficiency.
- **pH**: acidity/alkalinity, the suitable range is 6.5–8.5; large deviations inhibit nitrifiers and PAOs; nitrification consumes alkalinity and lowers pH, so buffer capacity is important.
- **Alk (Alkalinity)**: alkalinity, reflects the buffer capacity against acidification; nitrification of each 1 mg NH₃-N consumes about 7.14 mg CaCO₃ alkalinity; insufficient alkalinity causes pH crashes and nitrification collapse.
- **C/N (Carbon to Nitrogen Ratio)**: carbon-to-nitrogen ratio, affects denitrification efficiency; the suitable range is 4–6; when C/N is too low, external carbon source must be dosed.
- **C/P (Carbon to Phosphorus Ratio)**: carbon-to-phosphorus ratio, affects biological phosphorus-removal efficiency; generally BOD₅/TP > 17–20 indicates good biological phosphorus removal.
- **EC (Electrical Conductivity)**: electrical conductivity, reflects total ionic content, can indicate industrial wastewater mixing, salinity shocks, or dilution/concentration state.
- **Turbidity (Turb)**: turbidity, reflects water cloudiness, related to SS and colloidal particles, an important reference for effluent appearance and membrane fouling risk.
- **Color**: color, reflects dissolved colored substances; industrial wastewater or recalcitrant organics may increase color, affecting effluent appearance and disinfection efficiency.
- **O&G (Oil and Grease)**: oil and grease, mainly from food-service and industrial wastewater, forms an oil film on the water surface obstructing oxygen transfer; must be removed in pretreatment.

### Environmental and Operational Parameters
- **F / Q (Flow / Flow Rate)**: flow rate, affects hydraulic retention time (HRT) and surface load of each treatment unit; sudden flow changes can shock the biochemical system stability.
- **T (Temperature)**: temperature, significantly affects microbial metabolic rate; low temperature (<15°C) noticeably reduces nitrification and biological phosphorus-removal efficiency; high temperature (>35°C) may cause microbial activity decline.
- **DO (Dissolved Oxygen)**: dissolved oxygen. The anaerobic section should maintain <0.2 mg/L for phosphorus release; the anoxic section 0.2–0.5 mg/L for denitrification; the oxic section 2–4 mg/L for nitrification.
- **MLSS (Mixed Liquor Suspended Solids)**: mixed liquor suspended solids, reflects total activated sludge in the biochemical tank, directly affecting pollutant removal capacity and sludge age (SRT).
- **MLVSS (Mixed Liquor Volatile Suspended Solids)**: mixed liquor volatile suspended solids, reflects the organic biomass within the activated sludge, a more accurate biomass indicator than MLSS.
- **SV (Sludge Volume)**: sludge volume, the percentage of sludge volume in 1000 mL of mixed liquor after 30 min of settling (SV₃₀), reflects sludge settleability and concentration.
- **SVI (Sludge Volume Index)**: sludge volume index, the ratio of SV₃₀ to MLSS (unit: mL/g); normal range 50–150 mL/g; SVI > 200 mL/g suggests possible sludge bulking.
- **SRT (Sludge Retention Time / Sludge Age)**: sludge retention time, the average residence time of sludge in the system; long SRT favors nitrifier enrichment but may cause sludge aging; short SRT favors phosphorus removal but with insufficient nitrification.
- **HRT (Hydraulic Retention Time)**: hydraulic retention time, the average residence time of wastewater in a treatment unit; too short reduces removal efficiency, too long may cause anaerobic phosphorus release.
- **F/M (Food to Microorganism Ratio)**: food-to-microbe ratio, i.e., sludge loading rate (SLR), unit kg BOD₅/(kg MLSS·d); too low causes sludge starvation and aging, too high reduces removal and causes bulking.
- **VLR (Volumetric Loading Rate)**: volumetric load, unit kg BOD₅/(m³·d) or kg COD/(m³·d), reflects treatment capacity per unit tank volume, a core parameter for process design and operation scheduling.
- **IR Ratio (Internal Recirculation Ratio)**: internal recirculation ratio, ratio of the flow returning from the oxic tank end to the anoxic tank to the influent flow, generally 100%–400%, determining the amount of nitrate nitrogen available for denitrification.
- **RAS Ratio (Return Activated Sludge Ratio)**: external recirculation ratio (sludge return ratio), ratio of the sludge flow returning from the secondary clarifier or MBR tank to the front of the biochemical tank to the influent flow, generally 50%–100%, maintaining biochemical tank MLSS.
- **WAS (Waste Activated Sludge)**: excess activated sludge wasting rate; by controlling waste sludge volume, SRT and MLSS are adjusted; under-wasting causes excessive SRT and sludge aging, over-wasting causes insufficient biomass.
- **AFR (Air Flow Rate)**: aeration rate, unit m³/h or m³/min, directly affects DO and oxygen transfer efficiency in the oxic tank; too high wastes energy and shears flocs, too low causes insufficient DO and nitrification inhibition.
- **SAE (Standard Aeration Efficiency)**: standard aeration efficiency, reflects the oxygen supply efficiency of the aeration system, related to aerator type, water depth, and water quality, a key indicator for energy saving.
- **ORP (Oxidation Reduction Potential)**: oxidation-reduction potential, indirectly reflects the oxidizing/reducing environment in the tank, can be used to judge anaerobic (ORP < -200 mV), anoxic (-200 to +50 mV), or oxic (> +50 mV) conditions in real time.
- **BP (Biogas Production)**: biogas production, the gas yield of the anaerobic digestion unit, reflects anaerobic degradation activity of sludge and energy recovery potential.
- **Power / Energy Consumption (P / E)**: power / energy consumption, a core component of WWTP operating cost; the aeration system typically accounts for 50%–70% of the plant's electricity consumption.
