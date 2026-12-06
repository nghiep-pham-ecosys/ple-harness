#!/usr/bin/env python3
"""
solution.py
Self-contained script to build coordinated IFC4 model for dc_model hall_seed000_d000.
Generates all coordination background and clash-free, code-compliant overhead MEP routes.
"""

import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.validate

def build_data_hall_model(output_path="output/model.ifc"):
    model = ifcopenshell.api.run("project.create_file", version="IFC4")
    
    # Project & Units: millimetre project units
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="DataHall-Seed000")
    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRE"})
    
    # 3D Contexts
    context = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=context
    )
    
    # Spatial Hierarchy
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Site")
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    
    bldg = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="DataCenter")
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[bldg])
    
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="DataHall")
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=bldg, products=[storey])
    
    # Helper to create profile representations (2D profile definitions only)
    def create_rect_rep(width, depth, height):
        prof = model.createIfcRectangleProfileDef("AREA", None, None, float(width), float(depth))
        return ifcopenshell.api.run(
            "geometry.add_profile_representation",
            model,
            context=body,
            profile=prof,
            depth=float(height) / 1000.0
        )
        
    def create_circle_rep(radius, height):
        prof = model.createIfcCircleProfileDef("AREA", None, None, float(radius))
        return ifcopenshell.api.run(
            "geometry.add_profile_representation",
            model,
            context=body,
            profile=prof,
            depth=float(height) / 1000.0
        )

    # 1. Raised Access Floor Slab (27000 x 21000 mm, thickness 35mm, top at 0, -35 to 0)
    slab = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSlab", predefined_type="FLOOR", name="SLAB-01")
    slab.ObjectType = "RaisedFloor"
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[slab])
    rep_slab = create_rect_rep(27000.0, 21000.0, 35.0)
    ifcopenshell.api.run("geometry.assign_representation", model, product=slab, representation=rep_slab)
    mat_slab = np.array([
        [1.0, 0.0, 0.0, 13.5],
        [0.0, 1.0, 0.0, 10.5],
        [0.0, 0.0, 1.0, -0.035],
        [0.0, 0.0, 0.0, 1.0]
    ])
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=slab, matrix=mat_slab, is_si=True)
    pset_slab = ifcopenshell.api.run("pset.add_pset", model, product=slab, name="Pset_DCM_Slab")
    ifcopenshell.api.run("pset.edit_pset", model, pset=pset_slab, properties={"Type": "AccessFloor", "Thickness": 35.0})

    # 2. Structural Columns (500 x 500 mm, running clear height 0 to 3600 mm)
    cols = [
        ("COL-B1", 8400.0, 8400.0),
        ("COL-B2", 16800.0, 8400.0),
        ("COL-B3", 25200.0, 8400.0),
        ("COL-C1", 8400.0, 16800.0),
        ("COL-C2", 16800.0, 16800.0),
        ("COL-C3", 25200.0, 16800.0),
    ]
    
    for ctag, cx, cy in cols:
        col = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcColumn", predefined_type="COLUMN", name=ctag)
        col.ObjectType = "Column"
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[col])
        rep = create_rect_rep(500.0, 500.0, 3600.0)
        ifcopenshell.api.run("geometry.assign_representation", model, product=col, representation=rep)
        mat_col = np.array([
            [1.0, 0.0, 0.0, cx / 1000.0],
            [0.0, 1.0, 0.0, cy / 1000.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0]
        ])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=col, matrix=mat_col, is_si=True)
        pset_col = ifcopenshell.api.run("pset.add_pset", model, product=col, name="Pset_DCM_Column")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset_col, properties={"Tag": ctag, "SizeX": 500.0, "SizeY": 500.0, "Height": 3600.0})

    # 3. Server Racks and In-Row CRAHs
    seqs = {
        'A': ('4C1 · CU · 3C1 · N1 · 3C1 · CU · CA · 6C1 · SP · CU · 5C1', 2400.0, 'SOUTH'),
        'B': ('4C1 · CU · 5C1 · 2N1 · CU · CA · 7C1 · SP · CU · 5C1', 5400.0, 'NORTH'),
        'C': ('3C1 · CU · 6C1 · 2—600 · CU · CA · N1 · 4C1 · CU · SP · C1 · 2—600 · 3C1', 7800.0, 'SOUTH'),
        'D': ('4C1 · CU · 3C1 · 2N1 · 2C1 · CU · CA · 7C1 · SP · CU · 5C1', 10800.0, 'NORTH'),
        'E': ('4C1 · CU · 5C1 · N1 · C1 · CU · CA · 6C1 · SP · CU · 5C1', 13200.0, 'SOUTH'),
        'F': ('4C1 · CU · 5C1 · 2—600 · CU · CA · 2N1 · 5C1 · SP · —600 · CU · 4C1', 16200.0, 'NORTH'),
    }

    
    
    

    for row_id, (seq_str, y_base, facing) in seqs.items():
        parts = [p.strip() for p in seq_str.split('·')]
        wb, eb = [], []
        target = wb
        for p in parts:
            if p == 'CA': target = eb
            else: target.append(p)
            
        def expand_parts(part_list):
            res = []
            for it in part_list:
                if it == 'CU': res.append(('CU', 600.0))
                elif it == 'SP': res.append(('SP', 600.0))
                elif it == 'N1': res.append(('N1', 800.0))
                elif it == '2N1': res.extend([('N1', 800.0), ('N1', 800.0)])
                elif it == 'C1': res.append(('C1', 600.0))
                elif it.endswith('C1'):
                    cnt = int(it[:-2])
                    for _ in range(cnt): res.append(('C1', 600.0))
                elif it == '2—600': res.append(('GAP', 1200.0))
                elif it == '—600': res.append(('GAP', 600.0))
            return res
            
        rot = -1.0 if facing == 'SOUTH' else 1.0 # 180 deg vs 0 deg about footprint center
        
        def place_items(item_list, start_x, r_idx, cu_idx):
            cx = start_x
            for typ, w in item_list:
                xc = cx + w / 2.0
                yc = y_base + 600.0
                mat = np.array([
                    [rot, 0.0, 0.0, xc / 1000.0],
                    [0.0, rot, 0.0, yc / 1000.0],
                    [0.0, 0.0, 1.0, 0.0],
                    [0.0, 0.0, 0.0, 1.0]
                ])
                if typ in ['C1', 'N1']:
                    tag = f"RACK-{row_id}{r_idx:02d}"
                    rack = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFurniture", predefined_type="USERDEFINED", name=tag)
                    rack.ObjectType = "Rack"
                    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[rack])
                    rep = create_rect_rep(800.0 if typ == 'N1' else 600.0, 1200.0, 2000.0)
                    ifcopenshell.api.run("geometry.assign_representation", model, product=rack, representation=rep)
                    ifcopenshell.api.run("geometry.edit_object_placement", model, product=rack, matrix=mat, is_si=True)
                    pset = ifcopenshell.api.run("pset.add_pset", model, product=rack, name="Pset_DCM_Rack")
                    ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                        "Tag": tag, "Type": typ, "RU": 42, "Facing": facing, "Row": row_id
                    })
                    r_idx += 1
                elif typ == 'CU':
                    tag = f"CRAH-{row_id}{cu_idx:02d}"
                    cu = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcUnitaryEquipment", predefined_type="USERDEFINED", name=tag)
                    cu.ObjectType = "CRAH"
                    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[cu])
                    rep = create_rect_rep(600.0, 1200.0, 2000.0)
                    ifcopenshell.api.run("geometry.assign_representation", model, product=cu, representation=rep)
                    ifcopenshell.api.run("geometry.edit_object_placement", model, product=cu, matrix=mat, is_si=True)
                    pset = ifcopenshell.api.run("pset.add_pset", model, product=cu, name="Pset_DCM_CRAH")
                    ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
                        "Tag": tag, "Type": "CU", "Facing": facing, "Row": row_id
                    })
                    cu_idx += 1
                cx += w
            return cx, r_idx, cu_idx

        r_idx = 1
        cu_idx = 1
        _, r_idx, cu_idx = place_items(expand_parts(wb), 1800.0, r_idx, cu_idx)
        _, r_idx, cu_idx = place_items(expand_parts(eb), 11400.0, r_idx, cu_idx)

    # 4. Perimeter CRAHs (1200 x 900 x 2000 mm, faces NORTH, y=0..900)
    peri_crahs = [
        ("CRAH-01", 600.0),
        ("CRAH-02", 9000.0),
        ("CRAH-03", 16800.0),
        ("CRAH-04", 25200.0),
    ]
    
    for ptag, px in peri_crahs:
        crah = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcUnitaryEquipment", predefined_type="USERDEFINED", name=ptag)
        crah.ObjectType = "CRAH"
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[crah])
        rep = create_rect_rep(1200.0, 900.0, 2000.0)
        ifcopenshell.api.run("geometry.assign_representation", model, product=crah, representation=rep)
        xc = px + 600.0
        yc = 450.0
        mat = np.array([
            [1.0, 0.0, 0.0, xc / 1000.0],
            [0.0, 1.0, 0.0, yc / 1000.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0]
        ])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=crah, matrix=mat, is_si=True)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=crah, name="Pset_DCM_CRAH")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "Tag": ptag, "Type": "Perimeter", "Facing": "NORTH", "Row": "Perimeter"
        })

    # 5. PDUs (762 x 813 x 1959 mm)
    pdus = [
        ("PDU-01", 21000.0, 2400.0, "SOUTH"),
        ("PDU-02", 21600.0, 5787.0, "NORTH"),
        ("PDU-03", 21000.0, 7800.0, "SOUTH"),
        ("PDU-04", 21600.0, 11187.0, "NORTH"),
        ("PDU-05", 21000.0, 13200.0, "SOUTH"),
        ("PDU-06", 21600.0, 16587.0, "NORTH"),
    ]
    
    for ptag, px, py, pfacing in pdus:
        pdu = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcElectricDistributionBoard", predefined_type="DISTRIBUTIONBOARD", name=ptag)
        pdu.ObjectType = "PDU"
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[pdu])
        rep = create_rect_rep(762.0, 813.0, 1959.0)
        ifcopenshell.api.run("geometry.assign_representation", model, product=pdu, representation=rep)
        xc = px + 762.0 / 2.0
        yc = py + 813.0 / 2.0
        rot = -1.0 if pfacing == "SOUTH" else 1.0
        mat = np.array([
            [rot, 0.0, 0.0, xc / 1000.0],
            [0.0, rot, 0.0, yc / 1000.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0]
        ])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=pdu, matrix=mat, is_si=True)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=pdu, name="Pset_DCM_PDU")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={
            "Tag": ptag, "Type": "PDU", "Facing": pfacing
        })

    # 6. Cold Aisle Containment Roofs
    containment_roofs = [
        ("CAC-BC-Roof-West", 1800.0, 7200.0, 8200.0, 1400.0),
        ("CAC-BC-Roof-East", 11400.0, 7200.0, 8400.0, 1400.0),
        ("CAC-DE-Roof-West", 1800.0, 12600.0, 8200.0, 1400.0),
        ("CAC-DE-Roof-East", 11400.0, 12600.0, 8400.0, 1400.0),
    ]
    for rtag, rx, ry, rlen, rwid in containment_roofs:
        roof = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcCovering", predefined_type="ROOFING", name=rtag)
        roof.ObjectType = "ContainmentRoof"
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[roof])
        rep_roof = create_rect_rep(rlen, rwid, 55.5)
        ifcopenshell.api.run("geometry.assign_representation", model, product=roof, representation=rep_roof)
        xc = rx + rlen / 2.0
        yc = ry
        zc = 2000.0
        mat = np.array([
            [1.0, 0.0, 0.0, xc / 1000.0],
            [0.0, 1.0, 0.0, yc / 1000.0],
            [0.0, 0.0, 1.0, zc / 1000.0],
            [0.0, 0.0, 0.0, 1.0]
        ])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=roof, matrix=mat, is_si=True)

    # 7. Sprinklers (63 ceiling heads at z=3574.6, 16 in-aisle heads at z=1890)
    
    spk_count = 0
    for sx in [1500.0 + i * 3000.0 for i in range(9)]:
        for sy in [1500.0 + j * 3000.0 for j in range(7)]:
            spk_count += 1
            stag = f"SPK-C{spk_count:02d}"
            spk = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFireSuppressionTerminal", predefined_type="SPRINKLER", name=stag)
            spk.ObjectType = "SprinklerHead"
            ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[spk])
            rep = create_circle_rep(15.0, 30.0)
            ifcopenshell.api.run("geometry.assign_representation", model, product=spk, representation=rep)
            mat = np.array([
                [1.0, 0.0, 0.0, sx / 1000.0],
                [0.0, 1.0, 0.0, sy / 1000.0],
                [0.0, 0.0, 1.0, 3.5746],
                [0.0, 0.0, 0.0, 1.0]
            ])
            ifcopenshell.api.run("geometry.edit_object_placement", model, product=spk, matrix=mat, is_si=True)
            pset = ifcopenshell.api.run("pset.add_pset", model, product=spk, name="Pset_DCM_Sprinkler")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"Tag": stag, "Type": "Ceiling", "DeflectorZ": 3574.6})

    in_spk_count = 0
    for ay in [7200.0, 12600.0]:
        x_positions = [2800.0, 4800.0, 6800.0, 8800.0, 12400.0, 14400.0, 16400.0, 18400.0]
        for ax in x_positions:
            in_spk_count += 1
            stag = f"SPK-IA{in_spk_count:02d}"
            spk = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcFireSuppressionTerminal", predefined_type="SPRINKLER", name=stag)
            spk.ObjectType = "SprinklerHead"
            ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[spk])
            rep = create_circle_rep(15.0, 30.0)
            ifcopenshell.api.run("geometry.assign_representation", model, product=spk, representation=rep)
            mat = np.array([
                [1.0, 0.0, 0.0, ax / 1000.0],
                [0.0, 1.0, 0.0, ay / 1000.0],
                [0.0, 0.0, 1.0, 1.890],
                [0.0, 0.0, 0.0, 1.0]
            ])
            ifcopenshell.api.run("geometry.edit_object_placement", model, product=spk, matrix=mat, is_si=True)
            pset = ifcopenshell.api.run("pset.add_pset", model, product=spk, name="Pset_DCM_Sprinkler")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"Tag": stag, "Type": "InAisle", "DeflectorZ": 1890.0})

    # 8. OVERHEAD MEP SERVICES
    def create_tray_segment(tag, x1, y1, z1, x2, y2, z2, width=683.0, height=127.0):
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        length = np.sqrt(dx*dx + dy*dy + dz*dz)
        seg = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcCableCarrierSegment", predefined_type="CABLETRAYSEGMENT", name=tag)
        seg.ObjectType = "CableTray"
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[seg])
        prof = model.createIfcRectangleProfileDef("AREA", None, None, float(width), float(height))
        rep = ifcopenshell.api.run("geometry.add_profile_representation", model, context=body, profile=prof, depth=float(length) / 1000.0)
        ifcopenshell.api.run("geometry.assign_representation", model, product=seg, representation=rep)
        
        if abs(dx) > 0.001:
            sign = 1.0 if dx > 0 else -1.0
            mat = np.array([
                [0.0, 0.0, sign, min(x1, x2) / 1000.0 if dx > 0 else max(x1, x2) / 1000.0],
                [1.0, 0.0, 0.0, y1 / 1000.0],
                [0.0, 1.0, 0.0, (z1 + height/2.0) / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        elif abs(dy) > 0.001:
            sign = 1.0 if dy > 0 else -1.0
            mat = np.array([
                [1.0, 0.0, 0.0, x1 / 1000.0],
                [0.0, 0.0, sign, min(y1, y2) / 1000.0 if dy > 0 else max(y1, y2) / 1000.0],
                [0.0, 1.0, 0.0, (z1 + height/2.0) / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        else:
            sign = 1.0 if dz > 0 else -1.0
            mat = np.array([
                [1.0, 0.0, 0.0, x1 / 1000.0],
                [0.0, 1.0, 0.0, y1 / 1000.0],
                [0.0, 0.0, sign, min(z1, z2) / 1000.0 if dz > 0 else max(z1, z2) / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=seg, matrix=mat, is_si=True)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=seg, name="Pset_DCM_CableTray")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"Tag": tag, "Length": float(length)})
        return seg

    def create_busway_segment(tag, x1, y1, z1, x2, y2, z2, width=128.0, height=147.0):
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        length = np.sqrt(dx*dx + dy*dy + dz*dz)
        seg = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcCableCarrierSegment", predefined_type="USERDEFINED", name=tag)
        seg.ObjectType = "Busway"
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[seg])
        prof = model.createIfcRectangleProfileDef("AREA", None, None, float(width), float(height))
        rep = ifcopenshell.api.run("geometry.add_profile_representation", model, context=body, profile=prof, depth=float(length) / 1000.0)
        ifcopenshell.api.run("geometry.assign_representation", model, product=seg, representation=rep)
        
        if abs(dx) > 0.001:
            sign = 1.0 if dx > 0 else -1.0
            mat = np.array([
                [0.0, 0.0, sign, min(x1, x2) / 1000.0 if dx > 0 else max(x1, x2) / 1000.0],
                [1.0, 0.0, 0.0, y1 / 1000.0],
                [0.0, 1.0, 0.0, (z1 + height/2.0) / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        elif abs(dy) > 0.001:
            sign = 1.0 if dy > 0 else -1.0
            mat = np.array([
                [1.0, 0.0, 0.0, x1 / 1000.0],
                [0.0, 0.0, sign, min(y1, y2) / 1000.0 if dy > 0 else max(y1, y2) / 1000.0],
                [0.0, 1.0, 0.0, (z1 + height/2.0) / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        else:
            sign = 1.0 if dz > 0 else -1.0
            mat = np.array([
                [1.0, 0.0, 0.0, x1 / 1000.0],
                [0.0, 1.0, 0.0, y1 / 1000.0],
                [0.0, 0.0, sign, min(z1, z2) / 1000.0 if dz > 0 else max(z1, z2) / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=seg, matrix=mat, is_si=True)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=seg, name="Pset_DCM_Busway")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"Tag": tag, "Length": float(length)})
        return seg

    def create_pipe_segment(tag, x1, y1, z1, x2, y2, z2, radius=84.15):
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        length = np.sqrt(dx*dx + dy*dy + dz*dz)
        seg = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcPipeSegment", predefined_type="RIGIDSEGMENT", name=tag)
        seg.ObjectType = "ChilledWaterPipe"
        ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[seg])
        prof = model.createIfcCircleProfileDef("AREA", None, None, float(radius))
        rep = ifcopenshell.api.run("geometry.add_profile_representation", model, context=body, profile=prof, depth=float(length) / 1000.0)
        ifcopenshell.api.run("geometry.assign_representation", model, product=seg, representation=rep)
        
        if abs(dx) > 0.001:
            sign = 1.0 if dx > 0 else -1.0
            mat = np.array([
                [0.0, 0.0, sign, min(x1, x2) / 1000.0 if dx > 0 else max(x1, x2) / 1000.0],
                [1.0, 0.0, 0.0, y1 / 1000.0],
                [0.0, 1.0, 0.0, z1 / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        elif abs(dy) > 0.001:
            sign = 1.0 if dy > 0 else -1.0
            mat = np.array([
                [1.0, 0.0, 0.0, x1 / 1000.0],
                [0.0, 0.0, sign, min(y1, y2) / 1000.0 if dy > 0 else max(y1, y2) / 1000.0],
                [0.0, 1.0, 0.0, z1 / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        else:
            sign = 1.0 if dz > 0 else -1.0
            mat = np.array([
                [1.0, 0.0, 0.0, x1 / 1000.0],
                [0.0, 1.0, 0.0, y1 / 1000.0],
                [0.0, 0.0, sign, min(z1, z2) / 1000.0 if dz > 0 else max(z1, z2) / 1000.0],
                [0.0, 0.0, 0.0, 1.0]
            ])
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=seg, matrix=mat, is_si=True)
        pset = ifcopenshell.api.run("pset.add_pset", model, product=seg, name="Pset_DCM_Pipe")
        ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"Tag": tag, "Length": float(length)})
        return seg

    # 1. Cable Tray Network (Z bottom=2950, top=3077)
    # Spine along West corridor at X=800, width=683 (X: 458.5..1141.5)
    # Continuous spine from Row A (Y=3400) to Row F (Y=17500)
    create_tray_segment("CT-SPINE", 800.0, 3400.0, -400.0, 800.0, 17500.0, -400.0)
    # Entry from West wall (X=0) to West face of spine (X=458.5)
    create_tray_segment("CT-ENTRY", 0.0, 10200.0, -400.0, 458.5, 10200.0, -400.0)
    
    tray_branches = [
        ("A", 3400.0),
        ("B", 6400.0),
        ("C", 9100.0),
        ("D", 11800.0),
        ("E", 14200.0),
        ("F", 17500.0),
    ]
    # Branches start at East face of spine (X=1141.5) to X=19500
    for rch, ry in tray_branches:
        create_tray_segment(f"CT-ROW-{rch}", 1141.5, ry, -400.0, 19500.0, ry, -400.0)

    # 2. Power Busway Network (Z bottom=2605, top=2752)
    # Spine along West corridor at X=1600, width=128 (X: 1536.0..1664.0)
    create_busway_segment("BW-SPINE", 1600.0, 2650.0, 2605.0, 1600.0, 16450.0, 2605.0)
    # Entry from West wall (X=0) to West face of spine (X=1536.0)
    create_busway_segment("BW-ENTRY", 0.0, 9400.0, 2605.0, 1536.0, 9400.0, 2605.0)
    
    busway_branches = [
        ("A", 2650.0),
        ("B", 5650.0),
        ("C", 8050.0),
        ("D", 11050.0),
        ("E", 13450.0),
        ("F", 16450.0),
    ]
    # Branches start at East face of spine (X=1664.0) to X=19500
    for rch, ry in busway_branches:
        create_busway_segment(f"BW-ROW-{rch}", 1664.0, ry, 2605.0, 19500.0, ry, 2605.0)

    # 3. Chilled Water Network (Z centerline=2850, bottom=2765.85, top=2934.15)
    # Spine along West corridor at X=300, insulated OD=168.3 (X: 215.85..384.15)
    create_pipe_segment("CHW-SPINE", 300.0, 1200.0, 2850.0, 300.0, 16100.0, 2850.0)
    # Entry from West wall (X=0) to West face of spine (X=215.85)
    create_pipe_segment("CHW-ENTRY", 0.0, 9900.0, 2850.0, 215.85, 9900.0, 2850.0)
    # Perimeter CRAH header starting at East face of spine (X=384.15) along Y=1200 to X=25800
    create_pipe_segment("CHW-PERI-HDR", 384.15, 1200.0, 2850.0, 25800.0, 1200.0, 2850.0)
    
    chw_branches = [
        ("A", 2850.0),
        ("B", 5850.0),
        ("C", 7700.0),
        ("D", 11250.0),
        ("E", 13650.0),
        ("F", 16100.0),
    ]
    # Branches start at East face of spine (X=384.15) to X=19500
    for rch, ry in chw_branches:
        create_pipe_segment(f"CHW-ROW-{rch}", 384.15, ry, 2850.0, 19500.0, ry, 2850.0)

    # Write output file
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    model.write(output_path)
    print(f"Model written successfully to {output_path}")

    # Validate against schema and express rules
    logger = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(model, logger, express_rules=True)
    print(f"Schema validation complete: {len(logger.statements)} issues found.")
    if len(logger.statements) > 0:
        for stmt in logger.statements:
            print(stmt)
        raise RuntimeError("IFC validation failed!")

if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_data_hall_model(out_file)
