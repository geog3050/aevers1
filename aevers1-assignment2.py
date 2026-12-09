###################################################################### 
# Edit the following function definition, replacing the words
# 'name' with your name and 'hawkid' with your hawkid.
# 
# Note: Your hawkid is the login name you use to access ICON, and not
# your firsname-lastname@uiowa.edu email address.
# 
# def hawkid():
#     return(["Caglar Koylu", "ckoylu"])
###################################################################### 
def hawkid():
    return(["Abram Evers", "aevers1"])

###################################################################### 
# Problem 1 (10 Points)
#
# This function reads all the feature classes in a workspace (folder or geodatabase) and 
# prints the name of each feature class and the geometry type of that feature class in the following format:
# 'states is a point feature class'

###################################################################### 
def printFeatureClassNames(workspace):
    featureClasses = []
    walk = arcpy.da.Walk(workspace, datatype = "FeatureClass")

    for dirpath, dirnames, filenames in walk:
        for filename in filenames:
            featureClasses.append( (os.path.join(dirpath, filename), filename) ) # Appends a tuple.
    
    for featureClass in featureClasses:
        try:
            descShapeType = arcpy.Describe(featureClass[0]).shapeType # Initialize Describe object with path of feature class, access type.
            print(featureClass[1] + " is a " + descShapeType + " feature class.")
        except:
            print(featureClass[1] + " has unknown type.")

###################################################################### 
# Problem 2 (20 Points)
#
# This function reads all the attribute names in a feature class or shape file and
# prints the name of each attribute name and its type (e.g., integer, float, double)
# only if it is a numerical type

###################################################################### 
def printNumericalFieldNames(inputFc, workspace):
    if type(inputFc) != str:
        raise TypeError("inputFc must be type <class 'str'>, not " + str(type(inputFc)) + ".")
    
    if type(workspace) != str:
        raise TypeError("workspace must be type <class 'str'>, not " + str(type(workspace)) + ".")


    walk = arcpy.da.Walk(workspace, datatype = "FeatureClass")
    fcDict = dict()
    fields = []
    NUM_TYPES = ("Double", "Integer", "Single", "SmallInteger")


    # Scans workspace for all files of the specified name, alerts user if multiple exist.
    for dirpath, dirnames, filenames in walk: 
        for filename in filenames:
            if filename != inputFc:
                continue
            elif fcDict.get(filename) == None: # File was NOT already found.
                fcDict[filename] = os.path.join(dirpath, filename)
            else:
                raise RuntimeError("\n\nMultiple feature classes called '" + inputFc + "' found in '" + workspace + "'.\n\n"
              + "Please provide a more specific folder to search.")

    
    if fcDict == {}:
        raise RuntimeError("Feature class called '" + inputFc + "' not found in '" + workspace + "'.")
        
    # Gather numeric types for selected feature class
    for numType in NUM_TYPES:
        fields += arcpy.ListFields(fcDict[inputFc], field_type = numType)
        
    for field in fields:
        print(field.type + " " + field.name)

###################################################################### 
# Problem 3 (30 Points)
#
# Given a geodatabase with feature classes, and shape type (point, line or polygon) and an output geodatabase:
# this function creates a new geodatabase and copying only the feature classes with the given shape type into the new geodatabase

###################################################################### 
def exportFeatureClassesByShapeType(input_geodatabase, shapeType, output_geodatabase):
    '''
    input_geodatabase has to be a full path but output_geodatabase has to be name only. 
    Not ideal but I couldn't figure out how to do it a different way.
    '''
    arcpy.env.overwriteOutput = False
    
    if type(input_geodatabase) != str:
        raise TypeError("input_geodatabase must be <class 'str'>, not " + str(type(input_geodatabase)) + ".")
    try:
        if input_geodatabase[::-1][0:4][::-1] != ".gdb":
            raise ValueError("'" + input_geodatabase + "' is not a valid geodatabase name (must end with '.gdb')!")
    except:
        raise ValueError("'" + input_geodatabase + "' is not a valid geodatabase name!")

    if not(arcpy.Exists(input_geodatabase)):
        raise RuntimeError("'" + input_geodatabase + "' could not be found! Try using a full path.")
    
    if type(shapeType) != str:
        raise TypeError("shapeType must be <class 'str'>, not " + str(type(shapeType)) + ".")

    if shapeType.lower() == "point":
        shapeType = "Point"
    elif shapeType.lower() == "line":
        shapeType = "Polyline"
    elif shapetype.lower() == "polygon":
        shapeType = "Polygon"
    else:
        raise ValueError("shapeType must be 'point', 'line', or 'polygon'.")
    
        
    if type(output_geodatabase) != str:
        raise TypeError("output_geodatabase must be <class 'str'>, not " + str(type(output_geodatabase)) + ".")
    try:
        if output_geodatabase[::-1][0:4][::-1] != ".gdb":
            raise ValueError("'" + output_geodatabase + "' is not a valid geodatabase name (must end with '.gdb')!")
        if ("\\" in output_geodatabase) or ("/" in output_geodatabase):
            raise ValueError("output_geodatabase should be name only with no special characters, not a path.")
    except:
        raise ValueError("'" + output_geodatabase + "' is not a valid geodatabase name!")

     
    # Create a new folder geodatabase in the project's home folder.
    homeFolder = arcpy.mp.ArcGISProject("CURRENT").homeFolder
    arcpy.management.CreateFileGDB(homeFolder, output_geodatabase)

    arcpy.env.workspace = input_geodatabase
    featureClasses = arcpy.ListFeatureClasses(feature_type = shapeType)

    if len(featureClasses) == 0:
        raise RuntimeError("No feature classes of specified type in specified file geodatabase.")
    
    for fc in featureClasses:
        arcpy.management.CopyFeatures(os.path.join(arcpy.env.workspace, fc), os.path.join(homeFolder, output_geodatabase, fc))

###################################################################### 
# Problem 4 (40 Points)
#
# Given an input feature class or a shape file and a table in a geodatabase or a folder workspace,
# join the table to the feature class using one-to-one and export to a new feature class.
# Print the results of the joined output to show how many records matched and unmatched in the join operation. 

###################################################################### 
def exportAttributeJoin(inputFc, idFieldInputFc, inputTable, idFieldTable, workspace):
    arcpy.env.workspace = workspace
    arcpy.env.overwriteOutput = False

    # Clear any previous temporary joins.
    # If there are no joins, RemoveJoin will throw an exception and the
    # main part of the function (in the except clause) will run.
    try:
        arcpy.management.RemoveJoin(inputFc)
    except:
        # If one input has more rows than the other, some rows will not be matched.
        # Note: Bewilderingly, GetCount returns a Result object. Do Result[0] to access the actual value.
        numRows = max( int(arcpy.management.GetCount(inputFc)[0]), int(arcpy.management.GetCount(inputTable)[0]) )

        # Add temporary join.
        join = arcpy.management.AddJoin(inputFc, 
                                        idFieldInputFc, 
                                        inputTable, 
                                        idFieldTable, 
                                        join_operation = "JOIN_ONE_TO_FIRST",
                                        join_type = "KEEP_ALL"
                                       )

        # Copy join to new fc, construct file name from input names.
        inFcName = arcpy.Describe(inputFc).baseName # No file extensions wanted.
        inTableName = arcpy.Describe(inputTable).baseName
    
        joinFc = arcpy.management.CopyFeatures(join, os.path.join(workspace, inFcName + "_" + inTableName + "_join"))

        # GetCount should have created a attribute table that excludes unmatched rows by default.
        numJoinedRows = int(arcpy.management.GetCount(joinFc)[0])
        print("Rows matched: " + str(numJoinedRows))
        print("Rows unmatched: " + str(numRows - numJoinedRows)) # Makes sense
        
######################################################################
# MAKE NO CHANGES BEYOND THIS POINT.
######################################################################
if __name__ == '__main__' and hawkid()[1] == "hawkid":
    print('### Error: YOU MUST provide your hawkid in the hawkid() function.')
