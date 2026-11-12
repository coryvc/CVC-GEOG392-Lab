import arcpy
import os

cwd = os.getcwd()
arcpy.env.workspace = cwd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

arcpy.env.workspace = BASE_DIR

GDB_Folder = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab5_Data" 
GDB_Name = r"Lab5.gdb" 
Garage_CSV_File = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab5_Data\garages.csv"
Garage_Layer_Name = "garages"
Campus_GDB = r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab5_Data\Campus.gdb" 
Selected_Garage_Name = input("Selected Garage: ")
Buffer_Radius = input("Buffer Radius: ")

arcpy.management.CreateFileGDB(GDB_Folder, GDB_Name)
GDB_Full_Path = GDB_Folder + "/" + GDB_Name

garages = arcpy.management.MakeXYEventLayer(r'C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab4_Data\garages.csv',
    'X',
    'Y',
    Garage_Layer_Name)

arcpy.FeatureClassToGeodatabase_conversion(garages, r"C:\Users\Corinne\Downloads\ArcGIS\ArcGIS\Lab5_Data\Lab5.gdb")

structures = Campus_GDB + "/Structures"
where_clause = "BldgName = '%s'" % Selected_Garage_Name
cursor = arcpy.SearchCursor(structures, where_clause=where_clause)

shouldProceed = False

for row in cursor:
    if row.getValue("BldgName") == Selected_Garage_Name:
        shouldProceed = True
        break

if shouldProceed == True:

    selected_garage_layer_name = GDB_Full_Path + "/garage_selected"
    garage_feature = arcpy.Select_analysis(structures, selected_garage_layer_name, where_clause)

    garage_buff_name = "/building_buffed_%s" % (Buffer_Radius)
    arcpy.Buffer_analysis(garage_feature, GDB_Full_Path + garage_buff_name, Buffer_Radius + " meter")

    arcpy.Clip_analysis(structures, GDB_Full_Path + garage_buff_name, GDB_Full_Path + "/clip")
    print("Success!")

else:
    print("Error")

