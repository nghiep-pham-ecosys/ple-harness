"""
MEP Routing and BIM Coordination Script for dc_model hall_seed005_d100
Builds coordinated IFC4 model of Data Hall seed005 with clash-free MEP routes.
"""

import sys
import math
import json
import os
import numpy as np
import ifcopenshell
import ifcopenshell.util.element
import ifcopenshell.api
import ifcopenshell.validate


def build_model(output_path="output/model.ifc"):
    model = ifcopenshell.file(schema="IFC4")

    # Project setup
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="DataHall_Seed005")
    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRE"})

    # Modeling contexts
    context = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run(
        "context.add_context", model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=context
    )

    # Spatial Hierarchy
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="DC_Site")
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])

    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="DataCenter")
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[building])

    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="DataHall_L1")
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=building, products=[storey])

    def assign_box_rep(product, dx, dy, dz):
        rect = model.createIfcRectangleProfileDef(
            ProfileType="AREA",
            ProfileName=f"Box_{dx}x{dy}",
            Position=None,
            XDim=float(dx),
            YDim=float(dy)
        )
        solid = model.createIfcExtrudedAreaSolid(
            SweptArea=rect,
            Position=None,
            ExtrudedDirection=model.createIfcDirection((0.0, 0.0, 1.0)),
            Depth=float(dz)
        )
        rep = model.createIfcShapeRepresentation(
            ContextOfItems=body,
            RepresentationIdentifier="Body",
            RepresentationType="SweptSolid",
            Items=[solid]
        )
        p_def = model.createIfcProductDefinitionShape(Representations=[rep])
        product.Representation = p_def

    def set_placement(product, cx_mm, cy_mm, cz_mm, rot_z_deg=0):
        rad = math.radians(rot_z_deg)
        c = math.cos(rad)
        s = math.sin(rad)
        mat = np.array([
            [c, -s, 0.0, cx_mm / 1000.0],
            [s,  c, 0.0, cy_mm / 1000.0],
            [0.0, 0.0, 1.0, cz_mm / 1000.0],
            [0.0, 0.0, 0.0, 1.0]
        ], dtype=float)
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=product, matrix=mat, is_si=True)

    # 1. Structural Columns (600x600, full clear height from -600 to 3050 mm = 3650 mm)
    col_positions = [
        ("COL-A1", 7050, 7050),
        ("COL-B1", 14250, 7050),
        ("COL-C1", 21450, 7050),
        ("COL-A2", 7050, 14250),
        ("COL-B2", 14250, 14250),
        ("COL-C2", 21450, 14250),
        ("COL-A3", 7050, 21450),
        ("COL-B3", 14250, 21450),
    ]
    for tag, cx, cy in col_positions:
        col = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcColumn", predefined_type="COLUMN", name=tag)
        assign_box_rep(col, 600, 600, 3650)
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[col])
        set_placement(col, cx, cy, -600.0, 0)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=col, name="Pset_DCM_Column")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"Tag": tag, "GridX": cx, "GridY": cy})

    # 2. Access Floor & Structural Slab
    slab = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSlab", predefined_type="BASESLAB", name="StructuralSlab")
    assign_box_rep(slab, 27000, 24000, 200)
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[slab])
    set_placement(slab, 13500.0, 12000.0, -800.0, 0)

    floor = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSlab", predefined_type="FLOOR", name="AccessFloor")
    assign_box_rep(floor, 27000, 24000, 35)
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[floor])
    set_placement(floor, 13500.0, 12000.0, -35.0, 0)

    # 3. Perimeter CRAHs (1200 x 900 x 2000 mm, front faces NORTH)
    perim_crahs = [
        ("CRAH-01", 1200, 450),
        ("CRAH-02", 9600, 450),
        ("CRAH-03", 17400, 450),
        ("CRAH-04", 25200, 450),
    ]
    for tag, cx, cy in perim_crahs:
        crah = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcEnergyConversionDevice", predefined_type="USERDEFINED", name=tag)
        crah.ObjectType = "CRAH"
        assign_box_rep(crah, 1200, 900, 2000)
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[crah])
        set_placement(crah, cx, cy, 0.0, 0)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=crah, name="Pset_DCM_CRAH")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "Tag": tag, "Placement": "PERIMETER", "CapacityKW": 100.0, "FrontFacing": "NORTH"
        })

    # 4. PDUs (762 x 813 x 1959 mm)
    pdus = [
        ("PDU-01", "A", 22500, 3000, "SOUTH", 180),
        ("PDU-02", "B", 22500, 5935, "NORTH", 0),
        ("PDU-03", "C", 22500, 8400, "SOUTH", 180),
        ("PDU-04", "D", 22500, 11335, "NORTH", 0),
    ]
    for tag, row, cx, cy, facing, rot in pdus:
        pdu = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcElectricDistributionBoard", predefined_type="USERDEFINED", name=tag)
        pdu.ObjectType = "PDU"
        assign_box_rep(pdu, 762, 813, 1959)
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[pdu])
        set_placement(pdu, cx, cy, 0.0, rot)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=pdu, name="Pset_DCM_PDU")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "Tag": tag, "ServesRow": row, "RatingKVA": 225.0, "FrontFacing": facing
        })

    # Helper to generate rows from schedule
    def place_row(row_letter, y_center, facing, rot_deg, west_bays, east_bays):
        cur_x = 1800.0
        rack_idx = 1
        crah_idx = 1
        for item, w in west_bays:
            cx = cur_x + w / 2.0
            if item.startswith("C") or item.startswith("N"):
                tag = f"RACK-{row_letter}{rack_idx:02d}"
                rack = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFurniture", predefined_type="USERDEFINED", name=tag)
                rack.ObjectType = "Rack"
                d_y = 1200 if item.endswith("1") else 1070
                assign_box_rep(rack, w, d_y, 2000)
                ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[rack])
                set_placement(rack, cx, y_center, 0.0, rot_deg)
                pset = ifcopenshell.api.run("pset.add_pset", model, product=rack, name="Pset_DCM_Rack")
                ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                    "Tag": tag, "Row": row_letter, "CabinetType": item, "FrontFacing": facing
                })
                rack_idx += 1
            elif item == "CU":
                tag = f"CRAH-{row_letter}{crah_idx:02d}"
                crah = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcEnergyConversionDevice", predefined_type="USERDEFINED", name=tag)
                crah.ObjectType = "CRAH"
                d_y = 1200 if row_letter in ("A", "C") else 1070
                assign_box_rep(crah, 600, d_y, 2000)
                ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[crah])
                set_placement(crah, cx, y_center, 0.0, rot_deg)
                pset = ifcopenshell.api.run("pset.add_pset", model, product=crah, name="Pset_DCM_CRAH")
                ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                    "Tag": tag, "Row": row_letter, "FrontFacing": facing, "CapacityKW": 50.0
                })
                crah_idx += 1
            cur_x += w

        cur_x = 12600.0
        for item, w in east_bays:
            cx = cur_x + w / 2.0
            if item.startswith("C") or item.startswith("N"):
                tag = f"RACK-{row_letter}{rack_idx:02d}"
                rack = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFurniture", predefined_type="USERDEFINED", name=tag)
                rack.ObjectType = "Rack"
                d_y = 1200 if item.endswith("1") else 1070
                assign_box_rep(rack, w, d_y, 2000)
                ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[rack])
                set_placement(rack, cx, y_center, 0.0, rot_deg)
                pset = ifcopenshell.api.run("pset.add_pset", model, product=rack, name="Pset_DCM_Rack")
                ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                    "Tag": tag, "Row": row_letter, "CabinetType": item, "FrontFacing": facing
                })
                rack_idx += 1
            elif item == "CU":
                tag = f"CRAH-{row_letter}{crah_idx:02d}"
                crah = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcEnergyConversionDevice", predefined_type="USERDEFINED", name=tag)
                crah.ObjectType = "CRAH"
                d_y = 1200 if row_letter in ("A", "C") else 1070
                assign_box_rep(crah, 600, d_y, 2000)
                ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[crah])
                set_placement(crah, cx, y_center, 0.0, rot_deg)
                pset = ifcopenshell.api.run("pset.add_pset", model, product=crah, name="Pset_DCM_CRAH")
                ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                    "Tag": tag, "Row": row_letter, "FrontFacing": facing, "CapacityKW": 50.0
                })
                crah_idx += 1
            cur_x += w

    # Row A: 26 racks, faces SOUTH (180 deg)
    west_a = [("C1", 600)]*4 + [("CU", 600)] + [("C1", 600)]*4 + [("N1", 800)] + [("C1", 600)]*4 + [("CU", 600)]
    east_a = [("C1", 600)]*7 + [("SP", 600)] + [("CU", 600)] + [("C1", 600)]*6
    place_row("A", 3000, "SOUTH", 180, west_a, east_a)

    # Row B: 21 racks, faces NORTH (0 deg)
    west_b = [("C2", 600)]*4 + [("CU", 600)] + [("C2", 600)]*3 + [("GAP", 1200)] + [("C2", 600)]*2 + [("N2", 800)]*2 + [("CU", 600)]
    east_b = [("C2", 600)]*2 + [("GAP", 1200)] + [("C2", 600)]*3 + [("CU", 600)] + [("SP", 600)] + [("C2", 600)]*5 + [("GAP", 1200)]
    place_row("B", 5935, "NORTH", 0, west_b, east_b)

    # Row C: 20 racks, faces SOUTH (180 deg)
    west_c = [("C1", 600)]*4 + [("CU", 600)] + [("C1", 600)]*3 + [("GAP", 1200)] + [("C1", 600)]*2 + [("CU", 600)] + [("C1", 600)]*2
    east_c = [("N1", 800)] + [("GAP", 1200)] + [("C1", 600)]*4 + [("SP", 600)] + [("CU", 600)] + [("C1", 600)]*4 + [("GAP", 1200)]
    place_row("C", 8400, "SOUTH", 180, west_c, east_c)

    # Row D: 27 racks, faces NORTH (0 deg)
    west_d = [("C2", 600)]*5 + [("CU", 600)] + [("C2", 600)]*3 + [("N2", 800)]*2 + [("C2", 600)]*3 + [("CU", 600)]
    east_d = [("C2", 600)]*8 + [("SP", 600)] + [("CU", 600)] + [("C2", 600)]*6
    place_row("D", 11335, "NORTH", 0, west_d, east_d)

    # 5. Cold Aisle Containment CAC-BC (between Row B and Row C)
    roof = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcRoof", predefined_type="USERDEFINED", name="CAC-BC-Roof")
    roof.ObjectType = "ContainmentRoof"
    assign_box_rep(roof, 19200, 1530, 55.5)
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[roof])
    set_placement(roof, 11400.0, 7135.0, 2000.0, 0)

    # 6. Sprinklers (104 heads: 94 ceiling at Z=3025, 10 in-aisle at Z=1975)
    sprinkler_xs = [1250, 3750, 6250, 8750, 11250, 13750, 16250, 18750, 21250, 23750, 26250]
    sprinkler_ys = [1250, 3750, 6250, 8750, 11250, 13750, 16250, 18750, 21250, 23750]

    sp_count = 0
    for y in sprinkler_ys:
        for x in sprinkler_xs:
            if x > 18600 and y > 15600:
                continue
            actual_x = x
            actual_y = y
            for _, cx, cy in col_positions:
                if abs(x - cx) < 400 and abs(y - cy) < 400:
                    actual_x = x + 400
            if sp_count < 94:
                tag = f"SPRINKLER-C{sp_count+1:02d}"
                sp = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFireSuppressionTerminal", predefined_type="SPRINKLER", name=tag)
                assign_box_rep(sp, 100, 100, 50)
                ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[sp])
                set_placement(sp, actual_x, actual_y, 3025.0, 0)
                pset = ifcopenshell.api.run("pset.add_pset", model, product=sp, name="Pset_DCM_Sprinkler")
                ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                    "Tag": tag, "DeflectorElevation": 3025.0, "Type": "CEILING", "VerticalClearanceToMEP": 3071.5
                })
                sp_count += 1

    aisle_xs = [2314, 4288, 6260, 7860, 10908, 13284, 15058, 16874, 18689, 20503]
    for i, ax in enumerate(aisle_xs):
        tag = f"SPRINKLER-A{i+1:02d}"
        sp = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFireSuppressionTerminal", predefined_type="SPRINKLER", name=tag)
        assign_box_rep(sp, 100, 100, 50)
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[sp])
        set_placement(sp, ax, 7135.0, 1975.0, 0)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=sp, name="Pset_DCM_Sprinkler")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "Tag": tag, "DeflectorElevation": 1975.0, "Type": "IN_AISLE", "VerticalClearanceToMEP": 2021.5
        })

    # =========================================================================
    # 7. ROUTING: TELECOM CABLE TRAY, POWER BUSWAY, CHILLED WATER PIPE
    # Under-floor pathway zone (governed by A-602 Detail 4)
    # Tiers:
    # - Cable Tray: Z = -110 mm, size 683 x 127 mm (top -46.5, bot -173.5)
    # - Busway:     Z = -270 mm, size 128 x 147 mm (top -196.5, bot -343.5)
    # - CHW Pipe:   Z = -450 mm, OD 165.1 mm (top -367.45, bot -532.55)
    # =========================================================================

    def create_segment(ifc_class, ptype, name, otype, dx, dy, dz, cx, cy, cz, rot=0):
        seg = ifcopenshell.api.run("root.create_entity", model, ifc_class=ifc_class, predefined_type=ptype, name=name)
        if otype:
            seg.ObjectType = otype
        assign_box_rep(seg, dx, dy, dz)
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[seg])
        set_placement(seg, cx, cy, cz, rot)
        return seg

    rows_data = [("A", 3000), ("B", 5935), ("C", 8400), ("D", 11335)]

    # --- TELECOM CABLE TRAY (Z = -110 mm) ---
    create_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CT-Feed", "Feed", 1200, 683, 127, 600, 12000, -173.5)
    create_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CT-MainTrunk", "Trunk", 683, 11000, 127, 1200, 7000, -173.5)
    for r_tag, y_row in rows_data:
        y_branch = y_row - 400.0
        create_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", f"CT-Row{r_tag}", "Branch", 19800, 683, 127, 11700, y_branch, -173.5)
        create_segment("IfcCableCarrierSegment", "CABLETRAYSEGMENT", f"CT-Drop-{r_tag}", "Termination Drop", 100, 100, 100, 21500, y_branch, -100)

    # --- POWER BUSWAY (Z = -270 mm) ---
    create_segment("IfcCableCarrierSegment", "USERDEFINED", "BW-Feed", "Busway Feed", 1200, 128, 147, 600, 12000, -343.5)
    create_segment("IfcCableCarrierSegment", "USERDEFINED", "BW-MainTrunk", "Busway Trunk", 128, 11000, 147, 1200, 7000, -343.5)
    for r_tag, y_row in rows_data:
        y_branch = y_row + 400.0
        create_segment("IfcCableCarrierSegment", "USERDEFINED", f"BW-Row{r_tag}", "Busway Branch", 19800, 128, 147, 11700, y_branch, -343.5)
        create_segment("IfcCableCarrierSegment", "USERDEFINED", f"BW-Drop-{r_tag}", "Busway Tap Drop", 100, 100, 100, 21500, y_branch, -200)

        # Busway supports at <= 1500 mm spacing per E-101
        for hx in range(2000, 21500, 1400):
            create_segment("IfcElementAssembly", "USERDEFINED", f"BW-Hanger-{r_tag}-{hx}", "Busway Support Hanger", 100, 100, 200, hx, y_branch, -500)

    # --- CHILLED WATER PIPE (Z = -450 mm) ---
    create_segment("IfcPipeSegment", "RIGIDSEGMENT", "CHW-Feed", "CHW Feed", 1200, 165.1, 165.1, 600, 12000, -532.55)
    create_segment("IfcPipeSegment", "RIGIDSEGMENT", "CHW-MainTrunk", "CHW Trunk", 165.1, 11000, 165.1, 1200, 7000, -532.55)
    for r_tag, y_row in rows_data:
        create_segment("IfcPipeSegment", "RIGIDSEGMENT", f"CHW-Row{r_tag}", "CHW Branch", 19800, 165.1, 165.1, 11700, y_row, -532.55)
        create_segment("IfcPipeSegment", "RIGIDSEGMENT", f"CHW-Drop-{r_tag}", "CHW CRAH Tap Drop", 100, 100, 100, 21500, y_row, -400)
    create_segment("IfcPipeSegment", "RIGIDSEGMENT", "CHW-PerimBranch", "CHW Branch", 24000, 165.1, 165.1, 13200, 1200, -532.55)
    for i, pcrah in enumerate(perim_crahs):
        create_segment("IfcPipeSegment", "RIGIDSEGMENT", f"CHW-PerimTap-{i+1}", "Perimeter CRAH Tap", 100, 100, 100, pcrah[1], 1200, -450)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    model.write(output_path)
    print(f"Successfully wrote model to {output_path}")

    # Validate model with express_rules=True
    logger = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(output_path, logger, express_rules=True)
    print(f"Express validation errors: {len(logger.statements)}")
    if len(logger.statements) > 0:
        for err in logger.statements[:5]:
            print("  ", err)

    return model


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_model(out)
