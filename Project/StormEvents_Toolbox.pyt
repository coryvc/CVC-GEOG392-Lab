import arcpy
import os

cwd = os.getcwd()
arcpy.env.workspace = cwd


def clean_county_name(name):
    # "Harris County" -> "HARRIS", so it matches CZ_NAME in the storm CSV
    name = (name or "").upper().strip()
    for word in [" CITY AND BOROUGH", " CENSUS AREA", " MUNICIPALITY",
                 " COUNTY", " PARISH", " BOROUGH"]:
        if name.endswith(word):
            name = name[:-len(word)]
            break
    return name.strip()


class Toolbox(object):
    def __init__(self):

        self.label = "StormEvents_Toolbox"
        self.alias = "StormEvents_Toolbox"

        self.tools = [StormEvents_Tool]

class StormEvents_Tool(object):
    def __init__(self):
        self.label = "StormEvents_Tool"
        self.description = ""
        self.canRunInBackground = False

    def getParameterInfo(self):
        param_GDB_folder = arcpy.Parameter(
                displayName="GDB Folder",
                name="gdbfolder",
                datatype="GPString",
                parameterType="Required",
                direction="Input"
            )
        param_GDB_folder.value = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Storm_Events"

        param_Storm_CSV_File = arcpy.Parameter(
                    displayName="Storm Events CSV File",
                    name="stormeventscsvfile",
                    datatype="GPString",
                    parameterType="Required",
                    direction="Input"
                )
        param_Storm_CSV_File.value = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Storm_Events\StormEventsTable.csv"

        # Pick the USA Counties layer from your map (not the CSV - it has no shapes)
        param_Counties = arcpy.Parameter(
                    displayName="USA Counties Layer",
                    name="counties",
                    datatype="GPFeatureLayer",
                    parameterType="Required",
                    direction="Input"
                )

        params = [
                    param_GDB_folder,
                    param_Storm_CSV_File,
                    param_Counties
                    ]
        return params

    def isLicensed(self):
            return True

    def execute(self, parameters, messages):
        GDB_Folder = parameters[0].valueAsText
        Storm_CSV = parameters[1].valueAsText
        Counties = parameters[2].valueAsText
        GDB_Name = "Storm_Events.gdb"
        GDB_Full_Path = os.path.join(GDB_Folder, GDB_Name)

        arcpy.env.overwriteOutput = True
        if not arcpy.Exists(GDB_Full_Path):
            arcpy.management.CreateFileGDB(GDB_Folder, GDB_Name)

        # 1. Copy the CSV into a geodatabase table so we can edit it
        storm_table = os.path.join(GDB_Full_Path, "Storm_Table")
        arcpy.conversion.ExportTable(Storm_CSV, storm_table)

        # 2. Get each county's center point in lat/lon, keyed by (STATE, COUNTY NAME)
        county_centers = {}
        cursor = arcpy.da.SearchCursor(Counties, ["STATE_NAME", "NAME", "SHAPE@XY"],
                                       spatial_reference=arcpy.SpatialReference(4326))
        for row in cursor:
            county_centers[((row[0] or "").upper(), clean_county_name(row[1]))] = row[2]
        del cursor

        # 3. Fill in BEGIN_LON / BEGIN_LAT for events that are blank
        placed = 0
        missed = 0
        cursor = arcpy.da.UpdateCursor(storm_table, ["STATE", "CZ_NAME", "BEGIN_LON", "BEGIN_LAT"])
        for row in cursor:
            if row[2] is None or row[3] is None:
                key = ((row[0] or "").upper().strip(), (row[1] or "").upper().strip())
                if key in county_centers:
                    row[2], row[3] = county_centers[key]
                    cursor.updateRow(row)
                    placed += 1
                else:
                    missed += 1
        del cursor
        arcpy.AddMessage("Placed %s events at county centers (%s had no matching county)"
                         % (placed, missed))

        # 4. Make the points from the filled-in table
        all_storms = os.path.join(GDB_Full_Path, "Storm_Events_All")
        arcpy.management.XYTableToPoint(storm_table, all_storms, "BEGIN_LON", "BEGIN_LAT",
                                        coordinate_system=arcpy.SpatialReference(4326))

        aprx = arcpy.mp.ArcGISProject("CURRENT")
        m = aprx.activeMap
        year_field = arcpy.AddFieldDelimiters(all_storms, "YEAR")

        # Remove decade layers left over from earlier runs
        if m:
            for layer in m.listLayers():
                if layer.name.startswith("Storm_"):
                    m.removeLayer(layer)

        for year in range(1950, 2026, 10):
            year_end = year + 9
            output = os.path.join(GDB_Full_Path, "Storm_%s_%s" % (year, year_end))
            where_clause = "%s >= %s AND %s <= %s" % (year_field, year, year_field, year_end) + " AND EVENT_TYPE IN ('Tornado','Hurricane','Hurricane (Typhoon)','Excessive Heat','Drought','Tropical Storm','Blizzard','Extreme Cold/Wind Chill')"
            arcpy.analysis.Select(all_storms, output, where_clause)

            count = arcpy.management.GetCount(output)[0]
            arcpy.AddMessage("%s-%s: %s events" % (year, year_end, count))
            if m:
                m.addDataFromPath(output)

        if m:
            for layer in m.listLayers():
                if layer.isFeatureLayer:
                    symbology = layer.symbology
                    if hasattr(symbology, 'renderer') and layer.name.startswith("Storm_"):
                        symbology.updateRenderer('UniqueValueRenderer')
                        symbology.renderer.fields = ["EVENT_TYPE"]
                        layer.symbology = symbology

        arcpy.AddMessage("Success!")
        return
