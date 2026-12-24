"""Open-world subject library and source-grounded visual intent resolver.

The engine cannot contain a separate hand-authored page for every subject in
the world.  This library provides a broad, extensible taxonomy plus the
capabilities and visual grammars needed to compose a new scene from the
engine's tested primitives.  Unknown subjects intentionally fall back to a
neutral profile instead of being guessed into the wrong tool or domain.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
import re
from typing import Any


@dataclass(frozen=True)
class SubjectProfile:
    id: str
    name: str
    family: str
    keywords: tuple[str, ...] = ()
    visual_grammars: tuple[str, ...] = ("explanation_card", "concept_map", "process_flow")
    tools: tuple[str, ...] = ("board",)
    icon_family: str = "general"
    capabilities: tuple[str, ...] = (
        "source_grounding",
        "narration_cues",
        "adaptive_scaffolding",
    )
    safety: str = "standard"
    parent: str = "general"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        for key in ("keywords", "visual_grammars", "tools", "capabilities"):
            data[key] = list(data[key])
        return data


def _profile(
    subject_id: str,
    name: str,
    family: str,
    keywords: str,
    grammars: str,
    tools: str,
    icon_family: str,
    capabilities: str = "source_grounding narration_cues adaptive_scaffolding",
    *,
    safety: str = "standard",
    parent: str = "general",
) -> SubjectProfile:
    return SubjectProfile(
        id=subject_id,
        name=name,
        family=family,
        keywords=tuple(keywords.split()),
        visual_grammars=tuple(grammars.split()),
        tools=tuple(tools.split()),
        icon_family=icon_family,
        capabilities=tuple(capabilities.split()),
        safety=safety,
        parent=parent,
    )


SUBJECTS: dict[str, SubjectProfile] = {
    "general": _profile(
        "general", "General subject", "general", "",
        "explanation_card concept_map process_flow comparison timeline",
        "board text", "general",
    ),
    "mathematics": _profile(
        "mathematics", "Mathematics", "stem",
        r"math mathematics algebra calculus geometry trigonometry equation theorem proof derivative differentiate integral limit vector matrix function formula sigma infinity fraction plot axis",
        "equation_steps graph geometry proof_board number_line concept_map",
        "equation_board graph_plotter geometry_board proof_board", "math",
        "source_grounding symbolic_validation equation_layout graph_plotting misconception_detection adaptive_scaffolding",
        parent="stem",
    ),
    "statistics": _profile(
        "statistics", "Statistics and probability", "stem",
        r"statistics probability distribution mean median mode variance standard_deviation regression confidence_interval hypothesis sample space bayes",
        "distribution_plot probability_tree data_table scatter_plot process_flow",
        "data_table graph_plotter probability_board", "statistics",
        "source_grounding symbolic_validation numeric_validation graph_plotting uncertainty_explanation adaptive_scaffolding",
        parent="stem",
    ),
    "physics": _profile(
        "physics", "Physics", "stem",
        r"physics force motion velocity acceleration energy momentum gravity wave electromagnetism electric field circuit relativity quantum",
        "force_diagram graph simulation process_flow equation_steps",
        "equation_board graph_plotter simulation_board diagram_board", "physics",
        "source_grounding symbolic_validation unit_checking graph_plotting simulation adaptive_scaffolding",
        parent="stem",
    ),
    "chemistry": _profile(
        "chemistry", "Chemistry", "stem",
        r"chemistry atom molecule element periodic table reaction stoichiometry bond acid base pH oxidation reduction organic",
        "molecule_diagram reaction_sequence periodic_table equation_steps",
        "molecule_board periodic_table equation_board process_flow", "chemistry",
        "source_grounding symbolic_validation unit_checking reaction_balancing safety_context adaptive_scaffolding",
        parent="stem",
    ),
    "biology": _profile(
        "biology", "Biology and life science", "stem",
        r"biology cell gene dna rna protein enzyme organism ecology evolution anatomy physiology photosynthesis respiration",
        "labeled_diagram process_flow cycle timeline taxonomy",
        "diagram_board process_board timeline_board", "biology",
        "source_grounding labeled_diagrams process_sequences misconception_detection adaptive_scaffolding",
        parent="stem",
    ),
    "earth_science": _profile(
        "earth_science", "Earth and environmental science", "stem",
        r"geology earth climate weather rock mineral tectonic volcano earthquake ocean atmosphere erosion",
        "cycle diagram_map timeline cause_effect",
        "map_board process_board graph_plotter", "earth",
        parent="stem",
    ),
    "astronomy": _profile(
        "astronomy", "Astronomy and space science", "stem",
        r"astronomy space planet star galaxy orbit solar system universe telescope black hole",
        "orbit_diagram scale_diagram timeline comparison",
        "diagram_board timeline_board graph_plotter", "space",
        parent="stem",
    ),
    "medicine_health": _profile(
        "medicine_health", "Medicine and health", "health",
        r"medicine medical health anatomy disease diagnosis symptom treatment clinical patient anatomy physiology",
        "labeled_diagram decision_tree process_flow comparison",
        "anatomy_board decision_board text", "health",
        "source_grounding uncertainty_explanation safety_context adaptive_scaffolding",
        safety="high_stakes",
        parent="health",
    ),
    "engineering": _profile(
        "engineering", "Engineering", "stem",
        r"engineering system design mechanics electrical mechanical civil structural circuit sensor control specification",
        "system_diagram block_diagram process_flow graph_plotter comparison",
        "diagram_board graph_plotter equation_board", "engineering",
        parent="stem",
    ),
    "computer_science": _profile(
        "computer_science", "Computer science", "technology",
        r"computer science algorithm data structure complexity recursion graph tree compiler operating system networking",
        "algorithm_trace tree_diagram graph_diagram process_flow pseudocode",
        "code_editor terminal diagram_board", "computer",
        "source_grounding code_trace complexity_reasoning adaptive_scaffolding",
        parent="technology",
    ),
    "web_frontend": _profile(
        "web_frontend", "Web and front-end development", "technology",
        r"html css webpage browser dom frontend front_end responsive flexbox grid accessibility semantic markup",
        "editor_browser dom_tree layout_overlay process_flow",
        "code_editor browser file_explorer devtools", "web",
        "source_grounding code_execution ui_preview browser_state adaptive_scaffolding",
        parent="technology",
    ),
    "javascript": _profile(
        "javascript", "JavaScript and client programming", "technology",
        r"javascript js typescript variable function promise async await event listener array object npm node",
        "code_trace console_output event_flow state_machine",
        "code_editor terminal browser devtools", "javascript",
        "source_grounding code_execution console_output adaptive_scaffolding",
        parent="technology",
    ),
    "python": _profile(
        "python", "Python programming", "technology",
        r"python py pip venv pytest django flask pandas numpy indentation list tuple dictionary class def",
        "code_trace terminal_output data_table algorithm_trace",
        "code_editor terminal file_explorer test_runner", "python",
        "source_grounding code_execution test_execution adaptive_scaffolding",
        parent="technology",
    ),
    "backend_api": _profile(
        "backend_api", "Backend and APIs", "technology",
        r"backend api endpoint http request response server route rest graphql json curl authentication middleware",
        "request_response sequence_diagram state_flow architecture",
        "code_editor api_client terminal browser", "api",
        "source_grounding request_simulation response_validation adaptive_scaffolding",
        parent="technology",
    ),
    "databases_sql": _profile(
        "databases_sql", "Databases and SQL", "technology",
        r"database sql select from where join table schema primary_key foreign_key index query transaction normalization",
        "query_result schema_diagram table_comparison execution_plan",
        "sql_editor result_grid schema_panel", "database",
        "source_grounding query_validation data_table adaptive_scaffolding",
        parent="technology",
    ),
    "devops_cloud": _profile(
        "devops_cloud", "DevOps and cloud operations", "technology",
        r"devops docker kubernetes container deployment pipeline ci cd cloud hosting server deploy environment",
        "pipeline state_flow architecture process_flow",
        "terminal pipeline_board architecture_board", "devops",
        parent="technology",
    ),
    "cybersecurity": _profile(
        "cybersecurity", "Cybersecurity", "technology",
        r"security cybersecurity authentication authorization encryption vulnerability threat attack owasp password token tls https",
        "threat_map request_flow permission_matrix before_after",
        "browser terminal threat_board", "security",
        "source_grounding safety_context threat_model adaptive_scaffolding",
        safety="high_stakes",
        parent="technology",
    ),
    "ai_machine_learning": _profile(
        "ai_machine_learning", "AI and machine learning", "technology",
        r"artificial intelligence ai machine learning neural network model training inference dataset feature embedding prompt transformer",
        "data_flow model_pipeline architecture graph_plotter",
        "code_editor data_table pipeline_board", "ai",
        parent="technology",
    ),
    "data_science": _profile(
        "data_science", "Data science", "technology",
        r"data science dataframe visualization regression classification feature dataset pandas numpy analysis",
        "data_table scatter_plot distribution_plot pipeline",
        "code_editor notebook data_table graph_plotter", "data",
        parent="technology",
    ),
    "software_testing": _profile(
        "software_testing", "Software testing and engineering practice", "technology",
        r"testing test unit integration regression pytest jest assertion fixture coverage ci refactor debugging",
        "test_runner failure_trace before_after checklist",
        "code_editor test_runner terminal", "testing",
        parent="technology",
    ),
    "economics": _profile(
        "economics", "Economics", "social_science",
        r"economics supply demand market inflation unemployment gdp fiscal monetary elasticity trade",
        "supply_demand_graph cause_effect comparison timeline",
        "graph_plotter data_table concept_board", "economics",
        parent="social_science",
    ),
    "finance_accounting": _profile(
        "finance_accounting", "Finance and accounting", "business",
        r"finance accounting revenue expense balance sheet cash flow asset liability equity interest investment budget",
        "ledger_table flow_diagram comparison timeline",
        "data_table equation_board flow_board", "finance",
        "source_grounding numeric_validation safety_context adaptive_scaffolding",
        safety="high_stakes",
        parent="business",
    ),
    "business_management": _profile(
        "business_management", "Business and management", "business",
        r"business management strategy leadership marketing operations organization project stakeholder customer",
        "process_flow decision_tree comparison canvas",
        "board process_board comparison_board", "business",
        parent="business",
    ),
    "law": _profile(
        "law", "Law and legal studies", "social_science",
        r"law legal statute regulation contract court rights liability precedent evidence jurisdiction",
        "case_tree timeline comparison decision_tree",
        "document_board timeline_board decision_board", "law",
        "source_grounding uncertainty_explanation safety_context adaptive_scaffolding",
        safety="high_stakes",
        parent="social_science",
    ),
    "civics_politics": _profile(
        "civics_politics", "Civics and politics", "social_science",
        r"civics politics government democracy constitution election parliament policy public administration",
        "institution_map process_flow timeline comparison",
        "timeline_board map_board comparison_board", "civics",
        parent="social_science",
    ),
    "history": _profile(
        "history", "History", "humanities",
        r"history historical empire civilization war revolution century ancient medieval modern chronology",
        "timeline map_board cause_effect primary_source",
        "timeline_board map_board document_board", "history",
        "source_grounding uncertainty_explanation adaptive_scaffolding",
        parent="humanities",
    ),
    "geography": _profile(
        "geography", "Geography", "humanities",
        r"geography map region country population migration landscape climate location spatial",
        "map_overlay comparison timeline data_table",
        "map_board data_table graph_plotter", "geography",
        parent="humanities",
    ),
    "languages": _profile(
        "languages", "Languages and linguistics", "humanities",
        r"language grammar vocabulary pronunciation syntax phonetic translation verb noun sentence linguistic",
        "annotated_text transformation_table dialogue practice",
        "text_board audio_prompt comparison_board", "language",
        parent="humanities",
    ),
    "literature": _profile(
        "literature", "Literature and reading", "humanities",
        r"literature novel poem poetry character theme metaphor narrative author passage",
        "annotated_text character_map timeline comparison",
        "document_board concept_map timeline_board", "literature",
        parent="humanities",
    ),
    "philosophy": _profile(
        "philosophy", "Philosophy and ethics", "humanities",
        r"philosophy ethics argument premise conclusion logic epistemology metaphysics morality philosopher",
        "argument_map comparison decision_tree proof_board",
        "argument_board document_board comparison_board", "philosophy",
        parent="humanities",
    ),
    "psychology": _profile(
        "psychology", "Psychology", "social_science",
        r"psychology cognition memory behavior emotion development perception experiment therapy",
        "process_flow comparison experiment_diagram case_map",
        "diagram_board comparison_board data_table", "psychology",
        "source_grounding uncertainty_explanation safety_context adaptive_scaffolding",
        parent="social_science",
    ),
    "sociology": _profile(
        "sociology", "Sociology", "social_science",
        r"sociology society culture social institution inequality community demographic identity",
        "network_map comparison timeline cause_effect",
        "map_board graph_plotter comparison_board", "sociology",
        parent="social_science",
    ),
    "education": _profile(
        "education", "Education and pedagogy", "social_science",
        r"education pedagogy teaching learning classroom curriculum assessment lesson instruction",
        "learning_cycle rubric_table process_flow",
        "board checklist timeline_board", "education",
        parent="social_science",
    ),
    "art_design": _profile(
        "art_design", "Art and design", "creative",
        r"art design composition color typography drawing painting sculpture visual hierarchy layout",
        "before_after moodboard annotated_example comparison",
        "canvas_board palette_board comparison_board", "art",
        parent="creative",
    ),
    "music": _profile(
        "music", "Music", "creative",
        r"music rhythm melody harmony chord scale tempo notation instrument composition",
        "notation_timeline waveform pattern_grid",
        "notation_board timeline_board audio_prompt", "music",
        parent="creative",
    ),
    "film_media": _profile(
        "film_media", "Film and media", "creative",
        r"film media camera shot scene editing storyboard screenplay frame sound production",
        "storyboard timeline shot_list comparison",
        "storyboard_board timeline_board media_board", "media",
        parent="creative",
    ),
    "sports": _profile(
        "sports", "Sports and physical training", "health",
        r"sport sports training exercise fitness movement technique athlete game conditioning",
        "movement_sequence annotated_diagram progression checklist",
        "diagram_board checklist timeline_board", "sports",
        "source_grounding safety_context adaptive_scaffolding",
        safety="health_context",
        parent="health",
    ),
    "cooking_food": _profile(
        "cooking_food", "Cooking and food science", "practical",
        r"cooking recipe kitchen ingredient bake boil fry temperature food nutrition",
        "recipe_steps process_flow before_after",
        "process_board checklist timer_board", "food",
        parent="practical",
    ),
    "agriculture_environment": _profile(
        "agriculture_environment", "Agriculture and environment", "practical",
        r"agriculture farming crop soil irrigation sustainability biodiversity conservation ecosystem",
        "cycle process_flow map_overlay cause_effect",
        "map_board process_board cycle_board", "environment",
        parent="practical",
    ),
    "trades_making": _profile(
        "trades_making", "Trades and practical making", "practical",
        r"carpentry plumbing welding electrical repair construction workshop tool measurement safety",
        "procedure_diagram checklist measurement before_after",
        "process_board checklist diagram_board", "tools",
        "source_grounding safety_context adaptive_scaffolding",
        safety="safety_context",
        parent="practical",
    ),
    "architecture": _profile(
        "architecture", "Architecture and the built environment", "creative",
        r"architecture building floorplan structure urban space construction blueprint",
        "floorplan_section before_after system_diagram",
        "diagram_board plan_board comparison_board", "architecture",
        parent="creative",
    ),
    "religion_spirituality": _profile(
        "religion_spirituality", "Religion and spirituality", "humanities",
        r"religion spirituality theology scripture faith ritual tradition belief",
        "timeline comparison annotated_text concept_map",
        "document_board timeline_board comparison_board", "spirituality",
        "source_grounding uncertainty_explanation adaptive_scaffolding",
        parent="humanities",
    ),
}

# Additional focused domains. These profiles share the proven scene grammars,
# while adding vocabulary and asset families so source routing can be precise.
# Pipe separated fields: id, name, family, keywords, grammars, tools, icon, parent.
_EXTENDED_SUBJECT_ROWS = r"""
arithmetic|Arithmetic|stem|arithmetic addition subtraction multiplication division decimal fraction ratio percent|equation_steps number_line comparison|equation_board number_line data_table|math|stem
algebra|Algebra|stem|algebra variable expression equation polynomial factor quadratic inequality|equation_steps graph_plotter proof_board|equation_board graph_plotter|math|stem
geometry|Geometry|stem|geometry angle triangle circle polygon perimeter area volume congruent similar|geometry_board proof_board comparison|geometry_board diagram_board|math|stem
calculus|Calculus|stem|calculus derivative integral limit differential tangent rate change|graph_plotter equation_steps geometry_board|graph_plotter equation_board|math|stem
trigonometry|Trigonometry|stem|trigonometry sine cosine tangent radians unit circle triangle|geometry_board graph_plotter equation_steps|geometry_board graph_plotter|math|stem
number_theory|Number theory|stem|prime divisibility integer factor multiple modular arithmetic|number_line proof_board comparison|equation_board number_line|math|stem
linear_algebra|Linear algebra|stem|matrix vector determinant eigenvalue linear transformation|geometry_board equation_steps graph_plotter|equation_board graph_plotter|math|stem
discrete_mathematics|Discrete mathematics|stem|discrete mathematics logic set combinatorics recursion graph theory|proof_board tree_diagram process_flow|proof_board diagram_board|math|stem
measurement|Measurement and units|stem|measurement unit conversion length mass time volume temperature scale|comparison data_table process_flow|measurement_board data_table|math|stem
mathematical_logic|Mathematical logic|stem|logic proposition truth table predicate implication quantifier|proof_board comparison decision_tree|proof_board data_table|math|stem
probability|Probability|stem|probability random event outcome sample space likelihood bayes|probability_tree distribution_plot comparison|probability_board graph_plotter|statistics|stem
data_visualization|Data visualization|technology|data visualization chart graph plot dashboard axis series|data_table scatter_plot distribution_plot|graph_plotter data_table|data|technology
classical_mechanics|Classical mechanics|stem|mechanics force torque momentum inertia projectile friction|force_diagram graph_plotter equation_steps|diagram_board equation_board|physics|stem
thermodynamics|Thermodynamics|stem|thermodynamics heat temperature entropy energy engine conduction convection|cycle diagram comparison graph_plotter|diagram_board graph_plotter|physics|stem
electromagnetism|Electromagnetism|stem|electromagnetism magnetic electric charge current voltage field induction|circuit_diagram field_map process_flow|diagram_board circuit_board|physics|stem
optics|Optics|stem|optics lens mirror refraction reflection focal light ray|ray_diagram comparison geometry_board|diagram_board geometry_board|physics|stem
acoustics|Acoustics|stem|acoustics sound frequency pitch amplitude resonance vibration|waveform graph_plotter comparison|graph_plotter waveform_board|physics|stem
quantum_physics|Quantum physics|stem|quantum physics photon wave particle probability orbital uncertainty|concept_map comparison timeline|diagram_board graph_plotter|physics|stem
electrical_engineering|Electrical engineering|stem|electrical engineering circuit voltage current resistor capacitor signal|circuit_diagram system_diagram process_flow|circuit_board diagram_board|engineering|stem
mechanical_engineering|Mechanical engineering|stem|mechanical engineering machine gear torque mechanism stress|system_diagram force_diagram comparison|diagram_board equation_board|engineering|stem
civil_engineering|Civil engineering|stem|civil engineering bridge foundation concrete structure load road|system_diagram blueprint comparison|plan_board diagram_board|engineering|stem
chemical_engineering|Chemical engineering|stem|chemical engineering reactor process separation distillation yield|process_flow system_diagram data_table|process_board data_table|chemistry|stem
robotics|Robotics|technology|robot robotics actuator sensor control automation feedback|system_diagram state_flow process_flow|diagram_board code_editor|technology|technology
electronics|Electronics|technology|electronics semiconductor diode transistor microcontroller component|circuit_diagram system_diagram comparison|circuit_board diagram_board|technology|technology
telecommunications|Telecommunications|technology|telecommunications signal antenna radio modulation transmission receiver|signal_flow network_map process_flow|diagram_board graph_plotter|technology|technology
computer_networking|Computer networking|technology|networking ethernet router switch packet ip address protocol|network_map request_response process_flow|network_board diagram_board|technology|technology
operating_systems|Operating systems|technology|operating system process thread memory kernel filesystem scheduling|state_flow architecture process_flow|diagram_board code_editor|computer|technology
web_accessibility|Web accessibility|technology|accessibility wcag semantic keyboard screen reader contrast aria|before_after annotated_example checklist|browser devtools checklist|web|technology
user_interface_design|User interface design|creative|interface ui ux usability wireframe prototype interaction navigation|annotated_example before_after comparison|canvas_board browser comparison_board|art|creative
information_architecture|Information architecture|technology|information architecture sitemap navigation taxonomy content structure|tree_diagram map_overlay concept_map|diagram_board browser|web|technology
mobile_development|Mobile app development|technology|mobile app android ios screen touch application|interface_states process_flow comparison|browser device_board code_editor|technology|technology
game_development|Game development|technology|game development gameplay engine collision level character|state_flow timeline process_flow|code_editor diagram_board|technology|technology
cloud_computing|Cloud computing|technology|cloud computing service infrastructure storage virtual machine|architecture process_flow comparison|architecture_board terminal|technology|technology
information_security|Information security|technology|information security privacy access control encryption authentication|threat_map permission_matrix process_flow|security_board diagram_board|security|technology
cryptography|Cryptography|technology|cryptography cipher encryption decryption key hash signature|process_flow comparison equation_steps|security_board equation_board|security|technology
machine_learning|Machine learning|technology|machine learning training feature label model prediction classification|model_pipeline data_flow comparison|data_table pipeline_board|ai|technology
robotics_programming|Robotics programming|technology|robot programming motion sensor loop actuator|code_trace state_flow system_diagram|code_editor diagram_board|technology|technology
biology_cell|Cell biology|stem|cell membrane organelle nucleus mitochondria cytoplasm|labeled_diagram process_flow comparison|diagram_board|biology|stem
genetics|Genetics|stem|genetics gene dna allele chromosome inheritance mutation|labeled_diagram family_tree process_flow|diagram_board timeline_board|biology|stem
microbiology|Microbiology|stem|microbiology bacteria virus fungus microbe culture|labeled_diagram comparison process_flow|diagram_board|biology|stem
botany|Botany and plants|stem|botany plant root stem leaf flower seed photosynthesis|labeled_diagram lifecycle cycle|diagram_board process_board|biology|stem
zoology|Zoology and animals|stem|zoology animal species habitat adaptation classification|taxonomy labeled_diagram map_overlay|diagram_board map_board|biology|stem
ecology|Ecology|stem|ecology ecosystem food web population biodiversity habitat|food_web cycle cause_effect|diagram_board map_board|environment|stem
human_anatomy|Human anatomy|health|anatomy organ skeleton muscle tissue body|labeled_diagram system_diagram comparison|anatomy_board|health|health
physiology|Physiology|health|physiology body system circulation respiration digestion|process_flow labeled_diagram cycle|anatomy_board process_board|health|health
neuroscience|Neuroscience|health|neuroscience brain neuron nerve synapse cognition|labeled_diagram signal_flow process_flow|anatomy_board diagram_board|health|health
immunology|Immunology|health|immune immunity antibody antigen vaccine pathogen|process_flow timeline comparison|diagram_board timeline_board|health|health
nutrition|Nutrition and dietetics|health|nutrition nutrient diet vitamin protein carbohydrate calorie|data_table comparison process_flow|data_table|health|health
nursing|Nursing|health|nursing care patient vital sign clinical assessment|check_and_feedback process_flow checklist|checklist decision_board|health|health
dentistry|Dentistry|health|dentistry tooth teeth gum enamel oral dental|labeled_diagram process_flow comparison|anatomy_board|health|health
public_health|Public health|health|public health population prevention epidemiology outbreak|map_overlay timeline data_table|map_board graph_plotter|health|health
pharmacology|Pharmacology|health|pharmacology medicine medication dose drug receptor|process_flow comparison timeline|diagram_board data_table|health|health
meteorology|Meteorology and weather|stem|meteorology weather forecast storm wind precipitation pressure|weather_map timeline data_table|map_board graph_plotter|earth|stem
climate_science|Climate science|stem|climate greenhouse carbon warming climate change temperature|cause_effect timeline graph_plotter|graph_plotter map_board|earth|stem
oceanography|Oceanography|stem|oceanography ocean current tide marine sea salinity|map_overlay cycle cross_section|map_board diagram_board|earth|stem
geology|Geology|stem|geology rock mineral strata fault fossil plate volcano|cross_section timeline labeled_diagram|diagram_board timeline_board|earth|stem
mineralogy|Mineralogy|stem|mineralogy mineral crystal hardness cleavage ore|comparison labeled_diagram data_table|diagram_board data_table|earth|stem
paleontology|Paleontology|stem|paleontology fossil dinosaur extinction prehistoric|timeline comparison labeled_diagram|timeline_board diagram_board|earth|stem
soil_science|Soil science|stem|soil horizon sediment texture nutrient erosion|cross_section process_flow comparison|diagram_board process_board|earth|stem
hydrology|Hydrology|stem|hydrology watershed groundwater river runoff water cycle|cycle map_overlay cross_section|map_board process_board|earth|stem
environmental_science|Environmental science|stem|environment environmental pollution conservation resource ecosystem impact|cause_effect map_overlay data_table|map_board graph_plotter|environment|stem
renewable_energy|Renewable energy|stem|renewable energy solar wind hydro geothermal turbine battery|system_diagram comparison process_flow|diagram_board data_table|environment|stem
astronautics|Astronautics|stem|astronautics spacecraft rocket launch propulsion orbit mission|timeline system_diagram process_flow|diagram_board timeline_board|space|stem
planetary_science|Planetary science|stem|planetary planet surface crater atmosphere moon orbit|comparison orbit_diagram labeled_diagram|diagram_board|space|stem
school_mathematics|School mathematics|education|school math classroom worksheet arithmetic lesson|equation_steps number_line check_and_feedback|board checklist|math|education
early_childhood|Early childhood education|education|early childhood preschool play phonics counting|sequence practice check_and_feedback|board checklist|education|education
primary_education|Primary education|education|primary school elementary reading writing arithmetic|process_flow annotated_text check_and_feedback|board checklist|education|education
secondary_education|Secondary education|education|secondary school high school curriculum examination|timeline concept_map check_and_feedback|board checklist|education|education
language_learning|Language learning|education|language learning vocabulary pronunciation conversation grammar|dialogue practice annotated_text|text_board audio_prompt|language|education
pedagogy|Pedagogy|education|pedagogy lesson planning assessment scaffolding teaching method|learning_cycle rubric_table process_flow|board checklist|education|education
marketing|Marketing|business|marketing brand audience campaign product customer research|process_flow comparison data_table|comparison_board data_table|business|business
entrepreneurship|Entrepreneurship|business|entrepreneur startup venture business model customer|canvas comparison process_flow|board comparison_board|business|business
project_management|Project management|business|project management scope milestone schedule risk task|timeline process_flow checklist|timeline_board checklist|business|business
logistics|Logistics and supply chain|business|logistics supply chain inventory warehouse shipping transport|process_flow map_overlay timeline|map_board process_board|business|business
accounting|Accounting|business|accounting ledger debit credit balance sheet transaction|ledger_table comparison data_table|data_table|finance|business
personal_finance|Personal finance|business|personal finance saving budget loan interest credit|data_table comparison process_flow|data_table equation_board|finance|business
law_criminal_justice|Criminal justice|social_science|criminal justice policing evidence procedure court|timeline decision_tree process_flow|decision_board timeline_board|law|social_science
anthropology|Anthropology|social_science|anthropology culture human society archaeology ethnography|timeline map_overlay comparison|map_board timeline_board|people|social_science
archaeology|Archaeology|humanities|archaeology artifact excavation site past civilization|timeline map_overlay labeled_diagram|map_board timeline_board|history|humanities
political_science|Political science|social_science|political science policy institutions power ideology state|comparison timeline concept_map|comparison_board timeline_board|civics|social_science
international_relations|International relations|social_science|international relations diplomacy treaty conflict global|map_overlay timeline comparison|map_board timeline_board|civics|social_science
linguistics|Linguistics|humanities|linguistics phonetics morphology syntax semantics language|annotated_text tree_diagram comparison|text_board diagram_board|language|humanities
creative_writing|Creative writing|humanities|creative writing plot character dialogue narrative poem|storyboard timeline annotated_text|document_board timeline_board|literature|humanities
visual_arts|Visual arts|creative|visual arts painting drawing sculpture illustration art|annotated_example comparison moodboard|canvas_board palette_board|art|creative
graphic_design|Graphic design|creative|graphic design typography logo layout color branding|before_after annotated_example comparison|canvas_board palette_board|art|creative
photography|Photography|creative|photography camera exposure aperture shutter lens composition|annotated_example comparison process_flow|media_board canvas_board|media|creative
theater|Theater and drama|creative|theater drama stage actor script performance|storyboard timeline annotated_text|storyboard_board timeline_board|media|creative
film_production|Film production|creative|film production directing cinematography editing shot|storyboard timeline shot_list|storyboard_board timeline_board|media|creative
music_theory|Music theory|creative|music theory note chord harmony rhythm scale interval|notation_timeline pattern_grid comparison|notation_board data_table|music|creative
instrument_studies|Musical instruments|creative|instrument piano guitar violin percussion keyboard|labeled_diagram comparison process_flow|diagram_board|music|creative
culinary_arts|Culinary arts|practical|culinary kitchen knife cooking recipe ingredient|recipe_steps process_flow checklist|process_board checklist|food|practical
baking|Baking and pastry|practical|baking pastry dough yeast oven temperature|recipe_steps process_flow timeline|process_board timer_board|food|practical
automotive|Automotive technology|practical|automotive vehicle engine brake tire mechanic maintenance|labeled_diagram procedure_diagram checklist|diagram_board checklist|tools|practical
woodworking|Woodworking|practical|woodworking timber saw joinery carpentry workshop|procedure_diagram measurement checklist|diagram_board checklist|tools|practical
plumbing|Plumbing|practical|plumbing pipe valve drain water fixture|system_diagram procedure_diagram checklist|diagram_board checklist|tools|practical
electrical_trades|Electrical trades|practical|electrical wiring outlet breaker electrician circuit safety|circuit_diagram procedure_diagram checklist|diagram_board checklist|tools|practical
construction|Construction|practical|construction building site material tool safety|procedure_diagram timeline checklist|diagram_board checklist|tools|practical
fashion_design|Fashion design|creative|fashion garment textile pattern sewing clothing|annotated_example process_flow comparison|canvas_board|art|creative
interior_design|Interior design|creative|interior design room furniture lighting spatial|floorplan_section comparison moodboard|plan_board canvas_board|art|creative
transportation|Transportation systems|technology|transportation transit traffic vehicle route mobility|map_overlay process_flow comparison|map_board diagram_board|technology|technology
energy_systems|Energy systems|stem|energy grid generation transmission storage power|system_diagram process_flow comparison|diagram_board graph_plotter|engineering|stem
materials_science|Materials science|stem|materials material metal polymer ceramic composite property|comparison data_table labeled_diagram|data_table diagram_board|engineering|stem
forensic_science|Forensic science|stem|forensic evidence trace fingerprint investigation laboratory|process_flow comparison timeline|diagram_board timeline_board|science|stem
"""

for _line in _EXTENDED_SUBJECT_ROWS.strip().splitlines():
    _sid, _name, _family, _keywords, _grammars, _tools, _icon, _parent = _line.split("|", 7)
    SUBJECTS[_sid] = _profile(
        _sid, _name, _family, _keywords, _grammars, _tools, _icon,
        parent=_parent,
    )
if len(SUBJECTS) < 100:
    raise RuntimeError(f"Subject library must cover at least 100 domains, found {len(SUBJECTS)}")


# Curriculum/source labels are stronger evidence than incidental words inside
# a lesson.  For example, L001 mentions HTTP while teaching web foundations,
# and L021 can mention HTML while teaching JavaScript variables.
TOPIC_HINTS: tuple[tuple[str, str], ...] = (
    (r"\bL001\b|how the web works", "web_frontend"),
    (r"\bL021\b|variables[,:]? types? (?:and|&) expressions", "javascript"),
)


# These are fallbacks only.  ``composition.select_icon`` first searches the
# scene wording, so a specific concept icon (for example, a microscope in a
# biology scene) still wins over this family-level icon.
SUBJECT_ICON_FALLBACKS: dict[str, str] = {
    "general": "book-open",
    "mathematics": "material/math-compass",
    "statistics": "chart-no-axes-column-increasing",
    "physics": "atom",
    "chemistry": "material/flask-outline",
    "biology": "tabler/microscope",
    "earth_science": "mountain",
    "astronomy": "tabler/planet",
    "medicine_health": "heart-pulse",
    "engineering": "settings-2",
    "computer_science": "code-xml",
    "web_frontend": "panels-top-left",
    "javascript": "devicon/javascript",
    "python": "devicon/python",
    "backend_api": "server",
    "databases_sql": "database",
    "devops_cloud": "cloud-cog",
    "cybersecurity": "shield-check",
    "ai_machine_learning": "brain-circuit",
    "data_science": "chart-no-axes-column-increasing",
    "software_testing": "test-tube",
    "economics": "chart-no-axes-combined",
    "finance_accounting": "wallet-cards",
    "business_management": "briefcase-business",
    "law": "scale",
    "civics_politics": "landmark",
    "history": "scroll-text",
    "geography": "map",
    "languages": "material/translate",
    "literature": "book-open",
    "philosophy": "messages-square",
    "psychology": "brain",
    "sociology": "users-round",
    "education": "graduation-cap",
    "art_design": "palette",
    "music": "music",
    "film_media": "camera",
    "sports": "trophy",
    "cooking_food": "chef-hat",
    "agriculture_environment": "sprout",
    "trades_making": "wrench",
    "architecture": "building-2",
    "religion_spirituality": "church",
}


ENGINE_SKILLS: tuple[dict[str, Any], ...] = (
    {"id": "source_grounding", "name": "Source grounding", "description": "Trace visible content back to source evidence."},
    {"id": "source_precedence", "name": "Design-source precedence", "description": "Use exact v68 overrides, general reusable scenes, then v28 fallback without similarity remapping."},
    {"id": "subject_routing", "name": "Subject routing", "description": "Choose a domain, tool family, icon family, and visual grammar."},
    {"id": "subject_grammar_fallback", "name": "Subject grammar fallback", "description": "Use domain-specific scene grammars only when source analysis leaves the visual route open and the selected format allows visuals."},
    {"id": "visual_asset_retrieval", "name": "Visual asset retrieval", "description": "Search the local, subject-tagged icon and illustration catalog using source-grounded labels."},
    {"id": "license_aware_assets", "name": "License-aware asset use", "description": "Retain each bundled pack's source and license record and export Twemoji attribution with scenes that use it."},
    {"id": "design_composition", "name": "Design composition", "description": "Compose new scenes from validated visual primitives."},
    {"id": "html_svg_authoring", "name": "HTML/SVG scene authoring", "description": "Generate self-contained subject-aware scenes with escaped source labels and stable element IDs."},
    {"id": "element_control", "name": "Stable element control", "description": "Manipulate generated elements through a bounded run/show/hide/highlight/text/style API."},
    {"id": "animation_timeline", "name": "Animation timeline compilation", "description": "Tie visual operations to narration phrases and validate every target before capture."},
    {"id": "visual_budgeting", "name": "Visual evidence budgeting", "description": "Choose text-only, sparse, focused, or rich presentation from the teaching role, source evidence, teacher, and learner."},
    {"id": "narration_director", "name": "Setting-aware narration director", "description": "Write teacher/learner variants that preserve source facts and match the selected visual route."},
    {"id": "narration_cues", "name": "Narration cue planning", "description": "Align visual changes to exact narration phrases and action holds."},
    {"id": "adaptive_scaffolding", "name": "Adaptive scaffolding", "description": "Adjust density, pacing, examples, pauses, and practice."},
    {"id": "symbolic_validation", "name": "Symbolic validation", "description": "Validate equations and transformations when a math backend is available."},
    {"id": "code_execution", "name": "Safe code execution", "description": "Run only approved, sandboxed examples and show measured output."},
    {"id": "graph_plotting", "name": "Graph and diagram plotting", "description": "Create grounded graphs, maps, relationships, and process diagrams."},
    {"id": "accessibility", "name": "Accessible rendering", "description": "Apply reduced motion, contrast, text size, and readable timing constraints."},
    {"id": "visual_qa", "name": "Visual QA", "description": "Check overflow, missing cues, unsupported content, and final-state readability."},
)


def list_subjects() -> list[SubjectProfile]:
    return [SUBJECTS[key] for key in sorted(SUBJECTS)]


def get_subject(subject_id: str | None) -> SubjectProfile | None:
    if not subject_id:
        return None
    return SUBJECTS.get(str(subject_id).strip().lower())


def subject_icon_for(profile: SubjectProfile, text: str = "") -> str:
    """Resolve a real icon-pack name for a subject and scene.

    The import is intentionally lazy: listing the subject catalog must not
    open image/icon archives, while a rendered scene can use the existing
    validated icon packs and fallback behavior.
    """
    try:
        from .composition import select_icon

        family_fallbacks = {
            "math": "material/math-compass", "statistics": "chart-no-axes-column-increasing",
            "physics": "atom", "chemistry": "material/flask-outline", "biology": "tabler/microscope",
            "earth": "mountain", "space": "tabler/planet", "health": "heart-pulse",
            "engineering": "settings-2", "technology": "code-xml", "web": "panels-top-left",
            "javascript": "devicon/javascript", "python": "devicon/python", "api": "server",
            "database": "database", "devops": "cloud-cog", "security": "shield-check",
            "ai": "brain-circuit", "data": "chart-no-axes-column-increasing", "testing": "test-tube",
            "economics": "chart-no-axes-combined", "finance": "wallet-cards", "business": "briefcase-business",
            "law": "scale", "civics": "landmark", "history": "scroll-text", "geography": "map",
            "language": "material/translate", "literature": "book-open", "philosophy": "messages-square",
            "psychology": "brain", "sociology": "users-round", "education": "graduation-cap",
            "art": "palette", "music": "music", "media": "camera", "sports": "trophy",
            "food": "chef-hat", "environment": "sprout", "tools": "wrench", "architecture": "building-2",
            "spirituality": "church", "people": "users-round", "science": "flask-conical",
        }
        fallback = SUBJECT_ICON_FALLBACKS.get(profile.id) or family_fallbacks.get(profile.icon_family, "book-open")
        return select_icon(
            text,
            fallback=fallback,
            subject_id=profile.id,
        )
    except Exception:
        return SUBJECT_ICON_FALLBACKS.get(profile.id, "book-open")


def _matches(profile: SubjectProfile, text: str) -> list[str]:
    hits: list[str] = []
    for keyword in profile.keywords:
        try:
            if re.search(r"(?<![\w-])(?:" + keyword + r")(?![\w-])", text, re.I):
                hits.append(keyword)
        except re.error:
            if keyword.casefold() in text.casefold():
                hits.append(keyword)
    return hits


def detect_subject(
    text: str = "",
    topic: str | None = None,
    override: str | None = None,
) -> tuple[SubjectProfile, dict[str, Any]]:
    """Detect a subject and return evidence used by the design planner."""
    explicit = get_subject(override)
    if override and explicit is None:
        raise ValueError(f"Unknown subject: {override}")
    if explicit:
        return explicit, {"method": "owner_override", "confidence": 1.0, "evidence": []}

    source = " ".join(str(value or "") for value in (topic, text))
    topic_text = str(topic or "")
    # Explicitly named catalog domains outrank broad parent vocabulary.
    for profile in list_subjects():
        if profile.id == "general":
            continue
        names = (profile.name.casefold(), profile.id.replace("_", " ").casefold())
        if any(re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", topic_text, re.I) for name in names if name):
            return profile, {"method": "explicit_subject_name", "confidence": 0.98, "evidence": [topic_text[:120]]}
    for pattern, subject_id in TOPIC_HINTS:
        if re.search(pattern, topic_text, re.I):
            hinted = SUBJECTS[subject_id]
            return hinted, {
                "method": "topic_hint",
                "confidence": 0.98,
                "evidence": [topic_text[:120]],
            }
    ranked: list[tuple[float, SubjectProfile, list[str]]] = []
    for profile in list_subjects():
        if profile.id == "general":
            continue
        hits = _matches(profile, source)
        if not hits:
            continue
        score = float(len(hits))
        if topic and any(re.search(r"(?<![\w-])(?:" + hit + r")(?![\w-])", topic, re.I) for hit in hits):
            score += 2.0
        ranked.append((score, profile, hits))
    if not ranked:
        return SUBJECTS["general"], {"method": "fallback", "confidence": 0.0, "evidence": []}
    ranked.sort(key=lambda item: (-item[0], item[1].id))
    score, profile, hits = ranked[0]
    second = ranked[1][0] if len(ranked) > 1 else 0.0
    confidence = min(0.99, max(0.2, score / (score + second + 1.0)))
    return profile, {
        "method": "source_evidence",
        "confidence": round(confidence, 3),
        "evidence": hits[:12],
        "alternatives": [item[1].id for item in ranked[1:4]],
    }


def visual_intent_for_scene(scene: Any, profile: SubjectProfile, learner_profile: Any = None) -> dict[str, Any]:
    """Build a subject-aware visual intent without changing source content."""
    visual = getattr(scene, "visual", {}) or {}
    text = " ".join(
        str(value or "") for value in (
            getattr(scene, "title", ""),
            getattr(scene, "narration", ""),
            " ".join(str(item) for item in (getattr(scene, "bullets", []) or [])),
        )
    ).casefold()
    role = str(getattr(scene, "teaching_role", "") or visual.get("role") or "explain")
    grammar = profile.visual_grammars[0]
    if role in {"knowledge_check", "quiz"}:
        grammar = "check_and_feedback"
    elif any(word in text for word in ("compare", "versus", "difference")) and "comparison" in profile.visual_grammars:
        grammar = "comparison"
    elif any(word in text for word in ("first", "then", "finally", "step", "process")) and "process_flow" in profile.visual_grammars:
        grammar = "process_flow"
    elif any(word in text for word in ("proof", "therefore", "because")) and "proof_board" in profile.visual_grammars:
        grammar = "proof_board"
    elif any(word in text for word in ("graph", "plot", "axis", "function")) and "graph" in " ".join(profile.visual_grammars):
        grammar = next((item for item in profile.visual_grammars if "graph" in item), grammar)

    skill = getattr(learner_profile, "skill_level", "intermediate") if learner_profile else "intermediate"
    density = {"beginner": "focused", "intermediate": "balanced", "advanced": "dense"}.get(skill, "balanced")
    return {
        "subject_id": profile.id,
        "subject_family": profile.family,
        "visual_grammar": grammar,
        "subject_tools": list(profile.tools),
        "subject_icon_family": profile.icon_family,
        "subject_capabilities": list(profile.capabilities),
        "content_density": density,
        "safety": profile.safety,
    }


def apply_subject_profile(plan: Any, profile: SubjectProfile, learner_profile: Any = None) -> None:
    """Attach subject contracts to scenes for downstream design routing."""
    family_icons = {
        "stem": "science", "technology": "code", "health": "health",
        "social_science": "people", "business": "people", "practical": "check",
    }
    for scene in getattr(plan, "scenes", []) or []:
        visual = dict(getattr(scene, "visual", {}) or {})
        visual.setdefault("subject_id", profile.id)
        visual.setdefault("subject_family", profile.family)
        visual.setdefault("subject_icon_family", profile.icon_family)
        visual.setdefault("subject_tools", list(profile.tools))
        visual.setdefault("subject_capabilities", list(profile.capabilities))
        visual.setdefault("subject_safety", profile.safety)
        visual.setdefault("subject_visual_intent", visual_intent_for_scene(scene, profile, learner_profile))
        scene_text = " ".join(str(value or "") for value in (
            getattr(scene, "title", ""), getattr(scene, "narration", ""),
        ))
        visual.setdefault("subject_icon", subject_icon_for(profile, scene_text))
        if getattr(scene, "icon", "book") == "book":
            scene.icon = family_icons.get(profile.family, "book")
        scene.visual = visual


def subject_catalog() -> dict[str, Any]:
    subjects = {}
    for profile in list_subjects():
        data = profile.to_dict()
        data["icon_fallback"] = subject_icon_for(profile)
        subjects[profile.id] = data
    return {
        "version": "1.2",
        "mode": "open_world_with_grounded_fallback",
        "subject_count": len(subjects),
        "resources": {
            "icon_packs": ["lucide", "bootstrap", "tabler", "material", "devicon", "twemoji_illustrations"],
            "icon_resolver": "aivideo.composition.select_icon",
            "asset_catalog": "visual_library/assets/catalog.json",
            "asset_search_api": "/api/visual-assets",
            "dictionary": "aivideo.technical_terms",
            "design_registry": "aivideo.design_registry",
        },
        "skills": [dict(skill) for skill in ENGINE_SKILLS],
        "subjects": subjects,
    }

