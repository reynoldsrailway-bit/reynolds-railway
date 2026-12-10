import arcpy

corridors_layer = "network_lines"
target_layer = "Historical Layers Negative"  # Make sure this layer is added to your current map
field_name = "Hist_Negative"

# 1. Select segments in network_lines within 500 feet of Historical Layers Negative
print("1. Finding segments within 500 feet...")
arcpy.management.SelectLayerByAttribute(target_layer, "CLEAR_SELECTION")
arcpy.management.SelectLayerByLocation(
    in_layer=corridors_layer,
    overlap_type="WITHIN_A_DISTANCE",
    select_features=target_layer,
    search_distance="500 Feet"
)

desc = arcpy.Describe(corridors_layer)
oid_field = desc.OIDFieldName
near_ids = {row[0] for row in arcpy.da.SearchCursor(corridors_layer, [oid_field])}
arcpy.management.SelectLayerByAttribute(corridors_layer, "CLEAR_SELECTION")

# 2. Add the new integer column if it doesn't exist yet
print("2. Adding column and writing 1s and 0s...")
if field_name not in [f.name for f in arcpy.ListFields(corridors_layer)]:
    arcpy.management.AddField(corridors_layer, field_name, "SHORT")

# 3. Write 1 (within 500 ft) or 0 (farther than 500 ft) inside an edit session
workspace = desc.path
while arcpy.Describe(workspace).dataType not in ("Workspace", "FeatureDataset"):
    workspace = arcpy.os.path.dirname(workspace)
if arcpy.Describe(workspace).dataType == "FeatureDataset":
    workspace = arcpy.os.path.dirname(workspace)

with arcpy.da.Editor(workspace) as edit:
    with arcpy.da.UpdateCursor(corridors_layer, [oid_field, field_name]) as cursor:
        for oid, val in cursor:
            cursor.updateRow([oid, 1 if oid in near_ids else 0])

print(f"Done! Flagged {len(near_ids)} segments within 500 feet of {target_layer}.")
