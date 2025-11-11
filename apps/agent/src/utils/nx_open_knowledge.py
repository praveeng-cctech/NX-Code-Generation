"""NX Open API Limitations and Workarounds Knowledge Base.

This module documents known limitations in the NX Open API and provides
alternative approaches for common validation scenarios.
"""

NX_OPEN_LIMITATIONS = {
    "material_thickness": {
        "limitation": "SheetmetalBendParameters does not expose material thickness property",
        "not_available_in": ["SheetmetalBendParameters", "FlangeBend", "Bend"],
        "workaround": {
            "approach": "Access via SheetMetalBody from Part.Bodies",
            "code_example": """
// Get material thickness from sheet metal body
foreach (Body body in workPart.Bodies)
{
    if (body is SheetMetalBody smBody)
    {
        double thickness = smBody.GetThickness();
        // or: smBody.BodyThickness property
    }
}""",
            "complexity": "MEDIUM",
            "reliability": "HIGH"
        },
        "alternative": {
            "approach": "Use UF_SMD_ask_body_parms for UF API access",
            "code_example": """
using NXOpen.UF;
UFSession ufs = UFSession.GetUFSession();
Tag smBodyTag = ...; // Get sheet metal body tag
ufs.Smd.AskBodyParms(smBodyTag, out double thickness, ...);""",
            "complexity": "MEDIUM",
            "reliability": "HIGH"
        }
    },

    "bend_height": {
        "limitation": "No direct Height property in bend or flange features",
        "not_available_in": ["SheetmetalBendParameters", "FlangeBend", "Bend", "Flange"],
        "workaround": {
            "approach": "Measure geometry of bend faces",
            "code_example": """
// Measure bend face geometry
foreach (Face face in bendFeature.GetFaces())
{
    // Get face bounds
    double[] bounds = new double[6];
    ufs.Modl.AskFaceUvMinmax(face.Tag, bounds);

    // Calculate height from bounds
    double height = Math.Abs(bounds[3] - bounds[1]); // V direction
}""",
            "complexity": "HIGH",
            "reliability": "MEDIUM - depends on face orientation"
        },
        "alternative": {
            "approach": "If bend follows a flange, measure flange dimensions",
            "code_example": """
// Access parent flange feature parameters if available
if (bendFeature.GetParents().FirstOrDefault() is Flange flangeFeature)
{
    // Check flange parameters for dimension information
    // Note: API varies by NX version
}""",
            "complexity": "HIGH",
            "reliability": "LOW - depends on feature tree structure"
        },
        "recommendation": "Consider documenting this validation as 'Not automatable with current API' and mark for manual review"
    },

    "outside_dimensions_flag": {
        "limitation": "No documented property to check if bend uses outside vs inside dimensions",
        "not_available_in": ["SheetmetalBendParameters", "BendOptions"],
        "workaround": {
            "approach": "Check BendAllowance and NeutralFactor relationships",
            "code_example": """
// Indirect check via NeutralFactor
SheetmetalBendParameters bendParams = bendFeature.GetBendParameters();
double neutralFactor = bendParams.NeutralFactor;

// If neutral factor is > 0.5, likely using outside dimensions
// But this is NOT definitive - just a heuristic
bool likelyOutsideDimensions = neutralFactor > 0.5;""",
            "complexity": "HIGH",
            "reliability": "LOW - heuristic only, not reliable"
        },
        "alternative": {
            "approach": "Use UF_SMD APIs to access detailed bend attributes",
            "code_example": """
using NXOpen.UF;
UFSession ufs = UFSession.GetUFSession();
Tag bendTag = bendFeature.Tag;

// Try UF_SMD_ask_bend_parms or similar
// Note: Exact UF function depends on NX version
ufs.Smd.AskBendParms(bendTag, out int dimType, ...);
// dimType may indicate inside/outside/neutral""",
            "complexity": "HIGH",
            "reliability": "MEDIUM - UF API may have this info"
        },
        "recommendation": "Search NX Open docs specifically for 'BendDimensionType' or similar enums. If not available, mark validation as manual."
    },

    "surface_length": {
        "limitation": "Bend features don't have a surface length property",
        "not_available_in": ["SheetmetalBendParameters", "Bend", "Flange"],
        "workaround": {
            "approach": "Measure bend face edge lengths",
            "code_example": """
// Get bend face and measure edge
Face bendFace = bendFeature.GetFaces().FirstOrDefault();
if (bendFace != null)
{
    foreach (Edge edge in bendFace.GetEdges())
    {
        double length = edge.GetLength();
        // Find the longest edge as surface length
    }
}""",
            "complexity": "MEDIUM",
            "reliability": "MEDIUM - needs to identify correct edge"
        },
        "alternative": {
            "approach": "Use UF_MODL functions to measure face area and estimate",
            "code_example": """
using NXOpen.UF;
UFSession ufs = UFSession.GetUFSession();

Face bendFace = ...;
ufs.Modl.AskFaceData(bendFace.Tag, out int faceType, out double[] data);
// Use data to calculate dimensions""",
            "complexity": "HIGH",
            "reliability": "MEDIUM"
        }
    },

    "minimum_recommended_height": {
        "limitation": "No built-in calculation for recommended bend height based on material properties",
        "not_available_in": ["All NX Open APIs"],
        "workaround": {
            "approach": "Implement industry standard calculation: Height >= 2 * (Radius + Thickness)",
            "code_example": """
private static double CalculateMinRecommendedHeight(double bendRadius, double materialThickness)
{
    // Industry standard: minimum height = 2 * (bend radius + material thickness)
    // This prevents deformation during bending
    return 2.0 * (bendRadius + materialThickness);
}

// Usage:
double minHeight = CalculateMinRecommendedHeight(innerRadius, thickness);
if (actualHeight < minHeight)
{
    // Validation failed
}""",
            "complexity": "LOW",
            "reliability": "HIGH - based on manufacturing standards, not API data"
        },
        "notes": "This is a domain knowledge calculation, not an API limitation. The API provides radius and thickness; the formula is your responsibility."
    }
}


# Common patterns for accessing properties when direct access isn't available
PROPERTY_ACCESS_PATTERNS = {
    "accessing_sheet_metal_body": """
// Pattern: Get SheetMetalBody from Part
Part workPart = theSession.Parts.Work;
SheetMetalBody smBody = null;

foreach (Body body in workPart.Bodies)
{
    if (body is SheetMetalBody sheetBody)
    {
        smBody = sheetBody;
        break;
    }
}

if (smBody != null)
{
    double thickness = smBody.GetThickness();
    // Other properties: smBody.BendRadius, smBody.NeutralFactor, etc.
}""",

    "measuring_feature_geometry": """
// Pattern: Measure face or edge geometry when direct property unavailable
using NXOpen.UF;
UFSession ufs = UFSession.GetUFSession();

Face face = ...; // Get face from feature
Edge edge = ...; // Or get edge

// Measure edge length
double length = edge.GetLength();

// Or use UF functions for more details
ufs.Modl.AskFaceData(face.Tag, out int faceType, out double[] data);
ufs.Modl.AskFaceProps(face.Tag, out double area, out double perimeter, ...);""",

    "accessing_parent_features": """
// Pattern: Sometimes properties are in parent features
Feature bendFeature = ...;
Feature[] parents = bendFeature.GetParents();

foreach (Feature parent in parents)
{
    if (parent is Flange flangeFeature)
    {
        // Access flange parameters
        // Note: Specific properties depend on feature type
    }
    else if (parent is Tab tabFeature)
    {
        // Access tab parameters
    }
}""",

    "using_uf_api_when_managed_api_insufficient": """
// Pattern: Fall back to UF API for advanced access
using NXOpen.UF;
UFSession ufs = UFSession.GetUFSession();

Feature feature = ...;
Tag featureTag = feature.Tag;

// Use UF sheet metal functions
ufs.Smd.AskBodyParms(bodyTag, out double thickness, out double bendRadius, ...);
ufs.Smd.AskBendParms(bendTag, out int dimType, ...);

// Or general modeling functions
ufs.Modl.AskFeatureData(featureTag, out string featureType, out Tag[] objects);"""
}


def get_limitation_info(property_name: str) -> dict:
    """
    Get limitation information for a specific property.

    Args:
        property_name: The property name (e.g., "material_thickness", "bend_height")

    Returns:
        Dictionary with limitation info, workarounds, and code examples.
        Returns empty dict if no limitation documented.
    """
    return NX_OPEN_LIMITATIONS.get(property_name.lower().replace(" ", "_"), {})


def get_workaround_code(property_name: str) -> str:
    """
    Get workaround code example for a specific property.

    Args:
        property_name: The property name

    Returns:
        Code example string, or empty string if no workaround available.
    """
    limitation = get_limitation_info(property_name)
    if limitation and "workaround" in limitation:
        return limitation["workaround"].get("code_example", "")
    return ""


def suggest_alternative_approach(property_name: str) -> str:
    """
    Suggest alternative approach for implementing validation.

    Args:
        property_name: The property name

    Returns:
        Human-readable suggestion text.
    """
    limitation = get_limitation_info(property_name)

    if not limitation:
        return f"No known limitations documented for '{property_name}'. Proceed with standard property access."

    suggestion = [f"⚠️ Known Limitation: {limitation.get('limitation', 'Unknown')}"]

    if "workaround" in limitation:
        workaround = limitation["workaround"]
        suggestion.append(f"\n✅ Workaround: {workaround.get('approach', '')}")
        suggestion.append(f"   Complexity: {workaround.get('complexity', 'Unknown')}")
        suggestion.append(f"   Reliability: {workaround.get('reliability', 'Unknown')}")

    if "alternative" in limitation:
        alt = limitation["alternative"]
        suggestion.append(f"\n🔄 Alternative: {alt.get('approach', '')}")
        suggestion.append(f"   Complexity: {alt.get('complexity', 'Unknown')}")
        suggestion.append(f"   Reliability: {alt.get('reliability', 'Unknown')}")

    if "recommendation" in limitation:
        suggestion.append(f"\n💡 Recommendation: {limitation['recommendation']}")

    return "\n".join(suggestion)


if __name__ == "__main__":
    # Test the knowledge base
    print("=== NX Open API Limitations Knowledge Base ===\n")

    for prop_name in NX_OPEN_LIMITATIONS.keys():
        print(f"\n{prop_name.upper().replace('_', ' ')}")
        print("-" * 50)
        print(suggest_alternative_approach(prop_name))
