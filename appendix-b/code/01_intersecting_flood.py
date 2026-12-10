import arcpy

arcpy.env.overwriteOutput = True

corridors_layer = "network_lines"
flood_layer = "Flood_Hazard_Lines"
field_name = "FloodZone_AE"

print("1. Copying nearby flood lines into RAM...")
desc = arcpy.Describe(corridors_layer)
arcpy.env.extent = desc.extent
local_flood = r"memory\flood_clip"
arcpy.management.CopyFeatures(flood_layer, local_flood)
arcpy.ClearEnvironment("extent")

print("2. Finding intersecting segments...")
arcpy.management.SelectLayerByLocation(corridors_layer, "INTERSECT", local_flood)
oid_field = desc.OIDFieldName
intersecting_ids = {row[0] for row in arcpy.da.SearchCursor(corridors_layer, [oid_field])}
arcpy.management.SelectLayerByAttribute(corridors_layer, "CLEAR_SELECTION")

print("3. Adding column and writing 1s and 0s inside an edit session...")
if field_name not in [f.name for f in arcpy.ListFields(corridors_layer)]:
    arcpy.management.AddField(corridors_layer, field_name, "SHORT")

# Find the parent geodatabase workspace to start an edit session
workspace = desc.path
while arcpy.Describe(workspace).dataType not in ("Workspace", "FeatureDataset"):
    workspace = arcpy.os.path.dirname(workspace)
if arcpy.Describe(workspace).dataType == "FeatureDataset":
    workspace = arcpy.os.path.dirname(workspace)

with arcpy.da.Editor(workspace) as edit:
    with arcpy.da.UpdateCursor(corridors_layer, [oid_field, field_name]) as cursor:
        for oid, val in cursor:
            cursor.updateRow([oid, 1 if oid in intersecting_ids else 0])

arcpy.management.Delete(local_flood)
print(f"Done! Flagged {len(intersecting_ids)} intersecting segments out of 16,912.")
