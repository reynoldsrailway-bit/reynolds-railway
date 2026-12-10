import arcpy

arcpy.env.overwriteOutput = True

corridors_layer = "network_lines"
tdi_layer = "Transportation Disadvantage Index Score"  # Exact TDI layer name in Contents
tdi_raw_field = "TDI_SCORE_STATE"                     # Exact field name in the TDI layer
output_field = "TDI_Norm"                             # New 0-to-1 column in network_lines

min_score = 6.0
max_score = 16.5

# 1. Spatial Join TDI polygons onto network_lines in RAM (gets the max TDI score touching each segment)
print("1. Joining TDI scores to road segments in RAM...")
joined_mem = r"memory\tdi_joined"

# Build field map so we grab the highest TDI score if a segment crosses two census tracts
field_mappings = arcpy.FieldMappings()
fm = arcpy.FieldMap()
fm.addInputField(tdi_layer, tdi_raw_field)
fm.mergeRule = "Max"
field_mappings.addFieldMap(fm)

arcpy.analysis.SpatialJoin(
    target_features=corridors_layer,
    join_features=tdi_layer,
    out_feature_class=joined_mem,
    join_operation="JOIN_ONE_TO_ONE",
    join_type="KEEP_ALL",
    field_mapping=field_mappings,
    match_option="INTERSECT"
)

# 2. Read the joined raw scores and rescale 6–16.5 -> 0–1
print("2. Rescaling scores to 0–1...")
norm_lookup = {}
with arcpy.da.SearchCursor(joined_mem, ["TARGET_FID", tdi_raw_field]) as cursor:
    for target_fid, raw_val in cursor:
        if raw_val is not None:
            # Min-max scaling formula clamped safely between 0 and 1
            scaled = (raw_val - min_score) / (max_score - min_score)
            scaled = max(0.0, min(1.0, scaled))
            norm_lookup[target_fid] = round(scaled, 4)
        else:
            norm_lookup[target_fid] = None

# 3. Add the new Double (decimal) column to network_lines if it doesn't exist
if output_field not in [f.name for f in arcpy.ListFields(corridors_layer)]:
    arcpy.management.AddField(corridors_layer, output_field, "DOUBLE")

# 4. Write the 0-to-1 scores into network_lines inside an edit session
print("3. Writing normalized TDI scores into network_lines...")
desc = arcpy.Describe(corridors_layer)
oid_field = desc.OIDFieldName

workspace = desc.path
while arcpy.Describe(workspace).dataType not in ("Workspace", "FeatureDataset"):
    workspace = arcpy.os.path.dirname(workspace)
if arcpy.Describe(workspace).dataType == "FeatureDataset":
    workspace = arcpy.os.path.dirname(workspace)

with arcpy.da.Editor(workspace) as edit:
    with arcpy.da.UpdateCursor(corridors_layer, [oid_field, output_field]) as cursor:
        for oid, val in cursor:
            cursor.updateRow([oid, norm_lookup.get(oid)])

arcpy.management.Delete(joined_mem)
print(f"Done! Populated '{output_field}' (0 to 1 scale) for {len(norm_lookup)} segments.")
