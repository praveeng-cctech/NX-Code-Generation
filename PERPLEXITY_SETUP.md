# Perplexity API Setup for NX Open Documentation Search

## Overview

The `search_nx_docs` tool now uses **Perplexity AI's online search API** to provide real-time, accurate NX Open API documentation instead of relying on static patterns.

## Benefits

✅ **Real-time documentation**: Access the latest Siemens NX Open API information  
✅ **Accurate code examples**: Get working C# code snippets from official sources  
✅ **No manual updates**: No need to maintain static pattern libraries  
✅ **Fallback support**: Automatically falls back to static patterns if API key is missing

## Setup Instructions

### 1. Get a Perplexity API Key

1. Visit [https://www.perplexity.ai/](https://www.perplexity.ai/)
2. Sign up or log in to your account
3. Navigate to [API Settings](https://www.perplexity.ai/settings/api)
4. Generate a new API key
5. Copy the API key

### 2. Add API Key to Environment

Add your Perplexity API key to your `.env` file:

```bash
# .env
PERPLEXITY_API_KEY=pplx-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Important**: Never commit your `.env` file to version control!

### 3. Verify Installation

The tool will automatically detect the API key and use Perplexity for searches. You'll see log messages like:

```
[TOOL] search_nx_docs called with query: 'NXOpen.Features.Hole diameter property'
[TOOL] Perplexity search successful (result length: 1234 chars)
```

## How It Works

### With Perplexity API (Recommended)

When `PERPLEXITY_API_KEY` is set:
- Tool sends focused queries to Perplexity's online search model
- Searches official Siemens NX Open documentation
- Returns C# code examples with proper namespaces and API usage
- Includes source citations for verification

### Without Perplexity API (Fallback)

When API key is missing or API call fails:
- Tool falls back to static patterns from `nx_open_reference.py`
- Limited to pre-defined patterns only
- Shows warning message suggesting to set API key

## Example Usage

The Programmer agent will automatically use this tool when generating NX Open code:

```python
# The LLM calls the tool like this:
result = search_nx_docs("How to get hole diameter from NXOpen.Features.Hole")

# With Perplexity, returns:
"""
To access the diameter of a hole feature in NX Open:

1. **Namespace**: NXOpen.Features
2. **Class**: Hole or HoleBuilder
3. **Property/Method**: Diameter

**Example Code**:
```csharp
using NXOpen;
using NXOpen.Features;

// Get diameter from Hole feature
if (feature is Hole holeFeature)
{
    HolePackageBuilder holeBuilder = holeFeature.GetBuilder();
    double diameter = holeBuilder.Diameter.Value;
    holeBuilder.Destroy();
}
```

**Sources:**
1. https://docs.plm.automation.siemens.com/...
2. https://community.plm.automation.siemens.com/...
"""
```

## API Model Details

- **Model**: `llama-3.1-sonar-small-128k-online`
- **Temperature**: 0.2 (for consistent, accurate responses)
- **Max Tokens**: 2000
- **Timeout**: 30 seconds

## Cost Considerations

Perplexity API pricing varies by model and usage. The online search model is optimized for accuracy with moderate cost.

**Estimated Usage**:
- ~2-5 API calls per code generation task
- Each call: ~100-200 input tokens, ~500-2000 output tokens

Check [Perplexity Pricing](https://docs.perplexity.ai/docs/pricing) for current rates.

## Troubleshooting

### "WARNING: PERPLEXITY_API_KEY not set"

**Solution**: Add your API key to `.env` file as shown above.

### "Perplexity search failed: 401 Unauthorized"

**Solution**: Check that your API key is valid and hasn't expired.

### "Perplexity search failed: timeout"

**Solution**: Network connectivity issue. Tool will automatically fall back to static patterns.

### Tool returns generic/incorrect information

**Possible causes**:
- Query is too vague - be specific about NX Open API classes/methods
- Documentation may not exist online for very specific/internal APIs
- Check citations to verify source quality

## Testing

Test the tool manually:

```python
from tools.search_nx_docs_tool import search_nx_docs

# Test with Perplexity
result = search_nx_docs("NXOpen.Features.Hole diameter property")
print(result)

# Should show working C# code with proper API usage
```

## Migration Notes

### From Static Patterns

The old static pattern system is still available as a fallback. No code changes required - just add the API key.

### Updating nx_open_reference.py

You can still maintain static patterns in `nx_open_reference.py` for:
- Offline development
- Known edge cases
- Custom internal APIs not in public documentation

The tool will use Perplexity first, then fall back to static patterns on failure.

## Security

⚠️ **Important Security Notes**:
- Never commit `.env` file to Git
- Never share your API key in logs or error messages
- Rotate keys periodically
- Use environment-specific keys (dev/prod)

## Support

For Perplexity API issues:
- [Perplexity Documentation](https://docs.perplexity.ai/)
- [API Status](https://status.perplexity.ai/)

For NX Open API questions:
- [Siemens NX Open Documentation](https://docs.plm.automation.siemens.com/)
- [Siemens Community](https://community.plm.automation.siemens.com/)
