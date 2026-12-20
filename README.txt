~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 P r o j e c t i o n   A n a l y z e r   f o r   A r c G I S   P r o
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

REQUIREMENTS
''''''''''''
(Older version may or may not work)
+---------------------+
| ArcGIS Pro | 3.6.3  |
|------------|--------|
|   arcpy    |  3.6   |
+---------------------+

Test functions originally used proj/pyproj but were rewritten to use only arcpy.


LIMITATIONS
'''''''''''
Calculated centroids and such have margin of error somewhere in the order magnitude of 10 meters or so.
Only works for feature classes (not rasters).


WORKFLOW
''''''''
Input:
- workspace
- output GCS

Program:
1. Search workspace for feature classes
2. Batch project/transform all feature classes into a single geographic coordinate system
3. Union the feature classes in the specified GCS and return the centroid
4. Transform the standard Esri North Pole orthographic projection to have an origin at the returned centroid
5. Save the projection's well-know text as a .prj file
6. Project data into the custom ortho projection and set current map's on-the-fly projection to that projection if applicable
7. Create a feature class with a point at the lat/lon used as the origin of the projection (for visualization purposes)
