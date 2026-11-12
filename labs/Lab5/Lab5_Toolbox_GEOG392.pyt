import arcpy
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) + "\ArcGIS\ArcGIS\Lab5_Data"

arcpy.env.workspace = BASE_DIR

class Toolbox(object):
    def __init__(self):
        
        self.label = "Garages_Toolbox"
        self.alias = "Garages_Toolbox"

        self.tools = [Garages_Tool]

class Garages_Tool(object):
    def __init__(self):
        self.label = "Garages_Tool"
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
        param_GDB_folder.value = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab5_Data"

        param_GDB_Name = arcpy.Parameter(
            displayName="GDB Name",
            name="gdbname",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_GDB_Name.value = "Lab5.gdb"

        param_Garage_CSV_File = arcpy.Parameter(
            displayName="Garage CSV File",
            name="garagecsvfile",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Garage_CSV_File.value = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab5_Data\garages.csv"

        param_Garage_Layer_Name = arcpy.Parameter(
            displayName="Garage Layer Name",
            name="garagelayername",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Garage_Layer_Name.value = "garages"

        param_Campus_GDB = arcpy.Parameter(
            displayName="Campus GDB",
            name="campusGDB",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Campus_GDB.value = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab5_Data\Campus.gdb"

        param_Selected_Garage_Name = arcpy.Parameter(
            displayName="Selected Garage Name",
            name="selectedgaragename",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
    
        param_buffer_radius = arcpy.Parameter(
            displayName="Buffer Radius",
            name="bufferradius",
            datatype="GPLong",
            parameterType="Required",
            direction="Input"
        )

        params = [
            param_GDB_folder, 
            param_GDB_Name, 
            param_Garage_CSV_File, 
            param_Garage_Layer_Name, 
            param_Campus_GDB, 
            param_Selected_Garage_Name, 
            param_buffer_radius
            ]
        return params

    def isLicensed(self):
        return True

    def execute(self, parameters, messages):
       
        GDB_Folder = parameters[0].valueAsText
        GDB_Name = parameters[1].valueAsText
        Garage_CSV_File = parameters[2].valueAsText
        Garage_Layer_Name = parameters[3].valueAsText
        Campus_GDB = parameters[4].valueAsText
        Selected_Garage_Name = parameters[5].valueAsText
        Buffer_Radius = parameters[6].value
        
        print("User Input:")
        print("GDBFolder:" + GDB_Folder)
        print("GDB_Name: " + GDB_Name)
        print("Garage_CSV_File" + Garage_CSV_File)
        print("Garage_layer_Name: " + Garage_Layer_Name)
        print("Campus_GDB: " + Campus_GDB)
        print("Selected_Garage_Name: " + Selected_Garage_Name)
        print("Buffer_Radius: " + str(Buffer_Radius))

        arcpy.CreateFileGDB_management(GDB_Folder, GDB_Name)
        GDB_Full_Path = GDB_Folder + "/" + GDB_Name
        
        garages = arcpy.management.MakeXYEventLayer(Garage_CSV_File,
                                                    "X", 
                                                    "Y", 
                                                    Garage_Layer_Name)
        arcpy.FeatureClassToGeodatabase_conversion(garages, GDB_Full_Path)

        structures = Campus_GDB + "/Structures"
        where_clause = "BldgName = '%s'" % Selected_Garage_Name
        cursor = arcpy.da.SearchCursor(structures, ["BldgName"], where_clause)

        shouldProceed = False

        for row in cursor:
            if row[0] == Selected_Garage_Name:
                shouldProceed = True
                break

        if shouldProceed:
            selected_garage_layer_name = GDB_Full_Path+"/garage_selected"
            garage_feature = arcpy.Select_analysis(structures, selected_garage_layer_name, 
            where_clause)

            garage_buff_name = "/building_buffed_%s" % (Buffer_Radius)
            arcpy.Buffer_analysis(garage_feature, GDB_Full_Path + garage_buff_name,
                                  "%s Meters" % Buffer_Radius) 

            arcpy.Clip_analysis(structures, GDB_Full_Path + garage_buff_name, 
            GDB_Full_Path + "/clip")

            arcpy.AddMessage("Success!")
        else:
            arcpy.AddError("Seems we couldn’t find the building name you entered")

        return