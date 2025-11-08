"""NX Open API reference and common code patterns."""

# Common NX Open API patterns and templates

NX_OPEN_NAMESPACES = """using System;
using System.Collections.Generic;
using System.Linq;
using NXOpen;
using NXOpen.UF;
using NXOpen.Features;
using NXOpen.GeometricUtilities;"""

NX_SESSION_INIT = """// Get the NX session
Session theSession = Session.GetSession();
UFSession theUFSession = UFSession.GetUFSession();
Part workPart = theSession.Parts.Work;

if (workPart == null)
{
    throw new Exception("No work part is currently loaded");
}"""

VALIDATION_REPORT_TEMPLATE = """public class ValidationReport
{
    public List<ValidationResult> Results { get; set; } = new List<ValidationResult>();
    public int PassCount => Results.Count(r => r.Passed);
    public int FailCount => Results.Count(r => !r.Passed);
    public bool AllPassed => Results.All(r => r.Passed);

    public void AddResult(string ruleName, bool passed, string message)
    {
        Results.Add(new ValidationResult
        {
            RuleName = ruleName,
            Passed = passed,
            Message = message,
            Timestamp = DateTime.Now
        });
    }

    public void PrintReport()
    {
        Console.WriteLine("\\n=== Validation Report ===");
        Console.WriteLine($"Total Rules: {Results.Count}");
        Console.WriteLine($"Passed: {PassCount}");
        Console.WriteLine($"Failed: {FailCount}");
        Console.WriteLine($"Overall: {(AllPassed ? "PASS" : "FAIL")}\\n");

        foreach (var result in Results)
        {
            string status = result.Passed ? "[PASS]" : "[FAIL]";
            Console.WriteLine($"{status} {result.RuleName}: {result.Message}");
        }
    }
}

public class ValidationResult
{
    public string RuleName { get; set; }
    public bool Passed { get; set; }
    public string Message { get; set; }
    public DateTime Timestamp { get; set; }
}"""

COMMON_PATTERNS = {
    "iterate_features": """// Iterate through all features
foreach (Feature feature in workPart.Features)
{
    // Process each feature
    string featureName = feature.Name;
    string featureType = feature.GetFeatureName();
}""",
    "iterate_bodies": """// Iterate through solid bodies
foreach (Body body in workPart.Bodies)
{
    if (body.IsSolidBody)
    {
        // Process solid body
        double volume = body.Volume;
        double mass = body.GetMass();
    }
}""",
    "iterate_faces": """// Iterate through faces of a body
foreach (Face face in body.GetFaces())
{
    // Process each face
    double area = face.GetArea();
    FaceType faceType = face.SoofType;
}""",
    "check_dimensions": """// Get feature dimensions
Feature feature = /* get feature */;
double[] bbox = workPart.MeasureManager.NewBoundingBox(new DisplayableObject[] { feature });
double length = bbox[3] - bbox[0];
double width = bbox[4] - bbox[1];
double height = bbox[5] - bbox[2];""",
    "check_material": """// Check material assignment
if (body.Density <= 0)
{
    report.AddResult("Material Check", false, $"Body has no material assigned");
}""",
    "error_handling": """try
{
    // Validation code here
}
catch (NXException ex)
{
    report.AddResult("Validation", false, $"NX Error: {ex.Message}");
}
catch (Exception ex)
{
    report.AddResult("Validation", false, $"Error: {ex.Message}");
}""",
}


def get_nx_open_template(template_name: str) -> str:
    """
    Get an NX Open code template by name.

    Args:
        template_name: Name of the template

    Returns:
        str: The code template
    """
    return COMMON_PATTERNS.get(template_name, "")


def get_full_template() -> str:
    """
    Get a complete NX Open validation class template.

    Returns:
        str: Full class template
    """
    return f"""{NX_OPEN_NAMESPACES}

namespace NXValidation
{{
    public class Validator
    {{
        public static void Main(string[] args)
        {{
            {NX_SESSION_INIT}

            var report = new ValidationReport();

            // TODO: Add validation logic here

            report.PrintReport();
        }}
    }}

    {VALIDATION_REPORT_TEMPLATE}
}}"""
