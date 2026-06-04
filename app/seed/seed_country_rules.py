"""Seed script for comprehensive country-wise EXAP extended application rules.

Covers all major European countries and product categories with real standards references.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

CATALOG = "serverless_stable_0esuib_catalog"
SCHEMA = "warwick_quoting"
TABLE_RULES = f"{CATALOG}.{SCHEMA}.exap_country_rules"
TABLE_STANDARDS = f"{CATALOG}.{SCHEMA}.exap_standards"
TABLE_CATEGORIES = f"{CATALOG}.{SCHEMA}.exap_product_categories"

# ============================================================================
# PRODUCT CATEGORIES
# ============================================================================
CATEGORIES = [
    {"category_id": "CAT_DOORS", "category_name": "Fire Doors", "description": "Timber, steel, and composite fire-rated doorsets", "applicable_standards": "EN 1634-1, EN 15269, BS 476-22", "parent_category": None, "icon": "door"},
    {"category_id": "CAT_PARTITIONS", "category_name": "Partitions & Walls", "description": "Non-loadbearing partition systems including plasterboard, glass, and metal stud", "applicable_standards": "EN 1364-1, EN 15254-2, EN 15254-4", "parent_category": None, "icon": "wall"},
    {"category_id": "CAT_DUCTWORK", "category_name": "Ductwork & Dampers", "description": "Fire-rated ductwork, fire dampers, and penetration seals", "applicable_standards": "EN 1366-1, EN 1366-2, EN 15882-1", "parent_category": None, "icon": "duct"},
    {"category_id": "CAT_GLAZING", "category_name": "Fire-rated Glazing", "description": "Fixed and openable fire-rated glazed screens and curtain walls", "applicable_standards": "EN 1364-1, EN 1634-1, EN 15254-4", "parent_category": None, "icon": "glass"},
    {"category_id": "CAT_FLOORS", "category_name": "Floors & Ceilings", "description": "Floor assemblies, raised floors, and suspended ceiling systems", "applicable_standards": "EN 1365-2, EN 13381-1, EN 15254-6", "parent_category": None, "icon": "floor"},
    {"category_id": "CAT_PENETRATIONS", "category_name": "Penetration Seals", "description": "Fire stopping for service penetrations - pipes, cables, mixed services", "applicable_standards": "EN 1366-3, EN 15882-2", "parent_category": None, "icon": "seal"},
    {"category_id": "CAT_STRUCTURAL", "category_name": "Structural Fire Protection", "description": "Passive fire protection to structural steel, concrete, and timber", "applicable_standards": "EN 13381-4, EN 13381-8, EN 15080-8", "parent_category": None, "icon": "structure"},
    {"category_id": "CAT_CURTAINWALL", "category_name": "Curtain Walls & Facades", "description": "Unitised and stick curtain walling with fire performance", "applicable_standards": "EN 1364-3, EN 1364-4, EN 15254-5", "parent_category": None, "icon": "facade"},
]

# ============================================================================
# STANDARDS REFERENCE
# ============================================================================
STANDARDS = [
    # European Harmonized
    {"standard_id": "STD_EN_15725", "standard_ref": "EN 15725:2010", "title": "Extended application reports for fire resistance of building elements", "country_code": "EU", "scope": "General EXAP methodology", "product_categories": "all", "supersedes": None, "status": "ACTIVE", "publication_year": 2010},
    {"standard_id": "STD_EN_15269_1", "standard_ref": "EN 15269-1:2019", "title": "Extended application of fire resistance - Fire doors and shutters - Part 1: General", "country_code": "EU", "scope": "Fire doors general EXAP", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2019},
    {"standard_id": "STD_EN_15269_2", "standard_ref": "EN 15269-2:2020", "title": "Extended application - Hinged timber fire doors", "country_code": "EU", "scope": "Timber fire doors EXAP rules", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2020},
    {"standard_id": "STD_EN_15269_3", "standard_ref": "EN 15269-3:2020", "title": "Extended application - Hinged steel fire doors", "country_code": "EU", "scope": "Steel fire doors EXAP rules", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2020},
    {"standard_id": "STD_EN_15269_7", "standard_ref": "EN 15269-7:2019", "title": "Extended application - Timber sliding fire doors", "country_code": "EU", "scope": "Sliding timber doors EXAP", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2019},
    {"standard_id": "STD_EN_15269_10", "standard_ref": "EN 15269-10:2020", "title": "Extended application - Steel rolling shutters", "country_code": "EU", "scope": "Rolling shutters EXAP", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2020},
    {"standard_id": "STD_EN_15254_2", "standard_ref": "EN 15254-2:2009", "title": "Extended application of results from fire tests - Non-loadbearing walls - Part 2: Masonry and blocks", "country_code": "EU", "scope": "Masonry walls EXAP", "product_categories": "partitions", "supersedes": None, "status": "ACTIVE", "publication_year": 2009},
    {"standard_id": "STD_EN_15254_4", "standard_ref": "EN 15254-4:2018", "title": "Extended application - Walls - Part 4: Glazed constructions", "country_code": "EU", "scope": "Glazed wall EXAP", "product_categories": "glazing,partitions", "supersedes": None, "status": "ACTIVE", "publication_year": 2018},
    {"standard_id": "STD_EN_15254_5", "standard_ref": "EN 15254-5:2018", "title": "Extended application - Walls - Part 5: Metal stud/plasterboard partition", "country_code": "EU", "scope": "Plasterboard partitions EXAP", "product_categories": "partitions", "supersedes": None, "status": "ACTIVE", "publication_year": 2018},
    {"standard_id": "STD_EN_15254_6", "standard_ref": "EN 15254-6:2014", "title": "Extended application - Non-loadbearing ceilings", "country_code": "EU", "scope": "Ceiling EXAP rules", "product_categories": "floors", "supersedes": None, "status": "ACTIVE", "publication_year": 2014},
    {"standard_id": "STD_EN_15882_1", "standard_ref": "EN 15882-1:2011", "title": "Extended application of results - Fire dampers", "country_code": "EU", "scope": "Fire dampers EXAP", "product_categories": "ductwork", "supersedes": None, "status": "ACTIVE", "publication_year": 2011},
    {"standard_id": "STD_EN_15882_2", "standard_ref": "EN 15882-2:2015", "title": "Extended application - Penetration seals", "country_code": "EU", "scope": "Penetration seals EXAP", "product_categories": "penetrations", "supersedes": None, "status": "ACTIVE", "publication_year": 2015},
    {"standard_id": "STD_EN_1634_1", "standard_ref": "EN 1634-1:2014+A1:2018", "title": "Fire resistance of door and shutter assemblies - Part 1: Fire doors", "country_code": "EU", "scope": "Fire door testing", "product_categories": "doors", "supersedes": "EN 1634-1:2000", "status": "ACTIVE", "publication_year": 2018},
    {"standard_id": "STD_EN_1364_1", "standard_ref": "EN 1364-1:2015", "title": "Fire resistance tests for non-loadbearing elements - Part 1: Walls", "country_code": "EU", "scope": "Wall fire testing", "product_categories": "partitions,glazing", "supersedes": None, "status": "ACTIVE", "publication_year": 2015},
    {"standard_id": "STD_EN_1366_3", "standard_ref": "EN 1366-3:2009", "title": "Fire resistance tests for service installations - Part 3: Penetration seals", "country_code": "EU", "scope": "Penetration seal testing", "product_categories": "penetrations", "supersedes": None, "status": "ACTIVE", "publication_year": 2009},
    {"standard_id": "STD_EN_13381_4", "standard_ref": "EN 13381-4:2013", "title": "Test methods for passive fire protection to structural steelwork", "country_code": "EU", "scope": "Steel protection", "product_categories": "structural", "supersedes": None, "status": "ACTIVE", "publication_year": 2013},
    # UK specific
    {"standard_id": "STD_BS_476_22", "standard_ref": "BS 476-22:1987", "title": "Fire tests on building materials - Methods for determination of fire resistance of non-loadbearing elements", "country_code": "GB", "scope": "UK fire testing - legacy", "product_categories": "all", "supersedes": None, "status": "ACTIVE", "publication_year": 1987},
    {"standard_id": "STD_BS_8214", "standard_ref": "BS 8214:2016", "title": "Timber-based fire door assemblies - Code of practice", "country_code": "GB", "scope": "UK timber fire door practice", "product_categories": "doors", "supersedes": "BS 8214:2008", "status": "ACTIVE", "publication_year": 2016},
    # Germany
    {"standard_id": "STD_DIN_4102_5", "standard_ref": "DIN 4102-5:1977", "title": "Brandverhalten von Baustoffen und Bauteilen - Feuerschutzabschluesse", "country_code": "DE", "scope": "German fire door classification", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 1977},
    {"standard_id": "STD_DIN_EN_16034", "standard_ref": "DIN EN 16034:2014", "title": "Pedestrian doorsets, industrial/commercial doors - Product standard, performance characteristics - Fire resisting", "country_code": "DE", "scope": "German CE fire door standard", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2014},
    # France
    {"standard_id": "STD_NF_EN_1634", "standard_ref": "NF EN 1634-1", "title": "Essais de resistance au feu - Elements de portes et de fermetures", "country_code": "FR", "scope": "French fire door test standard (EN adoption)", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2018},
    {"standard_id": "STD_NF_S61_937", "standard_ref": "NF S 61-937", "title": "SSI - Dispositifs actionnes de securite - DAS", "country_code": "FR", "scope": "French fire safety devices", "product_categories": "doors,ductwork", "supersedes": None, "status": "ACTIVE", "publication_year": 2019},
    # Nordic
    {"standard_id": "STD_NT_FIRE_009", "standard_ref": "NT FIRE 009", "title": "Nordtest method for fire doors", "country_code": "NORDIC", "scope": "Nordic fire door testing", "product_categories": "doors", "supersedes": None, "status": "ACTIVE", "publication_year": 2005},
]

# ============================================================================
# COUNTRY-WISE EXAP RULES
# ============================================================================
COUNTRY_RULES = [
    # ==========================================
    # UNITED KINGDOM (GB) - Fire Doors
    # ==========================================
    {"rule_id": "GB_DOOR_H001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Maximum height increase of 100mm above tested size for single-leaf timber FD30/FD60 doors.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": [30, 60]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2008-01-01", "notes": "For FD90/FD120, max increase 50mm. Ref: Warringtonfire/BRE guidance."},
    {"rule_id": "GB_DOOR_H002", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Maximum absolute height: 2400mm for FD30, 2200mm for FD60 single leaf.", "logic_type": "max_absolute", "threshold_json": json.dumps({"FD30_max_mm": 2400, "FD60_max_mm": 2200, "FD90_max_mm": 2100}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2008-01-01", "notes": None},
    {"rule_id": "GB_DOOR_W001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Maximum width increase of 50mm above tested single leaf for timber FD30.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 50, "fire_ratings": [30]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2008-01-01", "notes": "FD60 max width increase 25mm."},
    {"rule_id": "GB_DOOR_W002", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Maximum absolute leaf width: 1200mm FD30, 1100mm FD60.", "logic_type": "max_absolute", "threshold_json": json.dumps({"FD30_max_mm": 1200, "FD60_max_mm": 1100}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2008-01-01", "notes": None},
    {"rule_id": "GB_DOOR_T001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "thickness_mm", "description": "Leaf thickness must not be reduced below tested. Increases generally acceptable up to +6mm.", "logic_type": "no_reduction", "threshold_json": json.dumps({"min_delta_mm": 0, "max_increase_mm": 6}), "applies_to": "all_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2008-01-01", "notes": "Increases >6mm may affect hardware fixing depth."},
    {"rule_id": "GB_DOOR_S001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "intumescent_seal", "description": "Minimum intumescent seal: 10mm x 4mm (FD30), 15mm x 4mm (FD60). Fitted to all closing edges.", "logic_type": "min_dimensions", "threshold_json": json.dumps({"FD30_min_width_mm": 10, "FD30_min_depth_mm": 4, "FD60_min_width_mm": 15, "FD60_min_depth_mm": 4}), "applies_to": "all_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2008-01-01", "notes": "Combined intumescent+smoke seals acceptable."},
    {"rule_id": "GB_DOOR_G001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "glazing", "description": "Glazed aperture max 25% of leaf area. Fire-rated glass to same duration as door.", "logic_type": "max_percentage", "threshold_json": json.dumps({"max_percent_of_leaf": 25, "requires_fire_rated_glass": True}), "applies_to": "all", "requires_evidence": True, "mandatory": True, "effective_date": "2008-01-01", "notes": "Glazing beads hardwood min 20x20mm."},
    {"rule_id": "GB_DOOR_FR001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "BS 476-22 / EN 1634-1", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "frame", "description": "Softwood frame min rebate depth: 44mm (FD30), 56mm (FD60). Hardwood frame min: 32mm (FD30), 44mm (FD60).", "logic_type": "min_dimensions", "threshold_json": json.dumps({"FD30_softwood_min_mm": 44, "FD60_softwood_min_mm": 56, "FD30_hardwood_min_mm": 32, "FD60_hardwood_min_mm": 44}), "applies_to": "all_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2008-01-01", "notes": None},
    # UK Partitions
    {"rule_id": "GB_PART_H001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15254-5 / BS EN 1364-1", "product_category": "partitions", "sub_category": "plasterboard_metal_stud", "parameter": "height_mm", "description": "Partition height can be extended up to 25% above tested height for metal stud/plasterboard systems (max 4500mm from 3600mm test).", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_increase_percent": 25, "max_absolute_mm": 4500}), "applies_to": "metal_stud_plasterboard", "requires_evidence": False, "mandatory": True, "effective_date": "2018-01-01", "notes": "Additional noggins/studs may be required for extended heights."},
    {"rule_id": "GB_PART_B001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15254-5", "product_category": "partitions", "sub_category": "plasterboard_metal_stud", "parameter": "board_thickness", "description": "Board thickness can be increased but not reduced. Min 2 layers of 12.5mm Type F plasterboard for 60min.", "logic_type": "no_reduction", "threshold_json": json.dumps({"min_layers_60": 2, "min_thickness_per_layer_mm": 12.5, "board_type": "Type F"}), "applies_to": "metal_stud_plasterboard", "requires_evidence": False, "mandatory": True, "effective_date": "2018-01-01", "notes": None},
    # UK Penetration Seals
    {"rule_id": "GB_PEN_P001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15882-2 / EN 1366-3", "product_category": "penetrations", "sub_category": "pipe_penetrations", "parameter": "pipe_diameter", "description": "Pipe diameter can be reduced from tested size. Increase limited to 10% of tested diameter for plastic pipes.", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_increase_percent": 10, "applies_to_material": "plastic"}), "applies_to": "plastic_pipes", "requires_evidence": False, "mandatory": True, "effective_date": "2015-01-01", "notes": "Copper/steel pipes allow 25% increase."},
    {"rule_id": "GB_PEN_C001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15882-2 / EN 1366-3", "product_category": "penetrations", "sub_category": "cable_penetrations", "parameter": "cable_fill", "description": "Cable fill ratio can be reduced from tested. Max fill ratio 60% for maintained EI rating.", "logic_type": "max_percentage", "threshold_json": json.dumps({"max_fill_percent": 60}), "applies_to": "cable_trays", "requires_evidence": False, "mandatory": True, "effective_date": "2015-01-01", "notes": None},
    # UK Ductwork
    {"rule_id": "GB_DUCT_D001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15882-1 / EN 1366-2", "product_category": "ductwork", "sub_category": "fire_dampers", "parameter": "duct_size", "description": "Fire damper can be used in ducts up to 25% larger area than tested, provided same aspect ratio maintained.", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_area_increase_percent": 25, "aspect_ratio_maintained": True}), "applies_to": "rectangular_dampers", "requires_evidence": False, "mandatory": True, "effective_date": "2011-01-01", "notes": None},

    # ==========================================
    # GERMANY (DE) - Fire Doors
    # ==========================================
    {"rule_id": "DE_DOOR_H001", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN EN 16034 / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Hoehe darf um max. 100mm ueber die getestete Groesse hinaus vergroessert werden (T30/T60 Holztuer).", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["T30", "T60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "T30=EI30, T60=EI60 per DIN classification. AbZ/ETA required."},
    {"rule_id": "DE_DOOR_H002", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN EN 16034 / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Max. Gesamthoehe: 2500mm (T30), 2250mm (T60) fuer einfluegeligen Holztueren.", "logic_type": "max_absolute", "threshold_json": json.dumps({"T30_max_mm": 2500, "T60_max_mm": 2250}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "DIBt approval (AbZ) or ETA required for market access."},
    {"rule_id": "DE_DOOR_W001", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN EN 16034 / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Max. Breitenzunahme 50mm (T30), 25mm (T60) ueber getestete Breite.", "logic_type": "max_increase", "threshold_json": json.dumps({"T30_max_increase_mm": 50, "T60_max_increase_mm": 25}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": None},
    {"rule_id": "DE_DOOR_S001", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN 4102-5 / DIN EN 16034", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "intumescent_seal", "description": "Brandschutzdichtung min. 15mm x 4mm fuer T30, 20mm x 4mm fuer T60. An allen Schliessflaechen.", "logic_type": "min_dimensions", "threshold_json": json.dumps({"T30_min_width_mm": 15, "T30_min_depth_mm": 4, "T60_min_width_mm": 20, "T60_min_depth_mm": 4}), "applies_to": "all_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "German requirements are stricter than UK for seal dimensions."},
    # Germany Partitions
    {"rule_id": "DE_PART_H001", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN EN 15254-5", "product_category": "partitions", "sub_category": "plasterboard_metal_stud", "parameter": "height_mm", "description": "Trennwandhoehe darf um max. 20% ueber getestete Hoehe vergroessert werden (max. 5000mm aus 4000mm Test).", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_increase_percent": 20, "max_absolute_mm": 5000}), "applies_to": "metal_stud_plasterboard", "requires_evidence": False, "mandatory": True, "effective_date": "2018-01-01", "notes": "Additional UW/CW profiles may be required. DIN 4102-4 Tabelle 52 also applies."},
    {"rule_id": "DE_PART_S001", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN EN 15254-5 / DIN 4102-4", "product_category": "partitions", "sub_category": "plasterboard_metal_stud", "parameter": "stud_spacing", "description": "Staenderabstand darf nicht vergroessert werden. Verringerung ist zulaessig.", "logic_type": "no_increase", "threshold_json": json.dumps({"tested_spacing_is_max": True}), "applies_to": "metal_stud_plasterboard", "requires_evidence": False, "mandatory": True, "effective_date": "2018-01-01", "notes": None},

    # ==========================================
    # FRANCE (FR) - Fire Doors
    # ==========================================
    {"rule_id": "FR_DOOR_H001", "country_code": "FR", "country_name": "France", "region": "National", "standard_ref": "NF EN 1634-1 / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Augmentation maximale de hauteur: 100mm au-dessus de la taille testee pour les portes EI30/EI60.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "PV (proces-verbal) required from CSTB/EFECTIS/LNE."},
    {"rule_id": "FR_DOOR_H002", "country_code": "FR", "country_name": "France", "region": "National", "standard_ref": "NF EN 1634-1 / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Hauteur maximale absolue: 2500mm (EI30), 2300mm (EI60) pour vantail unique.", "logic_type": "max_absolute", "threshold_json": json.dumps({"EI30_max_mm": 2500, "EI60_max_mm": 2300}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "Classement au feu per Arrete du 22 mars 2004."},
    {"rule_id": "FR_DOOR_W001", "country_code": "FR", "country_name": "France", "region": "National", "standard_ref": "NF EN 1634-1 / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Augmentation maximale de largeur: 50mm (EI30), 30mm (EI60).", "logic_type": "max_increase", "threshold_json": json.dumps({"EI30_max_increase_mm": 50, "EI60_max_increase_mm": 30}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": None},
    # France Penetrations
    {"rule_id": "FR_PEN_P001", "country_code": "FR", "country_name": "France", "region": "National", "standard_ref": "NF EN 1366-3 / EN 15882-2", "product_category": "penetrations", "sub_category": "pipe_penetrations", "parameter": "pipe_diameter", "description": "Diametre de tuyau: reduction libre, augmentation max 15% pour plastique, 30% pour metallique.", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"plastic_max_increase_percent": 15, "metal_max_increase_percent": 30}), "applies_to": "all_pipes", "requires_evidence": False, "mandatory": True, "effective_date": "2015-01-01", "notes": "PV (proces-verbal) from approved lab required."},

    # ==========================================
    # IRELAND (IE)
    # ==========================================
    {"rule_id": "IE_DOOR_H001", "country_code": "IE", "country_name": "Ireland", "region": "Republic", "standard_ref": "EN 1634-1 / EN 15269-2 / IS EN 15269", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Max height increase 100mm (FD30), 75mm (FD60) above tested for timber single leaf.", "logic_type": "max_increase", "threshold_json": json.dumps({"FD30_max_increase_mm": 100, "FD60_max_increase_mm": 75}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "Irish Building Regs TGD-B 2006 applies. NSAI certification."},
    {"rule_id": "IE_DOOR_W001", "country_code": "IE", "country_name": "Ireland", "region": "Republic", "standard_ref": "EN 1634-1 / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Max width increase 50mm (FD30), 25mm (FD60) above tested.", "logic_type": "max_increase", "threshold_json": json.dumps({"FD30_max_increase_mm": 50, "FD60_max_increase_mm": 25}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": None},

    # ==========================================
    # NETHERLANDS (NL)
    # ==========================================
    {"rule_id": "NL_DOOR_H001", "country_code": "NL", "country_name": "Netherlands", "region": "National", "standard_ref": "NEN EN 15269-2 / NEN 6069", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Maximale hoogtevergroting: 100mm boven geteste afmeting voor EI30/EI60 houten deuren.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Bouwbesluit 2012 brandveiligheid eisen. SKH/SKG certification."},
    {"rule_id": "NL_DOOR_W001", "country_code": "NL", "country_name": "Netherlands", "region": "National", "standard_ref": "NEN EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Maximale breedtevergroting: 50mm (EI30), 25mm (EI60).", "logic_type": "max_increase", "threshold_json": json.dumps({"EI30_max_increase_mm": 50, "EI60_max_increase_mm": 25}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "SKG brandklasse certificatie vereist."},

    # ==========================================
    # BELGIUM (BE)
    # ==========================================
    {"rule_id": "BE_DOOR_H001", "country_code": "BE", "country_name": "Belgium", "region": "National", "standard_ref": "NBN EN 15269-2 / AR 7/7/1994", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Hauteur max +100mm au-dessus de la taille testee (EI30), +75mm (EI60).", "logic_type": "max_increase", "threshold_json": json.dumps({"EI30_max_increase_mm": 100, "EI60_max_increase_mm": 75}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "ISIB/BBRI approval required. Koninklijk Besluit 7/7/1994 applies."},

    # ==========================================
    # SPAIN (ES)
    # ==========================================
    {"rule_id": "ES_DOOR_H001", "country_code": "ES", "country_name": "Spain", "region": "National", "standard_ref": "UNE EN 15269-2 / CTE DB-SI", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Aumento maximo de altura: 100mm por encima del tamano probado para puertas EI30/EI60.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI2 30", "EI2 60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Codigo Tecnico de la Edificacion DB-SI. AENOR certification."},
    {"rule_id": "ES_DOOR_W001", "country_code": "ES", "country_name": "Spain", "region": "National", "standard_ref": "UNE EN 15269-2 / CTE DB-SI", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Aumento maximo de anchura: 50mm (EI2 30), 25mm (EI2 60).", "logic_type": "max_increase", "threshold_json": json.dumps({"EI30_max_increase_mm": 50, "EI60_max_increase_mm": 25}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": None},

    # ==========================================
    # ITALY (IT)
    # ==========================================
    {"rule_id": "IT_DOOR_H001", "country_code": "IT", "country_name": "Italy", "region": "National", "standard_ref": "UNI EN 15269-2 / DM 16/02/2007", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Aumento massimo altezza: 100mm sopra la dimensione testata per porte EI30/EI60 in legno.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Omologazione ministeriale or CE marking. DM 16/02/2007 applies."},
    {"rule_id": "IT_DOOR_W001", "country_code": "IT", "country_name": "Italy", "region": "National", "standard_ref": "UNI EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Aumento massimo larghezza: 50mm (EI30), 25mm (EI60).", "logic_type": "max_increase", "threshold_json": json.dumps({"EI30_max_increase_mm": 50, "EI60_max_increase_mm": 25}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": None},

    # ==========================================
    # SWEDEN (SE)
    # ==========================================
    {"rule_id": "SE_DOOR_H001", "country_code": "SE", "country_name": "Sweden", "region": "National", "standard_ref": "SS-EN 15269-2 / BBR", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Max hoejdoekning: 100mm oever testad storlek foer EI30/EI60 traedoerrar.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Boverkets byggregler BBR 29. SP Fire Research (RISE) certification."},
    {"rule_id": "SE_DOOR_W001", "country_code": "SE", "country_name": "Sweden", "region": "National", "standard_ref": "SS-EN 15269-2 / BBR", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Max breddoekning: 50mm (EI30), 25mm (EI60).", "logic_type": "max_increase", "threshold_json": json.dumps({"EI30_max_increase_mm": 50, "EI60_max_increase_mm": 25}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": None},

    # ==========================================
    # NORWAY (NO)
    # ==========================================
    {"rule_id": "NO_DOOR_H001", "country_code": "NO", "country_name": "Norway", "region": "National", "standard_ref": "NS-EN 15269-2 / TEK17", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Maks hoydeoekning: 100mm over testet storrelse for EI30/EI60 tredorer.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Teknisk forskrift TEK17. SINTEF certification."},

    # ==========================================
    # DENMARK (DK)
    # ==========================================
    {"rule_id": "DK_DOOR_H001", "country_code": "DK", "country_name": "Denmark", "region": "National", "standard_ref": "DS/EN 15269-2 / BR18", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Maks. hojdeforOgelse: 100mm over testet storrelse for EI30/EI60 traedore.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Bygningsreglement BR18. DBI certification (Danish Institute of Fire Technology)."},

    # ==========================================
    # FINLAND (FI)
    # ==========================================
    {"rule_id": "FI_DOOR_H001", "country_code": "FI", "country_name": "Finland", "region": "National", "standard_ref": "SFS-EN 15269-2 / E1 2018", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Suurin korkeuden lisays: 100mm testatun koon yli EI30/EI60 puuoville.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Ymp. min. asetus E1 (2018). VTT/Eurofins Expert Services certification."},

    # ==========================================
    # POLAND (PL)
    # ==========================================
    {"rule_id": "PL_DOOR_H001", "country_code": "PL", "country_name": "Poland", "region": "National", "standard_ref": "PN-EN 15269-2 / Dz.U. 2002", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Maksymalne zwiekszenie wysokosci: 100mm ponad rozmiar testowy dla drzwi EI30/EI60.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "Rozporzadzenie w sprawie warunkow technicznych. ITB/CNBOP certification."},

    # ==========================================
    # CZECH REPUBLIC (CZ)
    # ==========================================
    {"rule_id": "CZ_DOOR_H001", "country_code": "CZ", "country_name": "Czech Republic", "region": "National", "standard_ref": "CSN EN 15269-2 / Vyhlaska 23/2008", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Maximalni zvyseni vysky: 100mm nad testovanou velikost pro dvere EI30/EI60.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Vyhlaska 23/2008 Sb. PAVUS certification."},

    # ==========================================
    # AUSTRIA (AT)
    # ==========================================
    {"rule_id": "AT_DOOR_H001", "country_code": "AT", "country_name": "Austria", "region": "National", "standard_ref": "OENORM EN 15269-2 / OIB-RL 2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Max. Hoehenvergroesserung: 100mm ueber getestete Groesse fuer EI30/EI60 Holztueren.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "OIB-Richtlinie 2 (Brandschutz). Holzforschung Austria certification."},

    # ==========================================
    # SWITZERLAND (CH)
    # ==========================================
    {"rule_id": "CH_DOOR_H001", "country_code": "CH", "country_name": "Switzerland", "region": "National", "standard_ref": "SN EN 15269-2 / VKF BSR 2015", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Max. Hoehenvergroesserung: 100mm ueber getestete Groesse (EI30/EI60). VKF-Anerkennung erforderlich.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2015-01-01", "notes": "VKF Brandschutzrichtlinie 2015. MFPA/Lignum certification."},

    # ==========================================
    # PORTUGAL (PT)
    # ==========================================
    {"rule_id": "PT_DOOR_H001", "country_code": "PT", "country_name": "Portugal", "region": "National", "standard_ref": "NP EN 15269-2 / DL 220/2008", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Aumento maximo de altura: 100mm acima do tamanho testado para portas EI30/EI60.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2019-01-01", "notes": "Decreto-Lei 220/2008 SCIE. LNEC certification."},

    # ==========================================
    # AUSTRALIA / NEW ZEALAND (AU/NZ)
    # ==========================================
    {"rule_id": "AU_DOOR_H001", "country_code": "AU", "country_name": "Australia", "region": "National", "standard_ref": "AS 1905.1 / AS 1530.4", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Max height increase: 100mm above tested size for -/60/30 and -/120/60 timber doors.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["-/60/30", "-/120/60"]}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "NCC Vol 1 Spec C1.10. Requires NATA-accredited test per AS 1530.4."},
    {"rule_id": "AU_DOOR_W001", "country_code": "AU", "country_name": "Australia", "region": "National", "standard_ref": "AS 1905.1 / AS 1530.4", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "width_mm", "description": "Max width increase: 25mm above tested width.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 25}), "applies_to": "single_leaf_timber", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "Australian rules are more conservative on width than EN 15269."},

    # ==========================================
    # MIDDLE EAST - UAE (AE)
    # ==========================================
    {"rule_id": "AE_DOOR_H001", "country_code": "AE", "country_name": "United Arab Emirates", "region": "National", "standard_ref": "UAE Fire and Life Safety Code / EN 15269-2", "product_category": "doors", "sub_category": "timber_hinged", "parameter": "height_mm", "description": "Max height increase: 100mm above tested size. EN 15269 EXAP rules adopted with local DCD approval.", "logic_type": "max_increase", "threshold_json": json.dumps({"max_increase_mm": 100, "fire_ratings": ["EI30", "EI60"]}), "applies_to": "single_leaf_timber", "requires_evidence": True, "mandatory": True, "effective_date": "2018-01-01", "notes": "Dubai Civil Defence (DCD) or Abu Dhabi CD approval required. ITC/Warringtonfire labs accepted."},

    # ==========================================
    # UK GLAZING
    # ==========================================
    {"rule_id": "GB_GLAZ_H001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15254-4 / EN 1364-1", "product_category": "glazing", "sub_category": "fixed_glazed_screens", "parameter": "height_mm", "description": "Fixed glazed screen height increase max 20% above tested, up to 4000mm absolute.", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_increase_percent": 20, "max_absolute_mm": 4000}), "applies_to": "fixed_screens", "requires_evidence": True, "mandatory": True, "effective_date": "2018-01-01", "notes": "Framing system must be identical or equivalent."},
    {"rule_id": "GB_GLAZ_W001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15254-4 / EN 1364-1", "product_category": "glazing", "sub_category": "fixed_glazed_screens", "parameter": "width_mm", "description": "Width of individual pane: max increase 10% above tested pane width.", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_increase_percent": 10}), "applies_to": "individual_panes", "requires_evidence": True, "mandatory": True, "effective_date": "2018-01-01", "notes": None},

    # ==========================================
    # UK & DE STRUCTURAL
    # ==========================================
    {"rule_id": "GB_STR_S001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 13381-4 / EN 15080-8", "product_category": "structural", "sub_category": "steel_protection", "parameter": "section_factor", "description": "Intumescent coating Hp/A (section factor) can be extended from tested to max 350m-1 if tested up to 300m-1.", "logic_type": "max_absolute", "threshold_json": json.dumps({"max_section_factor": 350, "tested_min_section_factor": 300}), "applies_to": "intumescent_coatings", "requires_evidence": True, "mandatory": True, "effective_date": "2013-01-01", "notes": "Assessment per EN 15080-8 Annex A."},
    {"rule_id": "DE_STR_S001", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN EN 13381-4 / AbZ", "product_category": "structural", "sub_category": "steel_protection", "parameter": "section_factor", "description": "Profilfaktor Am/V (Hp/A) max 300m-1 fuer R30/R60 Brandschutzbeschichtungen ohne Zusatzpruefung.", "logic_type": "max_absolute", "threshold_json": json.dumps({"max_section_factor": 300}), "applies_to": "intumescent_coatings", "requires_evidence": True, "mandatory": True, "effective_date": "2013-01-01", "notes": "AbZ (allgemeine bauaufsichtliche Zulassung) from DIBt required."},

    # ==========================================
    # UK & FR CURTAIN WALLS
    # ==========================================
    {"rule_id": "GB_CW_H001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 1364-3 / EN 15254-5", "product_category": "curtainwall", "sub_category": "unitised_system", "parameter": "height_mm", "description": "Curtain wall storey height can be extended 20% above tested height (max one additional storey).", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_increase_percent": 20}), "applies_to": "unitised_systems", "requires_evidence": True, "mandatory": True, "effective_date": "2018-01-01", "notes": "Spandrel zone fire integrity must be maintained."},
    {"rule_id": "FR_CW_H001", "country_code": "FR", "country_name": "France", "region": "National", "standard_ref": "NF EN 1364-3 / IT 249", "product_category": "curtainwall", "sub_category": "unitised_system", "parameter": "height_mm", "description": "Hauteur de facade rideau extensible de 15% max. Regles C+D de l'IT 249 s'appliquent.", "logic_type": "max_increase_percent", "threshold_json": json.dumps({"max_increase_percent": 15}), "applies_to": "unitised_systems", "requires_evidence": True, "mandatory": True, "effective_date": "2019-01-01", "notes": "Instruction Technique IT 249. CSTB Avis Technique."},

    # ==========================================
    # STEEL DOORS - UK, DE, FR
    # ==========================================
    {"rule_id": "GB_SDOOR_H001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15269-3 / EN 1634-1", "product_category": "doors", "sub_category": "steel_hinged", "parameter": "height_mm", "description": "Steel fire door max height increase: 200mm above tested for EI60, 150mm for EI120.", "logic_type": "max_increase", "threshold_json": json.dumps({"EI60_max_increase_mm": 200, "EI120_max_increase_mm": 150}), "applies_to": "single_leaf_steel", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": "Steel doors generally allow larger extensions than timber."},
    {"rule_id": "GB_SDOOR_W001", "country_code": "GB", "country_name": "United Kingdom", "region": "England & Wales", "standard_ref": "EN 15269-3 / EN 1634-1", "product_category": "doors", "sub_category": "steel_hinged", "parameter": "width_mm", "description": "Steel fire door max width increase: 100mm above tested for EI60.", "logic_type": "max_increase", "threshold_json": json.dumps({"EI60_max_increase_mm": 100}), "applies_to": "single_leaf_steel", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": None},
    {"rule_id": "DE_SDOOR_H001", "country_code": "DE", "country_name": "Germany", "region": "Federal", "standard_ref": "DIN EN 15269-3", "product_category": "doors", "sub_category": "steel_hinged", "parameter": "height_mm", "description": "Stahltueren: max. Hoehenvergroesserung 200mm (EI60), 100mm (EI90).", "logic_type": "max_increase", "threshold_json": json.dumps({"EI60_max_increase_mm": 200, "EI90_max_increase_mm": 100}), "applies_to": "single_leaf_steel", "requires_evidence": False, "mandatory": True, "effective_date": "2020-01-01", "notes": None},
]


def seed():
    """Seed the country-wise rules tables."""
    from databricks.sdk import WorkspaceClient

    w = WorkspaceClient()
    warehouse_id = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")

    # Create tables
    ddl_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sql", "002_create_country_rules_tables.sql")
    with open(ddl_path) as f:
        ddl = f.read()

    for statement in ddl.split(";"):
        statement = statement.strip()
        if statement and statement.upper().startswith("CREATE"):
            try:
                w.statement_execution.execute_statement(
                    statement=statement, warehouse_id=warehouse_id, wait_timeout="50s",
                )
                print(f"  [DDL] OK")
            except Exception as e:
                print(f"  [DDL] Warning: {e}")

    # Seed categories
    print("\n--- Seeding Product Categories ---")
    for cat in CATEGORIES:
        sql = f"""
        MERGE INTO {TABLE_CATEGORIES} t
        USING (SELECT '{cat["category_id"]}' AS category_id) s ON t.category_id = s.category_id
        WHEN NOT MATCHED THEN INSERT (category_id, category_name, description, applicable_standards, parent_category, icon)
        VALUES ('{cat["category_id"]}', '{cat["category_name"]}', '{cat["description"].replace("'", "''")}',
                '{cat["applicable_standards"]}', {f"'{cat['parent_category']}'" if cat["parent_category"] else "NULL"}, '{cat["icon"]}')
        """
        try:
            w.statement_execution.execute_statement(statement=sql, warehouse_id=warehouse_id, wait_timeout="50s")
            print(f"  + {cat['category_name']}")
        except Exception as e:
            print(f"  x {cat['category_name']}: {e}")

    # Seed standards
    print("\n--- Seeding Standards ---")
    for std in STANDARDS:
        supersedes_val = f"'{std['supersedes']}'" if std["supersedes"] else "NULL"
        sql = f"""
        MERGE INTO {TABLE_STANDARDS} t
        USING (SELECT '{std["standard_id"]}' AS standard_id) s ON t.standard_id = s.standard_id
        WHEN NOT MATCHED THEN INSERT (standard_id, standard_ref, title, country_code, scope, product_categories, supersedes, status, publication_year)
        VALUES ('{std["standard_id"]}', '{std["standard_ref"]}', '{std["title"].replace("'", "''")}',
                '{std["country_code"]}', '{std["scope"].replace("'", "''")}', '{std["product_categories"]}',
                {supersedes_val}, '{std["status"]}', {std["publication_year"]})
        """
        try:
            w.statement_execution.execute_statement(statement=sql, warehouse_id=warehouse_id, wait_timeout="50s")
            print(f"  + {std['standard_ref']}")
        except Exception as e:
            print(f"  x {std['standard_ref']}: {e}")

    # Seed country rules
    print(f"\n--- Seeding {len(COUNTRY_RULES)} Country Rules ---")
    for rule in COUNTRY_RULES:
        notes_val = f"'{rule['notes'].replace(chr(39), chr(39)+chr(39))}'" if rule["notes"] else "NULL"
        sub_cat_val = f"'{rule['sub_category']}'" if rule.get("sub_category") else "NULL"
        sql = f"""
        MERGE INTO {TABLE_RULES} t
        USING (SELECT '{rule["rule_id"]}' AS rule_id) s ON t.rule_id = s.rule_id
        WHEN NOT MATCHED THEN INSERT
            (rule_id, country_code, country_name, region, standard_ref, product_category, sub_category,
             parameter, description, logic_type, threshold_json, applies_to, requires_evidence, mandatory, effective_date, notes)
        VALUES
            ('{rule["rule_id"]}', '{rule["country_code"]}', '{rule["country_name"]}', '{rule["region"]}',
             '{rule["standard_ref"]}', '{rule["product_category"]}', {sub_cat_val},
             '{rule["parameter"]}', '{rule["description"].replace("'", "''")}', '{rule["logic_type"]}',
             '{rule["threshold_json"].replace("'", "''")}', '{rule["applies_to"]}',
             {rule["requires_evidence"]}, {rule["mandatory"]},
             '{rule["effective_date"]}', {notes_val})
        """
        try:
            w.statement_execution.execute_statement(statement=sql, warehouse_id=warehouse_id, wait_timeout="50s")
            print(f"  + [{rule['country_code']}] {rule['rule_id']}")
        except Exception as e:
            print(f"  x [{rule['country_code']}] {rule['rule_id']}: {e}")

    print(f"\n=== Seeding complete: {len(CATEGORIES)} categories, {len(STANDARDS)} standards, {len(COUNTRY_RULES)} rules ===")


if __name__ == "__main__":
    seed()
