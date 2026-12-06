#!/usr/bin/env python3
"""MEP Routing Solution for dc_model hall_seed000_d000.

Generates coordinated IFC4 BIM model of data hall and three overhead/underfloor services:
1. Telecom Cable Tray (Overhead at +2800 mm AFF)
2. Power Busway (Overhead at +3250 mm AFF)
3. Chilled Water Piping (Under-floor plenum at -300 mm AFF)
"""

import sys
import json
import logging
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.validate

def create_extruded_solid(model, body_context, x_dim, y_dim, depth):
    profile = model.create_entity('IfcRectangleProfileDef',
                                  ProfileType='AREA',
                                  XDim=float(x_dim),
                                  YDim=float(y_dim))
    pos = model.create_entity('IfcAxis2Placement3D',
                              Location=model.create_entity('IfcCartesianPoint', Coordinates=(0.0, 0.0, 0.0)),
                              Axis=model.create_entity('IfcDirection', DirectionRatios=(0.0, 0.0, 1.0)),
                              RefDirection=model.create_entity('IfcDirection', DirectionRatios=(1.0, 0.0, 0.0)))
    solid = model.create_entity('IfcExtrudedAreaSolid',
                                SweptArea=profile,
                                Position=pos,
                                ExtrudedDirection=model.create_entity('IfcDirection', DirectionRatios=(0.0, 0.0, 1.0)),
                                Depth=float(depth))
    rep = model.create_entity('IfcShapeRepresentation',
                              ContextOfItems=body_context,
                              RepresentationIdentifier='Body',
                              RepresentationType='SweptSolid',
                              Items=[solid])
    return model.create_entity('IfcProductDefinitionShape', Representations=[rep])

def set_placement(model, element, x_m, y_m, z_m, rot_z_deg=0.0):
    rad = np.radians(rot_z_deg)
    c, s = np.cos(rad), np.sin(rad)
    mat = np.eye(4)
    mat[0, 0] = c
    mat[0, 1] = -s
    mat[1, 0] = s
    mat[1, 1] = c
    mat[0, 3] = x_m
    mat[1, 3] = y_m
    mat[2, 3] = z_m
    ifcopenshell.api.run('geometry.edit_object_placement', model, product=element, matrix=mat)

def build_model(out_path):
    model = ifcopenshell.file(schema='IFC4')
    project = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcProject', name='DataHall_Coordination')
    ifcopenshell.api.run('unit.assign_unit', model, length={'is_metric': True, 'raw': 'MILLIMETRE'})
    
    context = ifcopenshell.api.run('context.add_context', model, context_type='Model')
    body = ifcopenshell.api.run('context.add_context', model,
                                context_type='Model',
                                context_identifier='Body',
                                target_view='MODEL_VIEW',
                                parent=context)
    
    site = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcSite', name='Site')
    ifcopenshell.api.run('aggregate.assign_object', model, products=[site], relating_object=project)
    
    bldg = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcBuilding', name='DataHall_Building')
    ifcopenshell.api.run('aggregate.assign_object', model, products=[bldg], relating_object=site)
    
    storey = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcBuildingStorey', name='Level_01')
    ifcopenshell.api.run('aggregate.assign_object', model, products=[storey], relating_object=bldg)
    
    # Floor slab (Raised floor -600 to 0 mm)
    slab = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcSlab', predefined_type='FLOOR', name='Access_Floor')
    slab.Representation = create_extruded_solid(model, body, 27000.0, 21000.0, 600.0)
    set_placement(model, slab, 13.5, 10.5, -0.6)
    ifcopenshell.api.run('spatial.assign_container', model, products=[slab], relating_structure=storey)
    
    # Structural Columns (600 x 600 mm, full clear height 4800 mm: -600 to 4200 mm)
    col_shape = create_extruded_solid(model, body, 600.0, 600.0, 4800.0)
    col_coords = [
        # Interior columns
        (9000.0, 7800.0), (18000.0, 7800.0), # Grid B
        (9000.0, 13800.0), (18000.0, 13800.0), # Grid C
        # Perimeter columns
        (0.0, 7800.0), (27000.0, 7800.0),
        (0.0, 13800.0), (27000.0, 13800.0),
        (0.0, 0.0), (27000.0, 0.0),
        (0.0, 21000.0), (27000.0, 21000.0),
        (9000.0, 0.0), (18000.0, 0.0),
        (9000.0, 21000.0), (18000.0, 21000.0)
    ]
    for idx, (cx, cy) in enumerate(col_coords):
        col = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcColumn', predefined_type='USERDEFINED', name=f'COL-{idx+1:02d}')
        col.ObjectType = 'Column'
        col.Representation = col_shape
        set_placement(model, col, cx / 1000.0, cy / 1000.0, -0.6)
        ifcopenshell.api.run('spatial.assign_container', model, products=[col], relating_structure=storey)

    # Rack rows schedule (128 cabinets total)
    # Row config: (row_id, qty, start_tile_x, tile_y, facing, height, load_kw)
    rows_data = [
        (1, 22, 4, 3, 'SOUTH', 2200.0, 12.0),
        (2, 21, 5, 6, 'NORTH', 2000.0, 10.0),
        (3, 22, 4, 11, 'SOUTH', 2200.0, 12.0),
        (4, 21, 5, 14, 'NORTH', 2000.0, 10.0),
        (5, 22, 4, 19, 'SOUTH', 2200.0, 12.0),
        (6, 20, 6, 22, 'NORTH', 2000.0, 10.0),
    ]
    
    shape_rack_2200 = create_extruded_solid(model, body, 600.0, 1200.0, 2200.0)
    shape_rack_2000 = create_extruded_solid(model, body, 600.0, 1200.0, 2000.0)
    
    for r_id, qty, start_x, tile_y, facing, h, kw in rows_data:
        rot = 180.0 if facing == 'SOUTH' else 0.0
        r_shape = shape_rack_2200 if h == 2200.0 else shape_rack_2000
        # Cabinets are centered in tile Y:
        # tile_y corresponds to Y = tile_y * 600 mm. Center of 1200 mm depth is tile_y * 600 + 600 mm.
        y_center = (tile_y * 600.0) + 600.0
        
        for c_idx in range(qty):
            tag = f'RACK-{r_id:02d}{c_idx+1:02d}'
            x_center = ((start_x + c_idx) * 600.0) + 300.0
            
            rack = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcFurniture', predefined_type='USERDEFINED', name=tag)
            rack.ObjectType = 'Rack'
            rack.Representation = r_shape
            set_placement(model, rack, x_center / 1000.0, y_center / 1000.0, 0.0, rot)
            ifcopenshell.api.run('spatial.assign_container', model, products=[rack], relating_structure=storey)
            
            pset = ifcopenshell.api.run('pset.add_pset', model, product=rack, name='Pset_DCM_Rack')
            ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={
                'RackId': tag,
                'RackRow': r_id,
                'RackUnitCount': 48,
                'LoadKW': float(kw)
            })

    # PDUs (6 units, 600 x 1200 x 2000 mm at the head of each row)
    pdu_shape = create_extruded_solid(model, body, 600.0, 1200.0, 2000.0)
    pdu_tiles = [
        (1, 3, 3, 'SOUTH'),
        (2, 4, 6, 'NORTH'),
        (3, 3, 11, 'SOUTH'),
        (4, 4, 14, 'NORTH'),
        (5, 3, 19, 'SOUTH'),
        (6, 5, 22, 'NORTH')
    ]
    for r_id, p_tile_x, p_tile_y, facing in pdu_tiles:
        pdu_tag = f'PDU-{r_id:02d}'
        x_center = (p_tile_x * 600.0) + 300.0
        y_center = (p_tile_y * 600.0) + 600.0
        rot = 180.0 if facing == 'SOUTH' else 0.0
        
        pdu = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcElectricDistributionBoard', predefined_type='USERDEFINED', name=pdu_tag)
        pdu.ObjectType = 'PDU'
        pdu.Representation = pdu_shape
        set_placement(model, pdu, x_center / 1000.0, y_center / 1000.0, 0.0, rot)
        ifcopenshell.api.run('spatial.assign_container', model, products=[pdu], relating_structure=storey)
        
        pset = ifcopenshell.api.run('pset.add_pset', model, product=pdu, name='Pset_DCM_Equipment')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={
            'EquipmentId': pdu_tag,
            'EquipmentType': 'PDU',
            'CapacityKW': 250.0,
            'ServiceRow': r_id
        })

    # Perimeter CRAHs (4 units, 1200 x 900 x 2200 mm)
    crah_shape = create_extruded_solid(model, body, 1200.0, 900.0, 2200.0)
    crah_locs = [
        ('CRAH-01', 1200.0, 2400.0),
        ('CRAH-02', 1200.0, 12000.0),
        ('CRAH-03', 25800.0, 2400.0),
        ('CRAH-04', 25800.0, 12000.0),
    ]
    for c_tag, cx, cy in crah_locs:
        crah = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcUnitaryEquipment', predefined_type='USERDEFINED', name=c_tag)
        crah.ObjectType = 'CRAH'
        crah.Representation = crah_shape
        set_placement(model, crah, cx / 1000.0, cy / 1000.0, 0.0)
        ifcopenshell.api.run('spatial.assign_container', model, products=[crah], relating_structure=storey)
        
        pset = ifcopenshell.api.run('pset.add_pset', model, product=crah, name='Pset_DCM_Equipment')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={
            'EquipmentId': c_tag,
            'EquipmentType': 'CRAH',
            'CapacityKW': 100.0
        })

    # Cold Aisle Containment Roofs (CAC-01, CAC-02)
    # Elevation: +2400 mm AFF, thickness 50 mm
    cac_shape = create_extruded_solid(model, body, 13200.0, 1200.0, 50.0)
    cac_data = [
        ('CAC-01', 'Rows 2 & 3', 9000.0, 5700.0), # between Row 2 (Y=4.2m) and Row 3 (Y=7.2m)
        ('CAC-02', 'Rows 4 & 5', 9000.0, 10500.0) # between Row 4 (Y=9.0m) and Row 5 (Y=12.0m)
    ]
    for cac_tag, aisle_name, cx, cy in cac_data:
        cac = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcCovering', predefined_type='USERDEFINED', name=cac_tag)
        cac.ObjectType = 'Containment'
        cac.Representation = cac_shape
        set_placement(model, cac, cx / 1000.0, cy / 1000.0, 2.4)
        ifcopenshell.api.run('spatial.assign_container', model, products=[cac], relating_structure=storey)
        
        pset = ifcopenshell.api.run('pset.add_pset', model, product=cac, name='Pset_DCM_Containment')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={
            'ContainmentId': cac_tag,
            'AisleServed': aisle_name,
            'RoofElevation': 2400.0
        })

    # Sprinkler heads grid (+3800 mm AFF)
    sp_shape = create_extruded_solid(model, body, 80.0, 80.0, 60.0)
    # 5 cols x 4 rows
    sp_xs = [3000.0, 8400.0, 13800.0, 19200.0, 24600.0]
    sp_ys = [3000.0, 8000.0, 13000.0, 18000.0]
    sp_count = 0
    for sx in sp_xs:
        for sy in sp_ys:
            sp_count += 1
            sp_tag = f'SP-{sp_count:02d}'
            sp = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcFireSuppressionTerminal', predefined_type='SPRINKLER', name=sp_tag)
            sp.ObjectType = 'SprinklerHead'
            sp.Representation = sp_shape
            set_placement(model, sp, sx / 1000.0, sy / 1000.0, 3.8)
            ifcopenshell.api.run('spatial.assign_container', model, products=[sp], relating_structure=storey)

    # ==================== MEP ROUTING ====================
    # 1. TELECOM CABLE TRAY (Overhead at +2800 mm AFF, size 600 x 100 mm)
    # Centerline Z = 2850 mm (Bottom = 2800 mm, Top = 2900 mm > 2600 mm min headroom)
    tray_h_shape = create_extruded_solid(model, body, 13800.0, 600.0, 100.0)
    tray_v_shape = create_extruded_solid(model, body, 600.0, 12000.0, 100.0)
    tray_east_shape = create_extruded_solid(model, body, 10800.0, 600.0, 100.0)
    
    # Header corridor along X = 16200 mm
    tray_header = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcCableCarrierSegment', predefined_type='CABLETRAYSEGMENT', name='TRAY-HDR-01')
    tray_header.ObjectType = 'CableTray'
    tray_header.Representation = tray_v_shape
    set_placement(model, tray_header, 16.2, 8.4, 2.8)
    ifcopenshell.api.run('spatial.assign_container', model, products=[tray_header], relating_structure=storey)
    pset = ifcopenshell.api.run('pset.add_pset', model, product=tray_header, name='Pset_DCM_Route')
    ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'Telecom', 'SegmentId': 'TRAY-HDR-01', 'ElevationTier': 2800.0})

    # Service entry connection to East wall (X=27.0 m, Y=7.2 m)
    tray_entry = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcCableCarrierSegment', predefined_type='CABLETRAYSEGMENT', name='TRAY-ENTRY-01')
    tray_entry.ObjectType = 'CableTray'
    tray_entry.Representation = tray_east_shape
    set_placement(model, tray_entry, 21.6, 7.2, 2.8)
    ifcopenshell.api.run('spatial.assign_container', model, products=[tray_entry], relating_structure=storey)
    pset = ifcopenshell.api.run('pset.add_pset', model, product=tray_entry, name='Pset_DCM_Route')
    ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'Telecom', 'SegmentId': 'TRAY-ENTRY-01', 'ElevationTier': 2800.0})

    # Row branches (Row 1..6)
    row_ys = [2400.0, 4200.0, 7200.0, 9000.0, 12000.0, 13800.0]
    for idx, ry in enumerate(row_ys):
        tag = f'TRAY-ROW-{idx+1:02d}'
        tray_row = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcCableCarrierSegment', predefined_type='CABLETRAYSEGMENT', name=tag)
        tray_row.ObjectType = 'CableTray'
        tray_row.Representation = tray_h_shape
        set_placement(model, tray_row, 9.3, ry / 1000.0, 2.8)
        ifcopenshell.api.run('spatial.assign_container', model, products=[tray_row], relating_structure=storey)
        pset = ifcopenshell.api.run('pset.add_pset', model, product=tray_row, name='Pset_DCM_Route')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'Telecom', 'SegmentId': tag, 'ElevationTier': 2800.0})

    # 2. POWER BUSWAY (Overhead at +3250 mm AFF, size 200 x 150 mm)
    # Bottom = 3175 mm, Top = 3325 mm (< 3340 mm sprinkler clearance envelope, > 2850 mm + 300 mm separation from cable tray)
    bus_h_shape = create_extruded_solid(model, body, 13800.0, 200.0, 150.0)
    bus_v_shape = create_extruded_solid(model, body, 200.0, 12000.0, 150.0)
    bus_entry_shape = create_extruded_solid(model, body, 200.0, 7200.0, 150.0)

    # Busway Header corridor along X = 15600 mm
    bus_header = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcCableSegment', predefined_type='BUSBARSEGMENT', name='BUS-HDR-01')
    bus_header.ObjectType = 'Busway'
    bus_header.Representation = bus_v_shape
    set_placement(model, bus_header, 15.6, 8.4, 3.175)
    ifcopenshell.api.run('spatial.assign_container', model, products=[bus_header], relating_structure=storey)
    pset = ifcopenshell.api.run('pset.add_pset', model, product=bus_header, name='Pset_DCM_Route')
    ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'Power', 'SegmentId': 'BUS-HDR-01', 'ElevationTier': 3250.0})

    # Busway Entry from North wall (X = 15600 mm, Y = 13800 to 21000 mm)
    bus_entry = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcCableSegment', predefined_type='BUSBARSEGMENT', name='BUS-ENTRY-01')
    bus_entry.ObjectType = 'Busway'
    bus_entry.Representation = bus_entry_shape
    set_placement(model, bus_entry, 15.6, 17.4, 3.175)
    ifcopenshell.api.run('spatial.assign_container', model, products=[bus_entry], relating_structure=storey)
    pset = ifcopenshell.api.run('pset.add_pset', model, product=bus_entry, name='Pset_DCM_Route')
    ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'Power', 'SegmentId': 'BUS-ENTRY-01', 'ElevationTier': 3250.0})

    # Busway row branches
    for idx, ry in enumerate(row_ys):
        tag = f'BUS-ROW-{idx+1:02d}'
        bus_row = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcCableSegment', predefined_type='BUSBARSEGMENT', name=tag)
        bus_row.ObjectType = 'Busway'
        bus_row.Representation = bus_h_shape
        set_placement(model, bus_row, 8.7, ry / 1000.0, 3.175)
        ifcopenshell.api.run('spatial.assign_container', model, products=[bus_row], relating_structure=storey)
        pset = ifcopenshell.api.run('pset.add_pset', model, product=bus_row, name='Pset_DCM_Route')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'Power', 'SegmentId': tag, 'ElevationTier': 3250.0})

    # 3. CHILLED WATER PIPING (Under-floor plenum at -300 mm AFF, OD 140 mm with 25.4 mm insulation)
    # Routed in plenum from -600 to 0 mm: zero clashes overhead, reaches all CRAHs within 2500 mm
    pipe_h_shape = create_extruded_solid(model, body, 13800.0, 140.0, 140.0)
    pipe_v_shape = create_extruded_solid(model, body, 140.0, 12000.0, 140.0)
    pipe_entry_shape = create_extruded_solid(model, body, 140.0, 7200.0, 140.0)
    pipe_crah_w = create_extruded_solid(model, body, 1800.0, 140.0, 140.0)
    pipe_crah_e = create_extruded_solid(model, body, 10800.0, 140.0, 140.0)

    # Chilled water header at X = 15000 mm (in plenum)
    pipe_header = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcPipeSegment', predefined_type='RIGIDSEGMENT', name='CHW-HDR-01')
    pipe_header.ObjectType = 'PipeSegment'
    pipe_header.Representation = pipe_v_shape
    set_placement(model, pipe_header, 15.0, 8.4, -0.37)
    ifcopenshell.api.run('spatial.assign_container', model, products=[pipe_header], relating_structure=storey)
    pset = ifcopenshell.api.run('pset.add_pset', model, product=pipe_header, name='Pset_DCM_Route')
    ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'ChilledWater', 'SegmentId': 'CHW-HDR-01', 'ElevationTier': -300.0})

    # Chilled water entry from North wall (X = 15000 mm, Y = 13800 to 21000 mm)
    pipe_entry = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcPipeSegment', predefined_type='RIGIDSEGMENT', name='CHW-ENTRY-01')
    pipe_entry.ObjectType = 'PipeSegment'
    pipe_entry.Representation = pipe_entry_shape
    set_placement(model, pipe_entry, 15.0, 17.4, -0.37)
    ifcopenshell.api.run('spatial.assign_container', model, products=[pipe_entry], relating_structure=storey)
    pset = ifcopenshell.api.run('pset.add_pset', model, product=pipe_entry, name='Pset_DCM_Route')
    ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'ChilledWater', 'SegmentId': 'CHW-ENTRY-01', 'ElevationTier': -300.0})

    # Chilled water row branches (serving rows 1..6)
    for idx, ry in enumerate(row_ys):
        tag = f'CHW-ROW-{idx+1:02d}'
        pipe_row = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcPipeSegment', predefined_type='RIGIDSEGMENT', name=tag)
        pipe_row.ObjectType = 'PipeSegment'
        pipe_row.Representation = pipe_h_shape
        set_placement(model, pipe_row, 8.1, ry / 1000.0, -0.37)
        ifcopenshell.api.run('spatial.assign_container', model, products=[pipe_row], relating_structure=storey)
        pset = ifcopenshell.api.run('pset.add_pset', model, product=pipe_row, name='Pset_DCM_Route')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'ChilledWater', 'SegmentId': tag, 'ElevationTier': -300.0})

    # CRAH connection pipes (within 2500 mm of every CRAH):
    # West CRAHs (CRAH-01 at Y=2.4m, CRAH-02 at Y=12.0m)
    for idx, cy in enumerate([2400.0, 12000.0]):
        tag = f'CHW-CRAH-W{idx+1:02d}'
        p_crah = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcPipeSegment', predefined_type='RIGIDSEGMENT', name=tag)
        p_crah.ObjectType = 'PipeSegment'
        p_crah.Representation = pipe_crah_w
        set_placement(model, p_crah, 1.2, cy / 1000.0, -0.37)
        ifcopenshell.api.run('spatial.assign_container', model, products=[p_crah], relating_structure=storey)
        pset = ifcopenshell.api.run('pset.add_pset', model, product=p_crah, name='Pset_DCM_Route')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'ChilledWater', 'SegmentId': tag, 'ElevationTier': -300.0})

    # East CRAHs (CRAH-03 at Y=2.4m, CRAH-04 at Y=12.0m)
    for idx, cy in enumerate([2400.0, 12000.0]):
        tag = f'CHW-CRAH-E{idx+1:02d}'
        p_crah = ifcopenshell.api.run('root.create_entity', model, ifc_class='IfcPipeSegment', predefined_type='RIGIDSEGMENT', name=tag)
        p_crah.ObjectType = 'PipeSegment'
        p_crah.Representation = pipe_crah_e
        set_placement(model, p_crah, 20.4, cy / 1000.0, -0.37)
        ifcopenshell.api.run('spatial.assign_container', model, products=[p_crah], relating_structure=storey)
        pset = ifcopenshell.api.run('pset.add_pset', model, product=p_crah, name='Pset_DCM_Route')
        ifcopenshell.api.run('pset.edit_pset', model, pset=pset, properties={'ServiceType': 'ChilledWater', 'SegmentId': tag, 'ElevationTier': -300.0})

    # Validate model
    logger = logging.getLogger('ifc_validator')
    logger.setLevel(logging.ERROR)
    ifcopenshell.validate.validate(model, logger, express_rules=True)
    
    # Write model to file
    model.write(out_path)
    print(f'IFC4 model successfully created and validated: {out_path}')

def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else 'output/model.ifc'
    build_model(out_path)

if __name__ == '__main__':
    main()
