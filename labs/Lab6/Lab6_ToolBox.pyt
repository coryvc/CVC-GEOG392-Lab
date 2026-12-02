# -*- coding: utf-8 -*-

import arcpy
import time


def progressorStart(progressorTime):
    # create method to start progressor + change label; adds message for error pane
    arcpy.SetProgressorPosition(progressorTime['start'] + progressorTime['step'])
    arcpy.SetProgressorLabel("start to update render...")
    time.sleep(progressorTime['readTime'])
    arcpy.AddMessage("start to update render...")
    return

def progressIncrement(progressorTime):
    # method to increment progressor + change label; adds message for error pane
    arcpy.SetProgressorPosition(progressorTime['start'] + progressorTime['step'] +
                                 progressorTime['step'])
    arcpy.SetProgressorLabel("setting render...")
    time.sleep(progressorTime['readTime'])
    arcpy.AddMessage("Re-rendering...")
    return

def progressorEnd(progressorTime):
    # method to end progressor + change label; add message for error pane
    arcpy.SetProgressorPosition(progressorTime['max'])
    arcpy.SetProgressorLabel("saving project...")
    time.sleep(progressorTime['readTime'])
    arcpy.AddMessage("saving project...")
    return

print("test3")

class Toolbox(object):
    def __init__(self):
        #defines toolbox
        self.label = "Toolbox"
        self.alias = "toolbox"

        # List of tool classes for this toolbox
        self.tools = [Lab6RenderTool]

print("test4")

class Lab6RenderTool(object):
    def __init__(self):
        # Defines the tool (tool name is name of class)
        self.label = "Tool"
        self.description = ""
        self.canRunInBackground = False

    def getParameterInfo(self):
        #defines parameters
        param0 = arcpy.Parameter(
            displayName="Input ArcGIS Pro Project (.aprx)",
            name="project_path",
            datatype="DEFile",
            parameterType="Required",
            direction="Input",
        )


        param1 = arcpy.Parameter(
            displayName="Layer",
            name="layer_name",
            datatype="GPString",
            parameterType="Required",
            direction="Input",
        )
        param1.filter.type = "ValueList"
        param1.filter.list = ["Structures", "Trees"]
        param1.value = "Structures"


        param2 = arcpy.Parameter(
            displayName="Output Path",
            name="output_path",
            datatype="DEFile",
            parameterType="Required",
            direction="Output",
        )
        param2.filter.list = ["aprx"]
           
        params = [param0, param1, param2]
        return params

    def isLicensed(self):
        """Set whether tool is licensed to execute."""
        return True

    def updateParameters(self, parameters):
        """Modify the values and properties of parameters before internal
        validation is performed.  This method is called whenever a parameter
        has been changed."""
        return

    def updateMessages(self, parameters):
        """Modify the messages created by internal validation for each tool
        parameter.  This method is called after internal validation."""
        return
    
    print("test5")
    def execute(self, parameters, messages):
        
        progressorTime = {
            'readTime': 3,
            'start': 0,
            'max':100,
            'step':25
        }

        print("test5.5")

        # Sets up the progressor
        arcpy.SetProgressor("step", "Checking project and layer...", progressorTime['start'], 
        progressorTime['max'], progressorTime['step'])
        
        arcpy.AddMessage("Checking project and layer...")

        #reference .aprx
        aprxFilePath = parameters[0].valueAsText
        project = arcpy.mp.ArcGISProject(aprxFilePath)
        layername = parameters[1].valueAsText
        outputPath = parameters[2].valueAsText

        layers = project.listMaps('Map')[0].listLayers()
        
        for layer in layers:
            if layer.name != layername:
                continue
            if layer.isFeatureLayer:
                symbology = layer.symbology
                #calls progressorStart method
                progressorStart(progressorTime)
                
                if hasattr(symbology, 'renderer'):
                    if layername == 'Trees':
                        # sets Trees symbology to GraduatedColorsRenderer
                        symbology.updateRenderer('GraduatedColorsRenderer') 
                        # tells arcpy which field for chloropleth
                        symbology.renderer.classificationField = "Shape_area" 
                        progressIncrement(progressorTime)
                        # sets num of classes for chloropleth
                        symbology.renderer.breakCount = 5
                        # sets color ramp
                        symbology.renderer.colorRamp = project.listColorRamps('Oranges (5 Classes)')[0] #REPLACE #####
                        # Sets layer's symbology equal to the copy's
                        layer.symbology = symbology 
                        progressorEnd(progressorTime)
                        
                    elif layername == 'Structures':
                        # sets Structures symbology to UniqueValueRenderer
                        symbology.updateRenderer('UniqueValueRenderer') 
                        progressIncrement(progressorTime)
                        # Tells arcpy to use "Type" field for unique values
                        symbology.renderer.fields = ["Type"]
                        # Sets layer's symbology equal to the copy's
                        layer.symbology = symbology
                        progressorEnd(progressorTime)
                        
                    else:
                        #adds error message to results pane
                        arcpy.AddMessage("We can't work with this layer")
            print("test6")
        #saves project to output path
        project.saveACopy(outputPath)
        
        
        return
    print("test7")